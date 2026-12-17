"""Shared helpers for restoring and verifying a backup made by backup_supabase.py.

build_restore_sql(): one SQL script in a safe order
  1. schema.sql (tables, constraints, functions, RLS, policies, grants, publication, buckets)
  2. data (members first, then docs, then the rest), inserted with ON CONFLICT DO NOTHING
  3. triggers.sql
  4. kick_watcher DISABLED, so a restored copy can never wake the production agents on GitHub
verify(): compares restored rows with the backup manifest (counts and per-collection sha256).
"""
import hashlib, json, os

PRODUCTION_REFS = {"dmpyizhgwuogusqoftxr"}
LOAD_ORDER = ["members", "docs"]


def ql(v):
    return "null" if v is None else "'" + str(v).replace("'", "''") + "'"


def qi(s):
    return '"' + s.replace('"', '""') + '"'


def canon(o):
    return json.dumps(o, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def docs_checksum(rows):
    return hashlib.sha256(canon(sorted(([r["id"], r["data"]] for r in rows), key=lambda x: x[0])).encode("utf-8")).hexdigest()


def load_manifest(backup_dir):
    with open(os.path.join(backup_dir, "manifest.json"), encoding="utf-8") as f:
        return json.load(f)


def check_files(backup_dir):
    """Every file listed in the manifest exists with the recorded sha256."""
    bad = []
    for rel, meta in load_manifest(backup_dir)["files"].items():
        p = os.path.join(backup_dir, rel)
        if not os.path.exists(p):
            bad.append(f"missing {rel}")
            continue
        with open(p, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() != meta["sha256"]:
                bad.append(f"sha256 mismatch {rel}")
    return bad


def _literal(v, col_type):
    if v is None:
        return "null"
    if col_type == "jsonb":
        return ql(json.dumps(v, ensure_ascii=False)) + "::jsonb"
    return ql(v)


def data_sql(backup_dir, skip_tables=()):
    m = load_manifest(backup_dir)
    tables = sorted(m["row_counts"], key=lambda t: (LOAD_ORDER.index(t) if t in LOAD_ORDER else 99, t))
    out = []
    for t in tables:
        if t in skip_tables:
            out.append(f"-- skipped table {t}")
            continue
        with open(os.path.join(backup_dir, "data", f"{t}.json"), encoding="utf-8") as f:
            rows = json.load(f)
        out.append(f"-- {t}: {len(rows)} rows")
        for r in rows:
            cols = list(r.keys())
            vals = [_literal(r[c], "jsonb" if isinstance(r[c], (dict, list)) else "text") for c in cols]
            out.append(f"insert into public.{qi(t)} ({', '.join(qi(c) for c in cols)}) values ({', '.join(vals)}) on conflict do nothing;")
    return "\n".join(out) + "\n"


def build_restore_sql(backup_dir, keep_kick_watcher=False, skip_tables=()):
    with open(os.path.join(backup_dir, "schema.sql"), encoding="utf-8") as f:
        schema = f.read()
    with open(os.path.join(backup_dir, "triggers.sql"), encoding="utf-8") as f:
        triggers = f.read()
    tail = "" if keep_kick_watcher else (
        "\n-- Safety: a restored copy must never dispatch the production agents.\n"
        "alter table public.docs disable trigger kick_watcher;\n")
    return "\n".join(["-- RESTORE: schema", schema, "-- RESTORE: data", data_sql(backup_dir, skip_tables),
                      "-- RESTORE: triggers", triggers, tail])


def verify(backup_dir, restored_docs, restored_counts):
    """restored_docs: list of {collection,id,data}; restored_counts: {table: n}. Returns list of problems."""
    m = load_manifest(backup_dir)
    problems = []
    for t, n in m["row_counts"].items():
        if restored_counts.get(t) != n:
            problems.append(f"{t}: backup {n} rows, restored {restored_counts.get(t)}")
    by = {}
    for r in restored_docs:
        by.setdefault(r["collection"], []).append(r)
    for key, meta in m["docs_checksums"].items():
        c = key.split("/", 1)[1]
        rows = by.get(c, [])
        if len(rows) != meta["rows"]:
            problems.append(f"docs/{c}: backup {meta['rows']} rows, restored {len(rows)}")
        elif docs_checksum(rows) != meta["sha256"]:
            problems.append(f"docs/{c}: checksum differs")
    return problems
