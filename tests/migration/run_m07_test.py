"""Phase-2 WINDOW A (M-01 ... M-07) rehearsal against a real backup, in an in-memory Postgres.

Staging does not exist yet; this runs the same SQL over the same data locally and touches nothing remote.
Usage:  python tests/migration/run_m07_test.py <backup folder>
Setup once:  cd tests && npm install
Exit code 0 only when every check passes.
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "backup"))
from restore_lib import build_restore_sql, check_files  # noqa: E402

MIGRATION = os.path.join(ROOT, "scripts", "migration", "phase2_multi_tenant.sql")
ROLLBACK = os.path.join(ROOT, "scripts", "migration", "window_a_rollback.sql")
FIRST, LAST = "-- M-01: New tables", "-- M-07: Add workspace_id to ig_connections"


def window_a(text):
    """Window A only: from M-01 up to the end of M-07, before the Window B header."""
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith(FIRST))
    m07 = next(i for i, l in enumerate(lines) if l.startswith(LAST))
    end = next(i for i, l in enumerate(lines[m07:], m07) if "WINDOW B" in l)
    return "\n".join(lines[start:end - 2])


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    backup = sys.argv[1]
    damaged = check_files(backup)
    if damaged:
        sys.exit("Backup damaged: " + "; ".join(damaged))
    with tempfile.TemporaryDirectory() as tmp:
        paths = {k: os.path.join(tmp, k) for k in ("restore.sql", "window_a.sql", "out.json")}
        with open(paths["restore.sql"], "w", encoding="utf-8") as f:
            f.write(build_restore_sql(backup))
        with open(MIGRATION, encoding="utf-8") as f:
            sql = window_a(f.read())
        with open(paths["window_a.sql"], "w", encoding="utf-8") as f:
            f.write(sql)
        subprocess.run(["node", os.path.join(HERE, "m07_window_a.mjs"), paths["restore.sql"],
                        paths["window_a.sql"], os.path.join(backup, "auth_users.json"), paths["out.json"],
                        ROLLBACK], check=True)
        with open(paths["out.json"], encoding="utf-8") as f:
            out = json.load(f)
    failed = [r for r in out["results"] if not r["pass"]]
    for r in out["results"]:
        print(("PASS " if r["pass"] else "FAIL ") + r["name"] + ("" if r["pass"] else f"  (got {r['got']!r})"))
    print(f"\n{len(out['results']) - len(failed)}/{len(out['results'])} checks pass")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
