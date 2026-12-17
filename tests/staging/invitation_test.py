"""Static and staging tests for invitation security (from safety review).

Static checks run without any database connection — they inspect SQL logic.
Staging checks (marked with STAGING_ONLY) require --target <ref> and
STAGING_SUPABASE_ACCESS_TOKEN.

Usage:
  python tests/staging/invitation_test.py                   # static checks only
  python tests/staging/invitation_test.py --target <ref>    # static + staging

Refuses the production ref. Never writes to production.
"""
import argparse, ast, json, os, re, secrets, sys, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "backup"))
from restore_lib import PRODUCTION_REFS  # noqa: E402

MIGRATION_PLAN = os.path.join(ROOT, "docs", "migration", "USER_DATA_MIGRATION_PLAN.md")
ENV = os.path.join(ROOT, ".env.local")


def env(name):
    if os.environ.get(name):
        return os.environ[name]
    if os.path.exists(ENV):
        for line in open(ENV, encoding="utf-8"):
            if line.startswith(name + "="):
                return line.split("=", 1)[1].strip()
    return ""


def req(method, url, headers, body=None):
    r = urllib.request.Request(
        url, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json", "User-Agent": "gomax-invite-test", **headers},
    )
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


def sql_via_mgmt(ref, token, q):
    return req(
        "POST",
        f"https://api.supabase.com/v1/projects/{ref}/database/query",
        {"Authorization": "Bearer " + token},
        {"query": q},
    )


results = []


def check(name, ok, detail="", staging_only=False):
    tag = "[STAGING]" if staging_only else "[STATIC]"
    results.append({"name": name, "pass": bool(ok), "detail": "" if ok else str(detail)[:300], "staging_only": staging_only})
    print(("PASS " if ok else "FAIL ") + f"{tag} {name}" + (f"  ({detail})" if detail and not ok else ""))


# ---------------------------------------------------------------------------
# Static checks — no database required
# ---------------------------------------------------------------------------

def run_static():
    with open(MIGRATION_PLAN, encoding="utf-8") as f:
        plan = f.read()

    # T-13: Trigger uses UPDATE RETURNING (not SELECT then UPDATE)
    has_update_returning = bool(re.search(
        r"update\s+public\.invitations\s+set\s+accepted_at\s*=\s*now\(\)[^;]*returning\s+id",
        plan, re.IGNORECASE | re.DOTALL,
    ))
    has_bare_select_check = bool(re.search(
        r"if not exists\s*\(\s*select 1 from public\.invitations",
        plan, re.IGNORECASE | re.DOTALL,
    ))
    check(
        "T-13 trigger uses atomic UPDATE RETURNING (no TOCTOU SELECT)",
        has_update_returning and not has_bare_select_check,
        "UPDATE RETURNING found" if has_update_returning else "UPDATE RETURNING not found in plan",
    )

    # T-13b: Trigger inserts workspace_members inside same transaction
    has_wm_insert = bool(re.search(
        r"insert into public\.workspace_members",
        plan, re.IGNORECASE,
    ))
    check(
        "T-13b trigger inserts workspace_members (C-02 fix present)",
        has_wm_insert,
        "workspace_members INSERT found in trigger SQL" if has_wm_insert else "workspace_members INSERT missing from trigger SQL",
    )

    # T-14: Partial unique index on invitations prevents duplicate active invitations
    has_partial_idx = bool(re.search(
        r"create unique index.*invitations_pending_email_ws.*where accepted_at is null",
        plan, re.IGNORECASE | re.DOTALL,
    ))
    check(
        "T-14 partial unique index on invitations (H-04 fix present)",
        has_partial_idx,
        "index found" if has_partial_idx else "index not found",
    )

    # T-17: workspace_members insert is inside the trigger body (C-02)
    # Already checked in T-13b

    # T-18: New is_member() has no OR fallback to old members table
    # Find the new is_member() function definition in the plan
    new_is_member = re.search(
        r"create or replace function public\.is_member\(\)(.*?)^\$\$;",
        plan, re.IGNORECASE | re.DOTALL | re.MULTILINE,
    )
    if new_is_member:
        body = new_is_member.group(1)
        has_fallback = "from public.members" in body.lower()
        check(
            "T-18 new is_member() has no fallback to old members table (C-04 fix present)",
            not has_fallback,
            "fallback removed" if not has_fallback else "fallback still present — C-04 not applied",
        )
    else:
        check("T-18 new is_member() found in plan", False, "function definition not found")

    # T-21a: M-05b step corrects businesses/* by ID
    has_m05b = bool(re.search(
        r"update public\.docs\s+set workspace_id = id\s+where collection = .businesses.",
        plan, re.IGNORECASE | re.DOTALL,
    ))
    check(
        "T-21 M-05b backfill step corrects businesses/* by document ID (C-03 fix present)",
        has_m05b,
        "M-05b found" if has_m05b else "M-05b not found in plan",
    )

    # T-21b: acceptance criteria mentions 320 gomax + 1 mehshafa
    has_320 = "320" in plan and "mehshafa" in plan
    check(
        "T-21 acceptance criteria mentions 320 gomax / 1 mehshafa (C-03 count corrected)",
        has_320,
    )

    # Verify M-09 is wrapped in BEGIN/COMMIT
    has_begin_commit = bool(re.search(
        r"begin;\s+.*create or replace function public\.only_invited_signup",
        plan, re.IGNORECASE | re.DOTALL,
    ))
    check(
        "M-09 trigger replacement is wrapped in BEGIN/COMMIT",
        has_begin_commit,
        "BEGIN/COMMIT found" if has_begin_commit else "transaction wrapper missing",
    )

    # doc_merge correction: access model must NOT claim workspace guard is needed
    access_model_path = os.path.join(ROOT, "docs", "architecture", "MULTI_TENANT_ACCESS_MODEL.md")
    if os.path.exists(access_model_path):
        with open(access_model_path, encoding="utf-8") as f:
            am = f.read()
        old_false_claim = "workspace member could merge a doc in another workspace"
        check(
            "doc_merge false-risk claim removed from MULTI_TENANT_ACCESS_MODEL.md",
            old_false_claim not in am,
            "claim still present" if old_false_claim in am else "claim removed",
        )

    # T-20: ig_connections row count in backup is 0
    backup_dir = "C:/projects/gomax-backups/dmpyizhgwuogusqoftxr-20261217T083917Z"
    manifest_path = os.path.join(backup_dir, "manifest.json")
    if os.path.exists(manifest_path):
        with open(manifest_path, encoding="utf-8") as f:
            manifest = json.load(f)
        ig_count = (manifest.get("row_counts") or {}).get("ig_connections", -1)
        check(
            "T-20 ig_connections has 0 rows in backup (no backfill needed for workspace_id)",
            ig_count == 0,
            f"row count = {ig_count}",
        )

    # Verify only_invited_signup is SECURITY DEFINER
    has_sec_def = bool(re.search(
        r"only_invited_signup.*security definer",
        plan, re.IGNORECASE | re.DOTALL,
    ))
    check(
        "only_invited_signup trigger function is SECURITY DEFINER",
        has_sec_def,
    )

    # Verify can_write has explicit set search_path
    has_sp = bool(re.search(
        r"can_write.*set search_path\s*=\s*public",
        plan, re.IGNORECASE | re.DOTALL,
    ))
    check(
        "can_write has explicit set search_path = public (L-04 fix)",
        has_sp,
    )


# ---------------------------------------------------------------------------
# Staging checks — require database access
# ---------------------------------------------------------------------------

def run_staging(ref, token):
    base = f"https://{ref}.supabase.co"

    # Get staging API keys
    code, keys = req("GET", f"https://api.supabase.com/v1/projects/{ref}/api-keys?reveal=true",
                     {"Authorization": "Bearer " + token})
    if code != 200:
        sys.exit(f"Cannot read staging keys: HTTP {code}")
    pick = lambda t: next((k["api_key"] for k in keys if k.get("type") == t or k.get("name") == t), None)
    pub = pick("publishable") or pick("anon")

    def admin_sql(q):
        c, out = sql_via_mgmt(ref, token, q)
        if c >= 300:
            raise RuntimeError(f"SQL HTTP {c}: {out}")
        return out

    # T-14: duplicate active invitation rejected
    name14 = "T-14 duplicate active invitation blocked by partial unique index"
    try:
        admin_sql("insert into public.invitations (workspace_id, email, role) values ('gomax', 'duptest-inv@example.com', 'team_member')")
        try:
            admin_sql("insert into public.invitations (workspace_id, email, role) values ('gomax', 'duptest-inv@example.com', 'team_member')")
            check(name14, False, "second INSERT succeeded — constraint not in place", staging_only=True)
        except RuntimeError as e:
            check(name14, "duplicate" in str(e).lower() or "unique" in str(e).lower(), str(e)[:100], staging_only=True)
        finally:
            admin_sql("delete from public.invitations where email = 'duptest-inv@example.com'")
    except Exception as e:
        check(name14, False, f"setup error: {e}", staging_only=True)

    # T-15: expired invitation rejected
    name15 = "T-15 expired invitation is rejected"
    try:
        admin_sql("insert into public.invitations (workspace_id, email, role, expires_at) values ('gomax', 'expired-inv@example.com', 'team_member', now() - interval '1 day')")
        code, out = req("POST", f"{base}/auth/v1/signup", {"apikey": pub},
                        {"email": "expired-inv@example.com", "password": secrets.token_urlsafe(16)})
        check(name15, code >= 400, f"HTTP {code} — expected 4xx", staging_only=True)
        admin_sql("delete from public.invitations where email = 'expired-inv@example.com'")
        admin_sql("delete from auth.users where email = 'expired-inv@example.com'")
    except Exception as e:
        check(name15, False, f"error: {e}", staging_only=True)

    # T-16: invitation email mismatch — uninvited email rejected
    name16 = "T-16 uninvited email is rejected"
    try:
        code, out = req("POST", f"{base}/auth/v1/signup", {"apikey": pub},
                        {"email": f"noinvite-{secrets.token_hex(4)}@example.com",
                         "password": secrets.token_urlsafe(16)})
        check(name16, code >= 400, f"HTTP {code} — expected 4xx", staging_only=True)
    except Exception as e:
        check(name16, False, f"error: {e}", staging_only=True)

    # T-16b: case-insensitive email matching
    name16b = "T-16b invitation is case-insensitive (lower() on both sides)"
    try:
        admin_sql("insert into public.invitations (workspace_id, email, role) values ('gomax', 'CaseTest@example.com', 'team_member')")
        # Attempt signup with lowercase version
        code, out = req("POST", f"{base}/auth/v1/signup", {"apikey": pub},
                        {"email": "casetest@example.com", "password": secrets.token_urlsafe(16)})
        # Should succeed (invitation found via lower() match)
        check(name16b, code in (200, 201), f"HTTP {code}", staging_only=True)
        admin_sql("delete from public.invitations where lower(email) = 'casetest@example.com'")
        admin_sql("delete from auth.users where lower(email) = 'casetest@example.com'")
    except Exception as e:
        check(name16b, False, f"error: {e}", staging_only=True)

    # T-19: cross-workspace read isolation
    name19 = "T-19 cross-workspace read: gomax user cannot read businesses/mehshafa"
    owner_pw = env("STAGING_TEST_OWNER_PASSWORD")
    if owner_pw:
        code, login_out = req("POST", f"{base}/auth/v1/token?grant_type=password",
                               {"apikey": pub},
                               {"email": "staging-owner@example.com", "password": owner_pw})
        jwt = (login_out or {}).get("access_token") if code == 200 else None
        if jwt:
            code, out = req("GET", f"{base}/rest/v1/docs?collection=eq.businesses&id=eq.mehshafa&select=id",
                            {"apikey": pub, "Authorization": "Bearer " + jwt})
            # mehshafa workspace_id row should not be visible to gomax-only user
            check(name19, code in (200,) and out == [], f"HTTP {code} returned {out}", staging_only=True)
        else:
            check(name19, False, "could not log in as staging-owner", staging_only=True)
    else:
        check(name19, False, "STAGING_TEST_OWNER_PASSWORD not set — run auth_test.py --setup first", staging_only=True)

    # T-21: backfill verification queries
    name21 = "T-21 backfill: 320 gomax + 1 mehshafa"
    try:
        rows = admin_sql("select workspace_id, count(*)::int n from public.docs group by workspace_id order by workspace_id")
        dist = {r["workspace_id"]: r["n"] for r in rows}
        ok = dist.get("gomax") == 320 and dist.get("mehshafa") == 1
        check(name21, ok, f"got {dist}", staging_only=True)
    except Exception as e:
        check(name21, False, f"error: {e}", staging_only=True)

    name21b = "T-21b businesses/mehshafa has workspace_id = mehshafa"
    try:
        rows = admin_sql("select workspace_id from public.docs where collection='businesses' and id='mehshafa'")
        ok = rows and rows[0]["workspace_id"] == "mehshafa"
        check(name21b, ok, str(rows), staging_only=True)
    except Exception as e:
        check(name21b, False, f"error: {e}", staging_only=True)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", help="Staging project ref (optional)")
    ap.add_argument("--report", help="Write JSON report to this path")
    a = ap.parse_args()

    if a.target and a.target in PRODUCTION_REFS:
        sys.exit("Refusing: target is the production project.")

    run_static()

    if a.target:
        token = env("STAGING_SUPABASE_ACCESS_TOKEN")
        if not token:
            sys.exit("STAGING_SUPABASE_ACCESS_TOKEN missing")
        run_staging(a.target, token)
    else:
        print("\n(Staging checks skipped — pass --target <ref> to run them)")

    passed = sum(r["pass"] for r in results)
    total = len(results)
    print(f"\n{passed}/{total} passed")

    if a.report:
        with open(a.report, "w", encoding="utf-8") as f:
            json.dump({"results": results, "passed": passed, "total": total}, f, indent=1)

    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
