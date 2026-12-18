from fastapi import APIRouter, Request, HTTPException, Query
from services.supabase_service import verify_token, get_service_client
from services.instagram_service import oauth_url, exchange_code, get_ig_accounts, get_insights, publish_reel
from models.schemas import IgRequest

router = APIRouter()


def _get_connection(workspace_id: str, account_id: str) -> dict | None:
    sb = get_service_client()
    res = (
        sb.from_("docs")
        .select("data")
        .eq("collection", "ig_connections")
        .eq("id", f"{workspace_id}:{account_id}")
        .single()
        .execute()
    )
    return res.data["data"] if res.data else None


def _save_connection(workspace_id: str, account_id: str, data: dict) -> None:
    sb = get_service_client()
    sb.from_("docs").upsert({
        "collection": "ig_connections",
        "id": f"{workspace_id}:{account_id}",
        "data": {**data, "workspace_id": workspace_id},
    }).execute()


async def _auth(req: Request):
    token = req.headers.get("Authorization", "").replace("Bearer ", "")
    if not token:
        raise HTTPException(status_code=401, detail="No token")
    user = await verify_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user


@router.post("/api/ig")
async def ig_handler(req: Request, action: str = Query(...), body: IgRequest = None):
    if body is None:
        body = IgRequest()

    account = body.account or "main"
    workspace_id = body.workspace_id or "gomax"

    if action == "upconnect":
        await _auth(req)
        url = oauth_url(account, workspace_id)
        return {"ok": True, "url": url}

    if action == "upcheck":
        await _auth(req)
        conn = _get_connection(workspace_id, account)
        if not conn or not conn.get("access_token"):
            return {"ok": True, "connected": False}
        return {"ok": True, "connected": True, "handle": conn.get("handle", "")}

    if action == "start":
        await _auth(req)
        url = oauth_url(account, workspace_id)
        return {"ok": True, "url": url}

    if action == "callback":
        code = req.query_params.get("code")
        state = req.query_params.get("state", f"{account}:{workspace_id}")
        parts = state.split(":")
        acc_id = parts[0] if parts else account
        ws_id = parts[1] if len(parts) > 1 else workspace_id
        try:
            token_data = await exchange_code(code)
            access_token = token_data.get("access_token")
            # Get IG accounts linked to this token
            accounts = await get_ig_accounts(access_token)
            ig = None
            for page in accounts:
                ig = page.get("instagram_business_account")
                if ig:
                    break
            if ig:
                _save_connection(ws_id, acc_id, {
                    "access_token": access_token,
                    "ig_user_id": ig["id"],
                    "handle": ig.get("username", ""),
                    "name": ig.get("name", ""),
                })
            return {"ok": True}
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

    if action == "fetchaccounts":
        await _auth(req)
        conn = _get_connection(workspace_id, account)
        if not conn:
            return {"ok": True, "accounts": []}
        try:
            accounts = await get_ig_accounts(conn["access_token"])
            return {"ok": True, "accounts": accounts}
        except Exception as e:
            raise HTTPException(status_code=502, detail=str(e))

    if action == "fetchinsights":
        await _auth(req)
        conn = _get_connection(workspace_id, account)
        if not conn:
            return {"ok": True, "insights": {}}
        try:
            data = await get_insights(conn["ig_user_id"], conn["access_token"])
            return {"ok": True, "insights": data}
        except Exception as e:
            raise HTTPException(status_code=502, detail=str(e))

    if action == "publish":
        await _auth(req)
        conn = _get_connection(workspace_id, account)
        if not conn:
            raise HTTPException(status_code=400, detail="Account not connected")
        # Get post data from Supabase
        sb = get_service_client()
        post_res = sb.from_("docs").select("data").eq("collection", "posts").eq("id", body.postId).single().execute()
        if not post_res.data:
            raise HTTPException(status_code=404, detail="Post not found")
        post = post_res.data["data"]
        video_url = post.get("media", {}).get("src", "")
        caption = post.get("caption", "")
        if not video_url:
            raise HTTPException(status_code=400, detail="No video URL in post")
        try:
            result = await publish_reel(conn["ig_user_id"], conn["access_token"], video_url, caption)
            return {"ok": True, **result}
        except Exception as e:
            raise HTTPException(status_code=502, detail=str(e))

    raise HTTPException(status_code=400, detail=f"Unknown action: {action}")
