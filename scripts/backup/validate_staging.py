"""Validate a restored STAGING project against production and the backup it came from.

Usage:
  python scripts/backup/validate_staging.py --backup <backup folder> --target <staging ref> [--report <file.json>]

Needs SUPABASE_ACCESS_TOKEN (production, read-only use) and STAGING_SUPABASE_ACCESS_TOKEN (staging).
Production receives only catalog SELECTs. Staging receives only SELECTs. Values of secrets are never printed.

Checks:
  identity  staging ref != production ref; organisation and region match production; different database host
  catalog   tables + columns, constraints, indexes, policies, functions (definition hash), table + function grants,
            triggers, Realtime publication, Storage buckets, extensions: staging must equal production
  triggers  kick_watcher must be DISABLED on staging (enabled on production)
  data      row counts and per-collection checksums equal the backup manifest
  relations logical references inside docs (approvals -> posts, aiApprovals -> aiReels, tasks.postId -> posts):
            staging must show exactly the same orphans as the backup
Exit code 0 only when everything passes.
"""
import argparse, hashlib, json, os, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from restore_lib import PRODUCTION_REFS, load_manifest, verify  # noqa: E402

API = "https://api.supabase.com/v1"
PROD = "dmpyizhgwuogusqoftxr"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

CATALOG = {
    "columns": """select table_name||'.'||column_name k, data_type||'|'||is_nullable||'|'||coalesce(column_default,'') v
                  from information_schema.columns where table_schema='public'""",
    "constraints": """select conrelid::regclass::text||'.'||conname k, pg_get_constraintdef(oid) v
                      from pg_constraint where connamespace='public'::regnamespace""",
    "indexes": "select tablename||'.'||indexname k, indexdef v from pg_indexes where schemaname='public'",
    "policies": """select schemaname||'.'||tablename||'.'||policyname k,
                   cmd||'|'||roles::text||'|'||coalesce(qual,'')||'|'||coalesce(with_check,'') v
                   from pg_policies where schemaname in ('public','storage')""",
    "functions": """select p.oid::regprocedure::text k, md5(pg_get_functiondef(p.oid)) v
                    from pg_proc p where p.pronamespace='public'::regnamespace and p.prokind='f'""",
    "table_grants": """select grantee||' '||table_name k, string_agg(privilege_type, ',' order by privilege_type) v
                       from information_schema.role_table_grants where table_schema='public'
                       and grantee in ('anon','authenticated','service_role') group by grantee, table_name""",
    "function_grants": """select p.oid::regprocedure::text||' '||case when a.grantee=0 then 'PUBLIC' else a.grantee::regrole::text end k,
                          a.privilege_type v from pg_proc p, aclexplode(coalesce(p.proacl, acldefault('f', p.proowner))) a
                          where p.pronamespace='public'::regnamespace and p.prokind='f'
                          and (a.grantee=0 or a.grantee::regrole::text in ('anon','authenticated','service_role'))""",
    "triggers": """select c.relname||'.'||t.tgname k, pg_get_triggerdef(t.oid) v from pg_trigger t
                   join pg_class c on c.oid=t.tgrelid join pg_namespace n on n.oid=c.relnamespace
                   where not t.tgisinternal and n.nspname in ('public','auth') and t.tgname not like 'RI_%'""",
    "rls": "select relname k, relrowsecurity::text||'|'||relreplident::text v from pg_class where relnamespace='public'::regnamespace and relkind='r'",
    "publication": "select schemaname||'.'||tablename k, 'yes' v from pg_publication_tables where pubname='supabase_realtime'",
    "buckets": "select id k, public::text v from storage.buckets",
    "extensions": "select extname k, 'yes' v from pg_extension where extname not in ('plpgsql')",
}


def env(name):
    if os.environ.get(name):
        return os.environ[name]
    p = os.path.join(ROOT, ".env.local")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            for line in fh:
                if line.startswith(name + "="):
                    return line.split("=", 1)[1].strip()
    return ""


def call(method, path, token, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + token, "Content-Type": "application/json", "User-Agent": "gomax-validate"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{method} {path.split('?')[0]} -> HTTP {e.code}: {e.read()[:300]!r}")


def sql(ref, token, q):
    if not q.lstrip().lower().startswith(("select", "with")):
        raise ValueError("validation only reads: " + q[:60])
    return call("POST", f"/projects/{ref}/database/query", token, {"query": q})


def kv(ref, token, q):
    return {r["k"]: r["v"] for r in sql(ref, token, q)}


def orphans(docs):
    ids = {}
    for d in docs:
        ids.setdefault(d["collection"], set()).add(d["id"])
    out = []
    for d in docs:
        c, i, data = d["collection"], d["id"], d["data"] or {}
        if c == "approvals" and i.split("__")[0] not in ids.get("posts", set()):
            out.append(f"approvals/{i}")
        if c == "aiApprovals" and i not in ids.get("aiReels", set()):
            out.append(f"aiApprovals/{i}")
        if c == "tasks" and data.get("postId") and data["postId"] not in ids.get("posts", set()):
            out.append(f"tasks/{i}")
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backup", required=True)
    ap.add_argument("--target", required=True)
    ap.add_argument("--report")
    a = ap.parse_args()
    if a.target in PRODUCTION_REFS:
        sys.exit("Refusing: target is the production project.")
    pt, st = env("SUPABASE_ACCESS_TOKEN"), env("STAGING_SUPABASE_ACCESS_TOKEN")
    if not (pt and st):
        sys.exit("Need SUPABASE_ACCESS_TOKEN and STAGING_SUPABASE_ACCESS_TOKEN")
    res = {"target": a.target, "checks": []}

    def check(group, name, ok, detail=""):
        res["checks"].append({"group": group, "name": name, "pass": bool(ok), "detail": detail})
        print(("PASS " if ok else "FAIL ") + f"[{group}] {name}" + (f"  ({detail})" if detail and not ok else ""))

    p, s = call("GET", f"/projects/{PROD}", pt), call("GET", f"/projects/{a.target}", st)
    check("identity", "staging is a different project", s.get("id") != p.get("id"))
    check("identity", "same organisation as production", s.get("organization_id") == p.get("organization_id"), f"{s.get('organization_id')} vs production org")
    check("identity", "same region as production", s.get("region") == p.get("region"), f"{s.get('region')} vs {p.get('region')}")
    check("identity", "different database host", (s.get("database") or {}).get("host") != (p.get("database") or {}).get("host"))
    check("identity", "staging is healthy", s.get("status") == "ACTIVE_HEALTHY", s.get("status"))

    for name, q in CATALOG.items():
        pv, sv = kv(PROD, pt, q), kv(a.target, st, q)
        diff = sorted(set(pv.items()) ^ set(sv.items()))
        check("catalog", f"{name} match production ({len(pv)})", not diff, "; ".join(f"{k}={v[:60]}" for k, v in diff[:4]))

    st_kw = sql(a.target, st, "select tgenabled from pg_trigger where tgname='kick_watcher'")
    pr_kw = sql(PROD, pt, "select tgenabled from pg_trigger where tgname='kick_watcher'")
    check("triggers", "kick_watcher disabled on staging", st_kw and st_kw[0]["tgenabled"] == "D", repr(st_kw))
    check("triggers", "kick_watcher still enabled on production (untouched)", pr_kw and pr_kw[0]["tgenabled"] == "O", repr(pr_kw))
    vault = sql(a.target, st, "select count(*)::int n from vault.secrets")[0]["n"]
    check("triggers", "staging Vault holds no secrets", vault == 0, f"{vault} secrets")

    m = load_manifest(a.backup)
    counts = {t: sql(a.target, st, f'select count(*)::int n from public."{t}"')[0]["n"] for t in m["row_counts"]}
    docs = sql(a.target, st, "select collection, id, data from public.docs")
    problems = verify(a.backup, docs, counts)
    check("data", "row counts and per-collection checksums equal the backup", not problems, "; ".join(problems[:4]))

    with open(os.path.join(a.backup, "data", "docs.json"), encoding="utf-8") as fh:
        backup_docs = json.load(fh)
    ob, os_ = orphans(backup_docs), orphans(docs)
    check("relations", f"logical references identical to backup ({len(ob)} known orphans)", ob == os_, f"backup {len(ob)} vs staging {len(os_)}")
    res["known_orphans"] = ob

    res["passed"] = sum(c["pass"] for c in res["checks"])
    res["total"] = len(res["checks"])
    print(f"\n{res['passed']}/{res['total']} passed")
    if a.report:
        with open(a.report, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1)
    sys.exit(0 if res["passed"] == res["total"] else 1)


if __name__ == "__main__":
    main()
