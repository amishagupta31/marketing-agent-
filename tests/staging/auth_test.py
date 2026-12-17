"""Authentication and permission tests against the STAGING Supabase project (real Auth, REST and RLS).

Usage:
  python tests/staging/auth_test.py --target <staging ref> [--setup] [--report <file.json>]

--setup   turns email confirmation ON in staging Auth (redirects limited to localhost), then creates the isolated
          test accounts once (owner + team), confirmed, on staging only, and adds them to public.members. Passwords are generated and saved to .env.local (git-ignored); never printed.
Needs STAGING_SUPABASE_ACCESS_TOKEN. Refuses the production ref. Sends no email (no sign-up of members, no resets).
Every row a test writes is removed at the end; the post used for the trigger test is put back exactly.
"""
import argparse, json, os, secrets, sys, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "backup"))
from restore_lib import PRODUCTION_REFS  # noqa: E402

API = "https://api.supabase.com/v1"
OWNER, TEAM, STRANGER = "staging-owner@example.com", "staging-team@example.com", "staging-stranger@example.com"
ENV = os.path.join(ROOT, ".env.local")


def env(name):
    if os.environ.get(name):
        return os.environ[name]
    if os.path.exists(ENV):
        for line in open(ENV, encoding="utf-8"):
            if line.startswith(name + "="):
                return line.split("=", 1)[1].strip()
    return ""


def save_env(name, value):
    with open(ENV, "a", encoding="utf-8") as f:
        f.write(f"\n{name}={value}\n")


def req(method, url, headers, body=None):
    r = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                               headers={"Content-Type": "application/json", "User-Agent": "gomax-staging-test", **headers})
    try:
        with urllib.request.urlopen(r, timeout=60) as resp:
            raw = resp.read()
            return resp.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw)
        except ValueError:
            return e.code, raw.decode("utf-8", "ignore")[:200]


class Staging:
    def __init__(self, ref, token):
        self.ref, self.token, self.url = ref, token, f"https://{ref}.supabase.co"
        code, keys = req("GET", f"{API}/projects/{ref}/api-keys?reveal=true", {"Authorization": "Bearer " + token})
        if code != 200:
            sys.exit(f"Could not read staging API keys: HTTP {code}")
        pick = lambda t: next((k["api_key"] for k in keys if k.get("type") == t or k.get("name") == t), None)
        self.pub = pick("publishable") or pick("anon")
        self.secret = pick("secret") or pick("service_role")
        if not (self.pub and self.secret):
            sys.exit("Staging API keys not found")

    def sql(self, q):
        code, out = req("POST", f"{API}/projects/{self.ref}/database/query", {"Authorization": "Bearer " + self.token}, {"query": q})
        if code >= 300:
            raise RuntimeError(f"SQL failed: HTTP {code}: {out}")
        return out

    def admin(self, method, path, body=None):
        return req(method, self.url + path, {"apikey": self.secret, "Authorization": "Bearer " + self.secret}, body)

    def login(self, email, password):
        code, out = req("POST", self.url + "/auth/v1/token?grant_type=password", {"apikey": self.pub}, {"email": email, "password": password})
        return out.get("access_token") if code == 200 and isinstance(out, dict) else None

    def rest(self, method, path, jwt=None, body=None, prefer=None):
        h = {"apikey": self.pub, "Authorization": "Bearer " + (jwt or self.pub)}
        if prefer:
            h["Prefer"] = prefer
        return req(method, f"{self.url}/rest/v1/{path}", h, body)


def setup(s):
    code, out = req("PATCH", f"{API}/projects/{s.ref}/config/auth", {"Authorization": "Bearer " + s.token},
                    {"mailer_autoconfirm": False, "site_url": "http://localhost:8081", "uri_allow_list": "http://localhost:8081/**,http://127.0.0.1:8081/**"})
    if code >= 300:
        sys.exit(f"Could not turn on email confirmation on staging: HTTP {code}: {out}")
    print("Staging Auth: email confirmation ON, redirects limited to localhost.")
    for email, role, var in ((OWNER, "owner", "STAGING_TEST_OWNER_PASSWORD"), (TEAM, "team", "STAGING_TEST_TEAM_PASSWORD")):
        s.sql(f"insert into public.members (email, role, name) values ('{email}', '{role}', 'Staging test {role}') on conflict (email) do update set role = excluded.role")
        pw = env(var)
        if not pw:
            pw = secrets.token_urlsafe(24)
            save_env(var, pw)
        code, out = s.admin("POST", "/auth/v1/admin/users", {"email": email, "password": pw, "email_confirm": True})
        if code not in (200, 201) and not (isinstance(out, dict) and "already" in json.dumps(out).lower()):
            sys.exit(f"Could not create {role} test account: HTTP {code}: {out}")
    print("Test accounts ready (passwords in .env.local).")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True)
    ap.add_argument("--setup", action="store_true")
    ap.add_argument("--report")
    a = ap.parse_args()
    if a.target in PRODUCTION_REFS:
        sys.exit("Refusing: target is the production project.")
    token = env("STAGING_SUPABASE_ACCESS_TOKEN")
    if not token:
        sys.exit("STAGING_SUPABASE_ACCESS_TOKEN missing")
    s = Staging(a.target, token)
    if a.setup:
        setup(s)

    results = []

    def check(name, ok, detail=""):
        results.append({"name": name, "pass": bool(ok), "detail": "" if ok else str(detail)[:200]})
        print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail and not ok else ""))

    code, cfg = req("GET", f"{API}/projects/{a.target}/config/auth", {"Authorization": "Bearer " + token})
    check("email confirmation is ON", code == 200 and cfg.get("mailer_autoconfirm") is False, cfg.get("mailer_autoconfirm") if isinstance(cfg, dict) else code)

    code, out = req("POST", s.url + "/auth/v1/signup", {"apikey": s.pub}, {"email": STRANGER, "password": secrets.token_urlsafe(16)})
    check("non-member cannot sign up", code >= 400, f"HTTP {code}")

    ow, tm = s.login(OWNER, env("STAGING_TEST_OWNER_PASSWORD")), s.login(TEAM, env("STAGING_TEST_TEAM_PASSWORD"))
    check("owner test account signs in", ow)
    check("team test account signs in", tm)
    check("wrong password is refused", not s.login(TEAM, "wrong-" + secrets.token_hex(4)))
    if not (ow and tm):
        print("\nFAIL: test accounts missing — run --setup first; aborting auth-dependent checks")
        passed = sum(r["pass"] for r in results)
        if a.report:
            with open(a.report, "w", encoding="utf-8") as fh:
                json.dump({"target": a.target, "results": results, "passed": passed, "total": len(results)}, fh, indent=1)
        sys.exit(1)

    code, out = s.rest("GET", "docs?select=id&limit=1")
    check("anonymous cannot read docs", code in (401, 403), f"HTTP {code}")
    total = s.sql("select count(*)::int n from public.docs")[0]["n"]
    code, out = s.rest("GET", "docs?select=id", tm, prefer="count=exact")
    check("team reads all docs", code in (200, 206) and isinstance(out, list) and len(out) == total, f"{len(out) if isinstance(out, list) else out} of {total}")
    code, out = s.rest("GET", "members?select=email", tm)
    check("team sees only its own member row", code == 200 and [r["email"] for r in out] == [TEAM], out)
    code, out = s.rest("GET", "members?select=email", ow)
    check("owner sees all member rows", code == 200 and len(out) >= 2, out)
    code, out = s.rest("GET", "ig_connections?select=account_id", tm)
    check("team cannot read Instagram tokens", code in (401, 403), f"HTTP {code}")

    probe = {"collection": "approvals", "id": "__staging_probe__", "data": {"decision": "yes", "version": 1}}
    code, out = s.rest("POST", "docs", tm, probe)
    check("team cannot write approvals", code in (401, 403), f"HTTP {code}")
    code, out = s.rest("POST", "rpc/doc_merge", tm, {"c": "meta", "i": "goal", "patch": {"probe": 1}})
    check("team cannot change meta/goal", code == 200 and out == 0, f"HTTP {code} {out}")
    code, out = s.rest("POST", "docs", ow, probe)
    check("owner can write approvals", code in (200, 201), f"HTTP {code} {out}")
    s.sql("delete from public.docs where collection='approvals' and id='__staging_probe__'")

    post = s.sql("select id, data from public.docs where collection='posts' and data->>'status'='ready' order by id limit 1")
    if post:
        pid, orig = post[0]["id"], post[0]["data"]
        before = s.sql("select data, updated_at::text u from public.docs where collection='meta' and id='agent'")
        code, out = s.rest("POST", "rpc/doc_merge", tm, {"c": "posts", "i": pid, "patch": {"status": "changes", "changeNote": "staging probe"}})
        check("team can request changes on a post", code == 200 and out == 1, f"HTTP {code} {out}")
        after = s.sql("select data, updated_at::text u from public.docs where collection='meta' and id='agent'")
        check("change request on staging does not fire the agent trigger", before == after)
        s.sql("update public.docs set data = '" + json.dumps(orig, ensure_ascii=False).replace("'", "''") + "'::jsonb where collection='posts' and id='" + pid.replace("'", "''") + "'")
        restored = s.sql(f"select data from public.docs where collection='posts' and id='{pid}'")[0]["data"]
        check("probe post restored exactly", restored == orig)
    else:
        check("staging has a ready post for the trigger test", False, "none")

    passed = sum(r["pass"] for r in results)
    print(f"\n{passed}/{len(results)} passed")
    if a.report:
        with open(a.report, "w", encoding="utf-8") as f:
            json.dump({"target": a.target, "results": results, "passed": passed, "total": len(results)}, f, indent=1)
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
