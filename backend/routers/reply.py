"""Claude's reply to a Control Room thread.

Authorization: an active member, and the same collection rule as the data API
— a thread may be written on a content document, never on an approval.
"""
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request, status

from core import audit
from core.permissions import P_AGENT_REPLY, is_forbidden_collection, required_permission_for_write
from core.validation import clean_collection, clean_doc_id
from dependencies.auth import Principal, require_permission
from models.schemas import ReplyRequest
from services.anthropic_service import get_reply
from services.supabase_service import merge_doc

router = APIRouter(tags=["agents"])


@router.post("/api/reply")
async def reply(body: ReplyRequest, request: Request,
                principal: Principal = Depends(require_permission(P_AGENT_REPLY))):
    collection, doc_id = clean_collection(body.collection), clean_doc_id(body.id)
    if is_forbidden_collection(collection):
        audit.denied(principal, "reply", f"{collection}/{doc_id}", "collection not available")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="That collection is not available through this API.")
    permission = required_permission_for_write(collection, doc_id)
    if not principal.can(permission):
        audit.denied(principal, permission, f"{collection}/{doc_id}", "permission denied")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the owner can change that.")

    try:
        reply_text = await get_reply(body.thread, body.post)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

    if not reply_text:
        return {"ok": True, "text": ""}

    now = datetime.now().strftime("%d %b, %I:%M %p").lstrip("0")
    thread = list(body.thread) + [{"who": "cl", "name": "Claude", "text": reply_text, "when": now}]

    try:
        await merge_doc(collection, doc_id, {"thread": thread, "threadPending": False})
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"DB write failed: {exc}") from exc

    return {"ok": True, "text": reply_text}
