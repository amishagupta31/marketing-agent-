"""Restore test: rebuild a backup in an in-memory Postgres (PGlite), verify every row, run the security baseline.

Usage:  python tests/restore/run_restore_test.py <backup folder>
Setup once:  cd tests && npm install
Exit code 0 only when the backup files are intact, every count and per-collection checksum matches, and every
security check passes. Touches no remote system.
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "backup"))
from restore_lib import build_restore_sql, check_files, verify  # noqa: E402


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    backup = sys.argv[1]
    damaged = check_files(backup)
    if damaged:
        sys.exit("Backup damaged: " + "; ".join(damaged))
    with tempfile.TemporaryDirectory() as tmp:
        sql_path, out_path = os.path.join(tmp, "restore.sql"), os.path.join(tmp, "out.json")
        with open(sql_path, "w", encoding="utf-8") as f:
            f.write(build_restore_sql(backup))
        subprocess.run(["node", os.path.join(HERE, "pglite_restore.mjs"), sql_path, out_path], check=True)
        with open(out_path, encoding="utf-8") as f:
            out = json.load(f)
    problems = verify(backup, out["docs"], out["counts"])
    failed = [r for r in out["results"] if not r["pass"]]
    for r in out["results"]:
        print(("PASS " if r["pass"] else "FAIL ") + r["name"] + ("" if r["pass"] else f"  (got {r['got']!r})"))
    print("data:", "all counts and checksums match" if not problems else problems)
    sys.exit(1 if problems or failed else 0)


if __name__ == "__main__":
    main()
