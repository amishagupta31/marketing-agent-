"""Read-only production audit for the GoMax Control Room.

Runs SELECT statements only, through the Supabase Management API, and compares
what it finds with a backup taken by scripts/backup/backup_supabase.py.

It refuses to send anything that is not a read: every statement must begin with
SELECT or WITH, and any of INSERT/UPDATE/DELETE/DROP/ALTER/CREATE/TRUNCATE/GRANT/
REVOKE/COPY/CALL/DO anywhere in the text aborts the run before a request is made.

No value of any secret, and no Instagram token, is read, printed or stored.

  python scripts/qa/production_audit.py --backup <backup dir> [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PROJECT_REF = "dmpyizhgwuogusqoftxr"
API = "https://api.supabase.com/v1"

FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|alter|create|truncate|grant|revoke|copy|call|do|"
    r"vacuum|reindex|comment|refresh|set|reset|begin|commit|rollback)\b", re.I)


def env(name: str) -> str:
    if os.environ.get(name):
        return os.environ[name]
    for candidate in (".env.local", ".env"):
        path = os.path.join(ROOT, candidate)
        if os.path.exists(path):
            for line in open(path, encoding="utf-8-sig"):
                if line.strip().startswith(name + "="):
                    return line.split("=", 1)[1].strip()
    return ""


def assert_read_only(sql: str) -> None:
    body = re.sub(r"--[^\n]*", " ", sql)
    stripped = body.strip().lower()
    if not (stripped.startswith("select") or stripped.startswith("with")):
        sys.exit("REFUSED: a statement does not begin with SELECT or WITH")
    hit = FORBIDDEN.search(body)
    if hit:
        sys.exit(f"REFUSED: the statement contains {hit.group(0)!r}")


def query(sql: str, token: str):
    assert_read_only(sql)
    request = urllib.request.Request(
        f"{API}/projects/{PROJECT_REF}/database/query",
        method="POST",
        data=json.dumps({"query": sql, "read_only": True}).encode(),
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json",
                 "User-Agent": "gomax-production-audit"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            raw = response.read()
            return json.loads(raw) if raw else []
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "ignore")[:300]
        sys.exit(f"Query failed: HTTP {exc.code}: {detail}\nSQL: {sql[:120]}")


QUERIES: dict[str, str] = {
    "table_counts": """
        select 'docs' as t, count(*) as n from public.docs
        union all select 'members', count(*) from public.members
        union all select 'ig_connections', count(*) from public.ig_connections
        order by t""",
    "collection_counts": """
        select collection, count(*) as n, max(updated_at) as last_change
        from public.docs group by collection order by collection""",
    "members": "select email, role, name from public.members order by email",
    "auth_users": """
        select id::text, email, (email_confirmed_at is not null) as confirmed,
               created_at::text, last_sign_in_at::text
        from auth.users order by created_at""",
    "ig_connections": """
        select account_id, ig_user_id, username, account_type,
               created_at::text, refreshed_at::text,
               (token is not null and length(token) > 0) as has_token
        from public.ig_connections order by account_id""",
    "accounts_meta": """
        select jsonb_array_elements(data->'list') as account
        from public.docs where collection = 'meta' and id = 'accounts'""",
    "published_posts": """
        select id, data->>'version' as version, jsonb_object_keys(data->'published') as account
        from public.docs where collection = 'posts' and data ? 'published' order by id""",
    "approvals": """
        select id, data->>'decision' as decision, data->>'version' as version
        from public.docs where collection = 'approvals' order by id""",
    "recent_changes": """
        select collection, id, updated_at::text
        from public.docs order by updated_at desc limit 25""",
    "publish_claim_functions": """
        select proname from pg_proc
        where proname in ('claim_publish', 'release_publish_claim')""",
    "policies": """
        select schemaname, tablename, policyname, cmd
        from pg_policies where schemaname in ('public', 'storage') order by tablename, policyname""",
    "docs_publishing_key": """
        select count(*) as n from public.docs
        where collection = 'posts' and data ? 'publishing'""",
    "docs_ig_connections_collection": """
        select count(*) as n from public.docs where collection = 'ig_connections'""",
    "storage_objects": "select count(*) as n from storage.objects",
    "workspace_columns": """
        select table_name, column_name from information_schema.columns
        where table_schema = 'public' and column_name in ('workspace_id', 'user_id', 'suspended_at', 'active')
        order by table_name, column_name""",
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--backup", help="backup folder from scripts/backup/backup_supabase.py")
    parser.add_argument("--json", help="write the raw findings here")
    args = parser.parse_args()

    token = env("SUPABASE_ACCESS_TOKEN")
    if not token:
        sys.exit("SUPABASE_ACCESS_TOKEN is not set (.env.local)")

    findings = {name: query(sql, token) for name, sql in QUERIES.items()}

    print(f"=== Production read-only audit · project {PROJECT_REF}")
    for name, rows in findings.items():
        print(f"\n--- {name}")
        if not rows:
            print("  (none)")
            continue
        for row in rows if isinstance(rows, list) else [rows]:
            print("  " + json.dumps(row, default=str))

    if args.backup:
        manifest_path = os.path.join(args.backup, "manifest.json")
        manifest = json.load(open(manifest_path, encoding="utf-8"))
        print(f"\n=== Compared with backup {manifest['taken_at_utc']}")
        live = {r["t"]: r["n"] for r in findings["table_counts"]}
        for table, was in manifest["row_counts"].items():
            now = live.get(table)
            mark = "same" if now == was else ("GREW" if (now or 0) > was else "SHRANK")
            print(f"  {table:16} backup {was:5}  live {now:5}  {mark}")
        live_collections = {r["collection"]: r["n"] for r in findings["collection_counts"]}
        for key, info in manifest["docs_checksums"].items():
            collection = key.split("/", 1)[1]
            now = live_collections.get(collection, 0)
            mark = "same" if now == info["rows"] else ("GREW" if now > info["rows"] else "SHRANK")
            print(f"  docs/{collection:12} backup {info['rows']:5}  live {now:5}  {mark}")
        for collection in sorted(set(live_collections) - {k.split('/', 1)[1] for k in manifest["docs_checksums"]}):
            print(f"  docs/{collection:12} backup     -  live {live_collections[collection]:5}  NEW")

    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump(findings, handle, indent=1, default=str)
        print(f"\nRaw findings: {args.json}")


if __name__ == "__main__":
    main()
