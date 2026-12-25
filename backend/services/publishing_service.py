"""Publishing: one path from a request to Instagram, for every caller.

    publish request (owner, scheduler, retry, any endpoint)
      -> approval_service.validate_publish()   the gate, always
      -> the account's provider (Meta or Upload-Post)
      -> approval_service.record_publish()     result + history
"""
from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import HTTPException, status

from services import approval_service as gate
from services import ig_connection_service as connections
from services import instagram_service as meta
from services import upload_post_service as upload_post

log = logging.getLogger("gomax.publishing")

IST = timezone(timedelta(hours=5, minutes=30))
ACCOUNT_ID = re.compile(r"^[a-z0-9_-]{1,20}$")


def valid_account_id(account_id: str) -> bool:
    return bool(ACCOUNT_ID.match(account_id or ""))


def is_due(post: dict[str, Any]) -> bool:
    """Same window as production: due, and not more than 36 hours ago."""
    date = post.get("date")
    if not date:
        return False
    match = re.match(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm)?", str(post.get("time") or "7:30 pm"), re.I)
    if not match:
        return False
    hour = int(match.group(1)) % 12
    if (match.group(3) or "pm").lower() == "pm":
        hour += 12
    try:
        when = datetime.fromisoformat(f"{date}T{hour:02d}:{match.group(2) or '00'}:00").replace(tzinfo=IST)
    except ValueError:
        return False
    now = datetime.now(IST)
    return when <= now < when + timedelta(hours=36)


async def publish(post_id: str, account: str, principal, *, workspace_id: str | None = None) -> dict[str, Any]:
    """Publish one post to one account. Raises unless the gate allows it."""
    if not valid_account_id(account):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unknown account.")

    plan = gate.validate_publish(post_id, account, workspace_id=workspace_id)
    if not plan.claimed:
        already = (plan.post.get("published") or {}).get(account)
        if already:
            return {"already": True, **already}

    by = principal.label()
    use_cover = gate.cover_approved(post_id, plan.post)
    provider = connections.provider_of(account)

    try:
        if provider == connections.PROVIDER_UPLOAD_POST:
            result = await upload_post.publish_post(account, plan.post, use_cover=use_cover)
            where = connections.account_meta(account).get("handle") or account
            where = f"{where} via Upload-Post"
        else:
            conn = connections.get_connection(account)
            if not conn or not conn.get("token"):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="This account isn't connected yet (Settings → Instagram accounts → Connect).",
                )
            result = await meta.publish_post(conn["ig_user_id"], conn["token"], plan.post, use_cover=use_cover)
            where = "@" + conn["username"] if conn.get("username") else account
    except HTTPException:
        gate.release(post_id, account)
        raise
    except Exception as exc:
        gate.release(post_id, account)
        log.warning("publish failed for %s/%s: %s", post_id, account, exc)
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

    record = gate.record_publish(plan, result, by, where)
    log.info("published %s to %s by %s", post_id, account, by)
    return record


async def publish_due(principal) -> dict[str, Any]:
    """The scheduler's sweep: every approved, due post on a 'Claude posts' account.

    Each one goes through exactly the same gate as a manual publish.
    """
    from services.supabase_service import get_service_client

    auto_accounts = [a["id"] for a in connections.account_list()
                     if a.get("postedBy") == "claude" and a.get("connected") and a.get("id")]
    if not auto_accounts:
        return {"done": [], "failed": [], "skipped": "no accounts are set to Claude posts"}

    sb = get_service_client()
    rows = sb.table("docs").select("id,data").eq("collection", "posts").execute().data or []

    done, failed = [], []
    for row in rows:
        post = row.get("data") or {}
        if post.get("status") == "archived" or not is_due(post):
            continue
        for account in auto_accounts:
            if account not in gate.accounts_of(post):
                continue
            if (post.get("published") or {}).get(account):
                continue
            if not gate.is_approved_now(post, gate.get_doc("approvals", row["id"])):
                continue
            try:
                result = await publish(row["id"], account, principal)
                done.append({"post": row["id"], "account": account, "result": result})
            except HTTPException as exc:
                failed.append({"post": row["id"], "account": account, "why": str(exc.detail)})
            except Exception as exc:  # never let one post stop the sweep
                failed.append({"post": row["id"], "account": account, "why": str(exc)})
    return {"done": done, "failed": failed}
