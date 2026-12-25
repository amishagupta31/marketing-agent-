"""Wake the agents on GitHub. Members only; the token stays on the server."""
from fastapi import APIRouter, Depends, HTTPException, status

from core import audit
from core.permissions import P_AGENT_NUDGE
from dependencies.auth import Principal, require_permission
from models.schemas import NudgeRequest
from services.github_service import dispatch_workflow

router = APIRouter(tags=["agents"])


@router.post("/api/nudge")
async def nudge(body: NudgeRequest, principal: Principal = Depends(require_permission(P_AGENT_NUDGE))):
    ok = await dispatch_workflow(agent=body.agent, payload=body.payload)
    if not ok:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="GitHub dispatch failed")
    audit.allowed(principal, "agent:nudge", body.agent or "watcher")
    return {"ok": True}
