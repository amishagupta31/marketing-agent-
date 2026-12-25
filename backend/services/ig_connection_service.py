"""One interface to an Instagram connection, whichever provider made it.

Two providers exist in production and both keep working:

  * "meta"       — Instagram API with Unified Login (Facebook Login for
                   Business + config_id). Produces a system-user token that
                   does not expire. Tokens live in `public.ig_connections`
                   (RLS on, no policies: server only).
  * "uploadpost" — Upload-Post, used while Meta's login is held back for this
                   app. No token of ours; the account is identified by the
                   Upload-Post user name derived from the account id.

The provider of an account is recorded on its entry in `meta/accounts`, which
is what the production Control Room already reads and writes. Nothing here
creates a second account record or a second place to store tokens.
"""
from __future__ import annotations

import logging
from typing import Any

from services.supabase_service import get_service_client

log = logging.getLogger("gomax.ig")

ACCOUNTS_DOC = ("meta", "accounts")
PROVIDER_META = "meta"
PROVIDER_UPLOAD_POST = "uploadpost"


def account_list() -> list[dict[str, Any]]:
    sb = get_service_client()
    res = (sb.table("docs").select("data")
           .eq("collection", ACCOUNTS_DOC[0]).eq("id", ACCOUNTS_DOC[1]).limit(1).execute())
    rows = res.data or []
    data = (rows[0].get("data") or {}) if rows else {}
    return list(data.get("list") or [])


def account_meta(account_id: str) -> dict[str, Any]:
    for a in account_list():
        if a.get("id") == account_id:
            return a
    return {}


def provider_of(account_id: str) -> str:
    """Which provider publishes for this account. Default: Meta's own API."""
    return str(account_meta(account_id).get("provider") or PROVIDER_META)


def workspace_of(account_id: str) -> str:
    return str(account_meta(account_id).get("business") or "gomax")


def update_account(account_id: str, patch: dict[str, Any]) -> None:
    """Merge one account's entry in meta/accounts, leaving the others alone."""
    sb = get_service_client()
    current = account_list()
    updated = [{**a, **patch} if a.get("id") == account_id else a for a in current]
    if not any(a.get("id") == account_id for a in current):
        updated = current + [{"id": account_id, **patch}]
    sb.rpc("doc_merge", {"c": ACCOUNTS_DOC[0], "i": ACCOUNTS_DOC[1], "patch": {"list": updated}}).execute()


# --------------------------------------------------------------------------
# Tokens — public.ig_connections, the table production already uses
# --------------------------------------------------------------------------
def get_connection(account_id: str) -> dict[str, Any] | None:
    sb = get_service_client()
    res = sb.table("ig_connections").select("*").eq("account_id", account_id).limit(1).execute()
    rows = res.data or []
    return rows[0] if rows else None


def save_connection(account_id: str, *, ig_user_id: str, username: str,
                    account_type: str, token: str, workspace_id: str = "gomax") -> None:
    """Upsert one account's token. The token never leaves the server."""
    from datetime import datetime, timezone
    sb = get_service_client()
    row = {
        "account_id": account_id,
        "ig_user_id": str(ig_user_id),
        "username": username or "",
        "account_type": account_type or "",
        "token": token,
        "refreshed_at": datetime.now(timezone.utc).isoformat(),
    }
    existing = get_connection(account_id)
    if existing is None:
        row["created_at"] = row["refreshed_at"]
    # workspace_id exists on the production table (written by control-room/api/ig.js).
    try:
        sb.table("ig_connections").upsert({**row, "workspace_id": workspace_id}).execute()
    except Exception:
        sb.table("ig_connections").upsert(row).execute()


def connection_status(account_id: str) -> dict[str, Any]:
    """What the UI may know: connected or not, and the handle. Never a token."""
    meta = account_meta(account_id)
    provider = provider_of(account_id)
    if provider == PROVIDER_UPLOAD_POST:
        return {
            "connected": bool(meta.get("connected")),
            "handle": meta.get("handle", ""),
            "provider": provider,
        }
    conn = get_connection(account_id)
    return {
        "connected": bool(conn and conn.get("token")),
        "handle": ("@" + conn["username"]) if (conn and conn.get("username")) else meta.get("handle", ""),
        "provider": provider,
    }
