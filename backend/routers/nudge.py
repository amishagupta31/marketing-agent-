from fastapi import APIRouter, Request, HTTPException
from services.github_service import dispatch_workflow
from services.supabase_service import verify_token
from models.schemas import NudgeRequest

router = APIRouter()


@router.post("/api/nudge")
async def nudge(req: Request, body: NudgeRequest):
    token = req.headers.get("Authorization", "").replace("Bearer ", "")
    if not token:
        raise HTTPException(status_code=401, detail="No token")
    user = await verify_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")

    ok = await dispatch_workflow(agent=body.agent, payload=body.payload)
    if not ok:
        raise HTTPException(status_code=502, detail="GitHub dispatch failed")

    return {"ok": True}
