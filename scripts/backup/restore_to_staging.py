"""Restore a backup into a STAGING Supabase project, then verify it.

Usage:
  python scripts/backup/restore_to_staging.py --backup <backup folder> --target <staging project ref> --confirm-target <same ref>

Needs STAGING_SUPABASE_ACCESS_TOKEN (Management API token that can reach the staging project).
Refuses any production project ref. The target should be an empty project: rows that already exist are left untouched
(ON CONFLICT DO NOTHING), and verification then reports any difference.
Auth users are NOT restored (passwords cannot be copied). Re-create logins on staging; members are restored.
The kick_watcher trigger is restored DISABLED so staging never wakes the production agents.
"""
import argparse, json, os, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from restore_lib import PRODUCTION_REFS, build_restore_sql, check_files, load_manifest, verify  # noqa: E402

API = "https://api.supabase.com/v1"


def query(ref, token, sql):
    req = urllib.request.Request(f"{API}/projects/{ref}/database/query", method="POST",
                                 data=json.dumps({"query": sql}).encode(),
                                 headers={"Authorization": "Bearer " + token, "Content-Type": "application/json", "User-Agent": "gomax-restore"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Query failed: HTTP {e.code}: {e.read()[:500]!r}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backup", required=True)
    ap.add_argument("--target", required=True)
    ap.add_argument("--confirm-target", required=True, help="type the target ref again")
    ap.add_argument("--verify-only", action="store_true")
    a = ap.parse_args()
    if a.target != a.confirm_target:
        sys.exit("--target and --confirm-target differ")
    if a.target in PRODUCTION_REFS:
        sys.exit("Refusing: the target is the PRODUCTION project.")
    token = os.environ.get("STAGING_SUPABASE_ACCESS_TOKEN")
    if not token:
        sys.exit("STAGING_SUPABASE_ACCESS_TOKEN missing")
    bad = check_files(a.backup)
    if bad:
        sys.exit("Backup is damaged: " + "; ".join(bad))
    m = load_manifest(a.backup)
    if m["project"] == a.target:
        sys.exit("Refusing: target equals the backup's source project.")

    if not a.verify_only:
        sql = build_restore_sql(a.backup, skip_tables=("ig_connections",) if m["row_counts"].get("ig_connections") else ())
        query(a.target, token, sql)
        print("Restore applied.")

    counts = {t: query(a.target, token, f'select count(*)::int n from public."{t}"')[0]["n"] for t in m["row_counts"]}
    docs = query(a.target, token, "select collection, id, data from public.docs")
    problems = verify(a.backup, docs, counts)
    kw = query(a.target, token, "select tgenabled from pg_trigger where tgname='kick_watcher'")
    if kw and kw[0]["tgenabled"] != "D":
        problems.append("kick_watcher is ENABLED on staging (must be disabled)")
    print(json.dumps({"target": a.target, "counts": counts, "problems": problems}, indent=1))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
