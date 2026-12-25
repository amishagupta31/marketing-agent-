"""Data integrity report: compare two backups, document by document.

Take one backup before the migration and one after, then run this. It reads only local files and
touches no remote system. Exit code 0 only when nothing was lost.

    python scripts/backup/backup_supabase.py --out C:/projects/gomax-backups     # before
    ... run the migration ...
    python scripts/backup/backup_supabase.py --out C:/projects/gomax-backups     # after
    python scripts/migration/compare_backups.py <before folder> <after folder>

A migration must never lose a document, a member, an auth account or a top-level field. Growth is
expected: the agents keep working while people read this.
"""
import json, os, sys


def load_docs(backup):
    out = {}
    folder = os.path.join(backup, "data", "docs")
    for name in sorted(os.listdir(folder)):
        if name.endswith(".json"):
            rows = json.load(open(os.path.join(folder, name), encoding="utf-8"))
            out[name[:-5]] = {r["id"]: r["data"] for r in rows}
    return out


def load_json(backup, *parts):
    path = os.path.join(backup, *parts)
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    before, after = sys.argv[1], sys.argv[2]
    a, b = load_docs(before), load_docs(after)
    problems, notes = [], []

    print(f"before: {os.path.basename(before)}")
    print(f"after:  {os.path.basename(after)}\n")
    print(f"{'collection':16}{'before':>8}{'after':>8}{'new':>6}{'changed':>9}{'LOST':>6}")
    for c in sorted(set(a) | set(b)):
        A, B = a.get(c, {}), b.get(c, {})
        lost = sorted(set(A) - set(B))
        new = sorted(set(B) - set(A))
        changed = sorted(k for k in set(A) & set(B) if A[k] != B[k])
        print(f"{c:16}{len(A):>8}{len(B):>8}{len(new):>6}{len(changed):>9}{len(lost):>6}")
        if lost:
            problems.append(f"{c}: {len(lost)} document(s) LOST: {', '.join(lost)}")
        for k in set(A) & set(B):
            gone = set(A[k]) - set(B[k])
            if gone:
                problems.append(f"{c}/{k}: field(s) removed: {', '.join(sorted(gone))}")
        for k in changed:
            for f in ("history", "thread"):
                if isinstance(A[k].get(f), list) and len(B[k].get(f) or []) < len(A[k][f]):
                    problems.append(f"{c}/{k}: {f} shrank {len(A[k][f])} -> {len(B[k][f])}")

    for table in ("members", "ig_connections"):
        A, B = load_json(before, "data", table + ".json"), load_json(after, "data", table + ".json")
        state = "identical" if A == B else "CHANGED"
        print(f"\n{table}: {len(A)} -> {len(B)} ({state})")
        if len(B) < len(A):
            problems.append(f"{table}: {len(A) - len(B)} row(s) LOST")
        elif A != B:
            notes.append(f"{table} changed: review it — this migration should not touch it")

    A, B = load_json(before, "auth_users.json"), load_json(after, "auth_users.json")
    print(f"auth users: {len(A)} -> {len(B)}")
    goneu = {u["email"] for u in A} - {u["email"] for u in B}
    if goneu:
        problems.append("auth account(s) LOST: " + ", ".join(sorted(goneu)))

    mb = json.load(open(os.path.join(after, "manifest.json"), encoding="utf-8"))
    ma = json.load(open(os.path.join(before, "manifest.json"), encoding="utf-8"))
    print(f"storage objects: {ma.get('storage_objects')} -> {mb.get('storage_objects')}")
    if (mb.get("storage_objects") or 0) < (ma.get("storage_objects") or 0):
        problems.append("storage object(s) LOST")

    same = [c for c in sorted(set(ma.get("docs_checksums", {})) & set(mb.get("docs_checksums", {})))
            if ma["docs_checksums"][c] == mb["docs_checksums"][c]]
    if same:
        print("\nbyte-identical collections: " + ", ".join(s.split("/")[-1] for s in same))

    print()
    for n in notes:
        print("NOTE:    " + n)
    for p in problems:
        print("PROBLEM: " + p)
    print("\nnothing lost" if not problems else f"\n{len(problems)} integrity problem(s) — DO NOT PROCEED")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
