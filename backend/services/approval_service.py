"""The one publishing approval gate.

Every path that can reach Instagram — the owner's "Post now", the scheduler's
due sweep, a retry, any future endpoint — calls `validate_publish()` here, and
nothing else is allowed to decide that a post may go out.

The rule it preserves, unchanged from `control-room/api/ig.js` and from
CLAUDE.md: nothing is published without an approval of that EXACT version.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from fastapi import HTTPException, status

from core import config
from services.supabase_service import get_service_client

log = logging.getLogger("gomax.publishing")

POSTS = "posts"
APPROVALS = "approvals"


class ApprovalError(HTTPException):
    """A publish was refused by the gate. 409: the post's state forbids it."""

    def __init__(self, detail: str, code: int = status.HTTP_409_CONFLICT):
        super().__init__(status_code=code, detail=detail)


class PublishPlan:
    """A validated, claimed permission to publish one post to one account."""

    __slots__ = ("post_id", "account", "post", "approval", "version", "claimed")

    def __init__(self, post_id: str, account: str, post: dict[str, Any],
                 approval: dict[str, Any], version: int, claimed: bool):
        self.post_id = post_id
        self.account = account
        self.post = post
        self.approval = approval
        self.version = version
        self.claimed = claimed


# --------------------------------------------------------------------------
# Reads
# --------------------------------------------------------------------------
def get_doc(collection: str, doc_id: str) -> dict[str, Any] | None:
    sb = get_service_client()
    res = sb.table("docs").select("data").eq("collection", collection).eq("id", doc_id).limit(1).execute()
    rows = res.data or []
    return (rows[0].get("data") or {}) if rows else None


def post_version(post: dict[str, Any]) -> int:
    try:
        return int(post.get("version") or 1)
    except (TypeError, ValueError):
        return 1


def accounts_of(post: dict[str, Any]) -> list[str]:
    accounts = post.get("accounts") or []
    return list(accounts) if accounts else ["main"]


def is_approved_now(post: dict[str, Any], approval: dict[str, Any] | None) -> bool:
    """Exactly the production rule `approvedNow(p, appr)`."""
    if not approval:
        return False
    if approval.get("decision") != "yes":
        return False
    try:
        approved_version = int(approval.get("version"))
    except (TypeError, ValueError):
        return False
    return approved_version == post_version(post)


def cover_approved(post_id: str, post: dict[str, Any]) -> bool:
    if not (post.get("cover") or {}).get("src"):
        return False
    appr = get_doc(APPROVALS, f"{post_id}__cover")
    return bool(appr and appr.get("decision") == "yes")


# --------------------------------------------------------------------------
# The gate
# --------------------------------------------------------------------------
def validate_publish(post_id: str, account: str, *, workspace_id: str | None = None,
                     claim: bool = True) -> PublishPlan:
    """Validate — and atomically claim — one publish. Raises on any failure.

    Order is the documented target flow: post, workspace/account, approval
    record, decision, exact version, publishing state; then the claim, then the
    approval is re-read so a revocation during the claim still stops it.
    """
    if not post_id:
        raise ApprovalError("No post was given.", status.HTTP_400_BAD_REQUEST)
    if not account:
        raise ApprovalError("No account was given.", status.HTTP_400_BAD_REQUEST)

    post = get_doc(POSTS, post_id)
    if post is None:
        raise ApprovalError("No such post.", status.HTTP_404_NOT_FOUND)

    if post.get("status") == "archived":
        raise ApprovalError("This post is archived.")

    if account not in accounts_of(post):
        raise ApprovalError("This post isn't set for that account.")

    if workspace_id and post.get("business") and post["business"] != workspace_id:
        raise ApprovalError("This post belongs to another workspace.", status.HTTP_403_FORBIDDEN)

    already = (post.get("published") or {}).get(account)
    if already:
        return PublishPlan(post_id, account, post, {}, post_version(post), claimed=False)

    approval = get_doc(APPROVALS, post_id)
    if not approval:
        raise ApprovalError("This post has not been approved yet.")
    if approval.get("decision") != "yes":
        raise ApprovalError("This post has not been approved.")
    if not is_approved_now(post, approval):
        raise ApprovalError(
            f"The approval is for version {approval.get('version')!r} but the post is now "
            f"version {post_version(post)}. It needs approving again."
        )

    version = post_version(post)
    claimed = False
    if claim:
        claimed = _claim(post_id, account, version)
        if not claimed:
            raise ApprovalError("This post is already being published. Try again in a minute.")
        # Re-read after the claim: an approval withdrawn in between must still stop us.
        fresh_post = get_doc(POSTS, post_id) or post
        fresh_approval = get_doc(APPROVALS, post_id)
        if not is_approved_now(fresh_post, fresh_approval):
            release(post_id, account)
            raise ApprovalError("The approval changed while publishing was starting. Nothing was sent.")
        if (fresh_post.get("published") or {}).get(account):
            release(post_id, account)
            return PublishPlan(post_id, account, fresh_post, fresh_approval or {}, version, claimed=False)
        post, approval = fresh_post, fresh_approval or approval

    return PublishPlan(post_id, account, post, approval, version, claimed=claimed)


# --------------------------------------------------------------------------
# Atomic claim (supabase/publish_claim.sql)
# --------------------------------------------------------------------------
def _claim(post_id: str, account: str, version: int) -> bool:
    sb = get_service_client()
    try:
        res = sb.rpc("claim_publish", {
            "p_id": post_id,
            "p_account": account,
            "p_version": version,
            "p_ttl_seconds": config.PUBLISH_CLAIM_TTL_SECONDS,
        }).execute()
    except Exception as exc:
        if config.REQUIRE_PUBLISH_CLAIM:
            log.error("publish claim unavailable: %s", type(exc).__name__)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Publishing is not available: the database publish lock is missing. "
                       "Apply supabase/publish_claim.sql.",
            ) from exc
        log.warning("publish claim unavailable, continuing without a lock: %s", type(exc).__name__)
        return True
    data = res.data
    if isinstance(data, list):
        data = data[0] if data else {}
    return bool((data or {}).get("claimed"))


def release(post_id: str, account: str) -> None:
    """Give the claim back after a failure, so a retry is possible at once."""
    sb = get_service_client()
    try:
        sb.rpc("release_publish_claim", {"p_id": post_id, "p_account": account}).execute()
    except Exception as exc:
        log.warning("could not release the publish claim for %s/%s: %s", post_id, account, type(exc).__name__)


# --------------------------------------------------------------------------
# Result
# --------------------------------------------------------------------------
def _now_ist() -> str:
    from datetime import timedelta
    ist = timezone(timedelta(hours=5, minutes=30))
    dt = datetime.now(ist)
    hour = dt.hour % 12 or 12
    ampm = "am" if dt.hour < 12 else "pm"
    return f"{dt.day} {dt.strftime('%b')}, {hour}:{dt.strftime('%M')} {ampm}"


def record_publish(plan: PublishPlan, result: dict[str, Any], by: str, where: str) -> dict[str, Any]:
    """Write the published record and one history line. Clears the claim."""
    sb = get_service_client()
    post = get_doc(POSTS, plan.post_id) or plan.post
    record = {**result, "at": datetime.now(timezone.utc).isoformat(), "by": by, "version": plan.version}
    published = {**(post.get("published") or {}), plan.account: record}
    publishing = {k: v for k, v in (post.get("publishing") or {}).items() if k != plan.account}
    link = result.get("permalink")
    history = list(post.get("history") or [])
    history.append({
        "when": _now_ist(),
        "what": f"Published on {where}" + (f": {link}" if link else ""),
        "by": by,
    })
    sb.rpc("doc_merge", {
        "c": POSTS,
        "i": plan.post_id,
        "patch": {"published": published, "publishing": publishing, "history": history[-30:]},
    }).execute()
    return record
