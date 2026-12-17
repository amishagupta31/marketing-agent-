"""Read-only logical backup of a Supabase project (schema, data, storage) through the Management API.

Usage:
  python scripts/backup/backup_supabase.py --out C:/projects/gomax-backups [--project dmpyizhgwuogusqoftxr]

Needs SUPABASE_ACCESS_TOKEN (Management API) and, for Storage files, SUPABASE_SECRET_KEY.
Both are read from the environment or from .env.local at the repo root. Values are never printed.

Every SQL statement sent is a SELECT. Nothing in the source project is changed.
Output folder: <out>/<project>-<UTC timestamp>/
  schema.sql          tables, constraints, RLS, policies, functions, grants, publication, buckets
  triggers.sql        triggers, applied after the data load
  data/<table>.json   rows of every public table; docs also split per collection
  auth_users.json     auth users WITHOUT password hashes (restored users must reset their password)
  storage/<bucket>/   every Storage object
  manifest.json       row counts, per-collection checksums, file sha256, settings snapshot (no secrets)
Backups contain client data: keep them outside any git repository.
"""
import argparse, hashlib, json, os, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
API = "https://api.supabase.com/v1"


def env(name):
    v = os.environ.get(name)
    if v:
        return v
    p = os.path.join(ROOT, ".env.local")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            if line.startswith(name + "="):
                return line.split("=", 1)[1].strip()
    return ""


def http(method, url, token, body=None, raw=False, extra=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {"Authorization": "Bearer " + token, "Content-Type": "application/json", "User-Agent": "gomax-backup"}
    h.update(extra or {})
    for attempt in range(4):
        req = urllib.request.Request(url, data=data, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                b = r.read()
                return b if raw else json.loads(b or b"null")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(2 ** attempt * 2)
                continue
            raise RuntimeError(f"{method} {url.split('?')[0]} -> HTTP {e.code}: {e.read()[:300]!r}")


class Project:
    def __init__(self, ref, token):
        self.ref, self.token = ref, token

    def sql(self, q):
        if not q.lstrip().lower().startswith(("select", "with")):
            raise ValueError("backup only runs SELECT statements")
        return http("POST", f"{API}/projects/{self.ref}/database/query", self.token, {"query": q})

    def get(self, path):
        return http("GET", f"{API}/projects/{self.ref}{path}", self.token)


def canon(o):
    return json.dumps(o, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()


def qi(s):
    return '"' + s.replace('"', '""') + '"'


def ql(s):
    return "null" if s is None else "'" + str(s).replace("'", "''") + "'"


def schema_sql(p):
    out = ["-- Logical schema backup. Generated from the live catalog; review before applying.",
           "-- Order: extensions, tables, constraints, functions, policies, grants, publication, storage. Triggers: triggers.sql.", ""]
    for e in p.sql("select extname from pg_extension where extname not in ('plpgsql') order by 1"):
        out.append(f"create extension if not exists {qi(e['extname'])};")
    out.append("")
    tables = [r["t"] for r in p.sql("select tablename t from pg_tables where schemaname='public' order by 1")]
    for t in tables:
        cols = p.sql(f"""select a.attname n, format_type(a.atttypid,a.atttypmod) ty, a.attnotnull nn,
                         pg_get_expr(d.adbin,d.adrelid) df from pg_attribute a
                         left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum
                         where a.attrelid='public.{t}'::regclass and a.attnum>0 and not a.attisdropped order by a.attnum""")
        lines = [f"  {qi(c['n'])} {c['ty']}" + (f" default {c['df']}" if c["df"] else "") + (" not null" if c["nn"] else "") for c in cols]
        out.append(f"create table if not exists public.{qi(t)} (\n" + ",\n".join(lines) + "\n);")
        for c in p.sql(f"select conname n, pg_get_constraintdef(oid) d from pg_constraint where conrelid='public.{t}'::regclass order by contype desc, conname"):
            out.append(f"do $$ begin alter table public.{qi(t)} add constraint {qi(c['n'])} {c['d']}; exception when duplicate_object or duplicate_table or invalid_table_definition then null; end $$;")
        ri = p.sql(f"select relreplident r, relrowsecurity rls from pg_class where oid='public.{t}'::regclass")[0]
        if ri["r"] == "f":
            out.append(f"alter table public.{qi(t)} replica identity full;")
        if ri["rls"]:
            out.append(f"alter table public.{qi(t)} enable row level security;")
        out.append("")
    out.append("-- Functions reference each other; skip body checks so creation order does not matter.")
    out.append("set check_function_bodies = off;")
    for f in p.sql("""select pg_get_functiondef(p.oid) d from pg_proc p where p.pronamespace='public'::regnamespace
                      and p.prokind='f' order by p.proname"""):
        out.append(f["d"].rstrip() + ";\n")
    out.append("reset check_function_bodies;")
    for pol in p.sql("select * from pg_policies where schemaname in ('public','storage') order by schemaname,tablename,policyname"):
        roles = pol["roles"].strip("{}") if isinstance(pol["roles"], str) else ",".join(pol["roles"])
        s = f"drop policy if exists {qi(pol['policyname'])} on {pol['schemaname']}.{qi(pol['tablename'])};\n"
        s += f"create policy {qi(pol['policyname'])} on {pol['schemaname']}.{qi(pol['tablename'])} as {pol['permissive'].lower()} for {pol['cmd'].lower()} to {roles}"
        if pol.get("qual"):
            s += f" using ({pol['qual']})"
        if pol.get("with_check"):
            s += f" with check ({pol['with_check']})"
        out.append(s + ";")
    out.append("")
    for g in p.sql("""select grantee, table_name, string_agg(privilege_type, ', ' order by privilege_type) privs
                      from information_schema.role_table_grants where table_schema='public'
                      and grantee in ('anon','authenticated','service_role') group by 1,2 order by 2,1"""):
        out.append(f"grant {g['privs'].lower()} on public.{qi(g['table_name'])} to {g['grantee']};")
    out.append("")
    out.append("-- Function privileges: reset, then re-grant exactly what production has (Supabase grants new functions to anon by default).")
    for fn in p.sql("""select p.oid::regprocedure::text sig, coalesce((select string_agg(distinct g.grantee, ',')
                       from information_schema.routine_privileges g where g.specific_schema='public'
                       and g.specific_name = p.proname||'_'||p.oid and g.privilege_type='EXECUTE'
                       and g.grantee in ('anon','authenticated','service_role','PUBLIC')), '') who
                       from pg_proc p where p.pronamespace='public'::regnamespace and p.prokind='f' order by 1"""):
        out.append(f"revoke all on function public.{fn['sig'].removeprefix('public.')} from public, anon, authenticated, service_role;")
        for who in [w for w in fn["who"].split(",") if w]:
            out.append(f"grant execute on function public.{fn['sig'].removeprefix('public.')} to {who};")
    out.append("")
    trig = ["-- Triggers: applied AFTER the data load. kick_watcher calls GitHub (production repo); restores disable it.", ""]
    for tr in p.sql("""select pg_get_triggerdef(t.oid) d, t.tgname n, c.relname tb, n.nspname s from pg_trigger t
                       join pg_class c on c.oid=t.tgrelid join pg_namespace n on n.oid=c.relnamespace
                       where not t.tgisinternal and n.nspname in ('public','auth') and t.tgname not like 'RI_%' order by 2"""):
        trig.append(f"drop trigger if exists {qi(tr['n'])} on {tr['s']}.{qi(tr['tb'])};")
        trig.append(tr["d"] + ";")
    for pub in p.sql("select schemaname s, tablename t from pg_publication_tables where pubname='supabase_realtime'"):
        out.append(f"do $$ begin alter publication supabase_realtime add table {pub['s']}.{qi(pub['t'])}; exception when duplicate_object then null; end $$;")
    for b in p.sql("select id, name, public, file_size_limit, allowed_mime_types from storage.buckets order by id"):
        out.append(f"insert into storage.buckets (id, name, public) values ({ql(b['id'])}, {ql(b['name'])}, {str(b['public']).lower()}) on conflict (id) do nothing;")
    return "\n".join(out) + "\n", "\n".join(trig) + "\n", tables


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default="dmpyizhgwuogusqoftxr")
    ap.add_argument("--out", required=True, help="folder OUTSIDE the git repo")
    a = ap.parse_args()
    out_root = os.path.abspath(a.out)
    if out_root.startswith(ROOT):
        sys.exit("Refusing: --out is inside the repository. Backups contain client data.")
    token = env("SUPABASE_ACCESS_TOKEN")
    if not token:
        sys.exit("SUPABASE_ACCESS_TOKEN missing")
    p = Project(a.project, token)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    d = os.path.join(out_root, f"{a.project}-{stamp}")
    os.makedirs(os.path.join(d, "data"), exist_ok=True)
    files, manifest = {}, {"project": a.project, "taken_at_utc": stamp, "tool": "scripts/backup/backup_supabase.py"}

    def write(rel, content):
        path = os.path.join(d, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        b = content if isinstance(content, bytes) else content.encode("utf-8")
        with open(path, "wb") as f:
            f.write(b)
        files[rel.replace("\\", "/")] = {"bytes": len(b), "sha256": sha(b)}

    info = p.get("")
    manifest["source"] = {"name": info.get("name"), "region": info.get("region"), "postgres": (info.get("database") or {}).get("version")}
    auth = p.get("/config/auth")
    keep = ["site_url", "uri_allow_list", "mailer_autoconfirm", "disable_signup", "password_min_length", "external_email_enabled", "jwt_exp"]
    manifest["auth_settings"] = {k: auth.get(k) for k in keep}
    manifest["vault_secret_names"] = [r["name"] for r in p.sql("select name from vault.secrets order by 1")]

    ddl, trig, tables = schema_sql(p)
    write("schema.sql", ddl)
    write("triggers.sql", trig)

    counts, checks = {}, {}
    for t in tables:
        pk = [r["a"] for r in p.sql(f"""select a.attname a from pg_index i join pg_attribute a on a.attrelid=i.indrelid
                                         and a.attnum=any(i.indkey) where i.indrelid='public.{t}'::regclass and i.indisprimary""")]
        order = ", ".join(qi(c) for c in pk) or "1"
        rows = []
        if t == "docs":
            for c in [r["c"] for r in p.sql("select distinct collection c from public.docs order by 1")]:
                part = p.sql(f"select * from public.docs where collection = {ql(c)} order by id")
                write(f"data/docs/{c}.json", json.dumps(part, ensure_ascii=False, indent=1))
                checks[f"docs/{c}"] = {"rows": len(part), "sha256": sha(canon(sorted(([r['id'], r['data']] for r in part), key=lambda x: x[0])))}
                rows += part
        else:
            rows = p.sql(f"select * from public.{qi(t)} order by {order}")
        write(f"data/{t}.json", json.dumps(rows, ensure_ascii=False, indent=1))
        counts[t] = len(rows)
        if t == "ig_connections" and rows:
            manifest["warning"] = "data/ig_connections.json holds Instagram tokens: store this backup encrypted."
    manifest["row_counts"] = counts
    manifest["docs_checksums"] = checks

    users = p.sql("""select id, email, created_at, email_confirmed_at, last_sign_in_at, raw_user_meta_data
                     from auth.users order by created_at""")
    write("auth_users.json", json.dumps(users, ensure_ascii=False, indent=1, default=str))
    manifest["auth_users"] = len(users)

    key = env("SUPABASE_SECRET_KEY")
    sb = f"https://{a.project}.supabase.co/storage/v1"
    objs = p.sql("select bucket_id b, name n, (metadata->>'size')::bigint s from storage.objects order by 1,2")
    if objs and not key:
        sys.exit("Storage has objects but SUPABASE_SECRET_KEY is missing")
    for o in objs:
        b = http("GET", f"{sb}/object/authenticated/{o['b']}/{urllib.request.quote(o['n'])}", key, raw=True, extra={"apikey": key})
        write(f"storage/{o['b']}/{o['n']}", b)
    manifest["storage_objects"] = len(objs)

    manifest["files"] = files
    with open(os.path.join(d, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    print(json.dumps({"backup": d, "row_counts": counts, "docs_collections": len(checks),
                      "auth_users": len(users), "storage_objects": len(objs), "files": len(files)}, indent=1))


if __name__ == "__main__":
    main()
