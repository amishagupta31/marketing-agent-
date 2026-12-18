from fastapi import APIRouter, Request, HTTPException
from datetime import datetime
from services.anthropic_service import get_reply
from services.supabase_service import verify_token, merge_doc
from models.schemas import ReplyRequest

router = APIRouter()


@router.post("/api/reply")
async def reply(req: Request, body: ReplyRequest):
    # Auth
    token = req.headers.get("Authorization", "").replace("Bearer ", "")
    if not token:
        raise HTTPException(status_code=401, detail="No token")
    user = await verify_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")

    try:
        reply_text = await get_reply(body.thread, body.post)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    if not reply_text:
        return {"ok": True, "text": ""}

    now = datetime.now().strftime("%-d %b, %-I:%M %p")
    new_msg = {
        "who": "cl",
        "name": "Claude",
        "text": reply_text,
        "when": now,
    }

    # Append to thread and clear threadPending
    thread = body.thread + [new_msg]
    patch = {"thread": thread, "threadPending": False}

    try:
        await merge_doc(body.collection, body.id, patch)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB write failed: {e}")

    return {"ok": True, "text": reply_text}
