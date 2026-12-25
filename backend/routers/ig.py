"""Instagram: connect, check, insights, publish.

Everything a person can start here is owner-only, exactly as production is
(`ownerFrom` in control-room/api/ig.js). Everything that can reach Instagram
goes through services/approval_service.py first — the owner's "Post now", the
scheduler's due sweep and any retry all use the same gate.

The OAuth callback is the one unauthenticated route: Meta calls it. It is
protected by the signed, expiring `state` instead, compared in constant time.
"""
from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import RedirectResponse

from core import audit, config
from core.permissions import P_IG_CONNECT
from core.validation import clean_account_id
from dependencies.auth import Principal, require_cron, require_permission, require_publisher
from models.schemas import IgRequest
from services import ig_connection_service as connections
from services import instagram_service as meta
from services import publishing_service as publishing
from services import upload_post_service as upload_post

log = logging.getLogger("gomax.ig")
router = APIRouter(tags=["instagram"])

require_connect = require_permission(P_IG_CONNECT)


def _settings_redirect(suffix: str = "") -> RedirectResponse:
    return RedirectResponse(config.SITE_URL.rstrip("/") + suffix + "#settings", status_code=302)


# --------------------------------------------------------------------------
# Connecting — owner only
# --------------------------------------------------------------------------
@router.post("/api/ig/connect")
async def connect(body: IgRequest, principal: Principal = Depends(require_connect)):
    """Start a connection for one account, through that account's provider."""
    account = clean_account_id(body.account or "main")
    workspace = body.workspace_id or connections.workspace_of(account)
    provider = connections.provider_of(account)

    if provider == connections.PROVIDER_UPLOAD_POST:
        if not config.UPLOAD_POST_API_KEY:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                                detail="Upload-Post is not configured (UPLOAD_POST_API_KEY).")
        url = await upload_post.connect_url(account)
    else:
        if not (config.META_APP_ID and config.META_APP_SECRET):
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                                detail="Meta sign-in is not configured (META_APP_ID / META_APP_SECRET).")
        url = meta.oauth_url(account, workspace)

    audit.allowed(principal, "ig:connect", f"{provider}:{account}")
    return {"ok": True, "provider": provider, "url": url}


@router.post("/api/ig/status")
async def connection_status(body: IgRequest, principal: Principal = Depends(require_connect)):
    """Is this account connected, and as which handle. Never returns a token."""
    account = clean_account_id(body.account or "main")
    if connections.provider_of(account) == connections.PROVIDER_UPLOAD_POST:
        try:
            checked = await upload_post.check(account)
        except Exception as exc:
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
        handle = ("@" + checked["handle"].lstrip("@")) if checked.get("handle") else None
        patch = {"provider": connections.PROVIDER_UPLOAD_POST, "connected": checked["connected"]}
        if handle:
            patch["handle"] = handle
        connections.update_account(account, patch)
        return {"ok": True, **checked, "provider": connections.PROVIDER_UPLOAD_POST}
    return {"ok": True, **connections.connection_status(account)}


@router.get("/api/ig/callback")
async def callback(request: Request, state: str = Query(default=""), code: str = Query(default=""),
                   error: str = Query(default="")):
    """Meta sends the owner back here. Authorized by the signed `state` only."""
    verified = meta.verify_state(state)
    if not verified:
        audit.denied(None, "ig:callback", "state", "bad or expired state")
        return _settings_redirect("/?ig=failed")
    account, workspace = verified
    if error or not code:
        return _settings_redirect("/?ig=cancelled")

    try:
        token_data = await meta.exchange_code(code)
        token = token_data["access_token"]
        accounts = await meta.granted_instagram_accounts(token)
        if not accounts:
            raise RuntimeError("No Instagram account was shared in the Meta sign-in")

        wanted = str(connections.account_meta(account).get("handle") or "").lstrip("@").lower()
        chosen = next((a for a in accounts if (a.get("username") or "").lower() == wanted), accounts[0])

        connections.save_connection(
            account,
            ig_user_id=chosen["id"],
            username=chosen.get("username", ""),
            account_type="BUSINESS",
            token=token,
            workspace_id=workspace,
        )
        connections.update_account(account, {
            "provider": connections.PROVIDER_META,
            "connected": True,
            "handle": ("@" + chosen["username"]) if chosen.get("username") else None,
            "alsoShared": ["@" + a["username"] for a in accounts if a["id"] != chosen["id"] and a.get("username")],
        })
    except Exception as exc:
        log.warning("Instagram callback failed for %s: %s", account, exc)
        return _settings_redirect("/?ig=failed")

    return _settings_redirect("/?ig=connected")


# --------------------------------------------------------------------------
# Insights — members may read, the token never leaves the server
# --------------------------------------------------------------------------
@router.post("/api/ig/insights")
async def insights(body: IgRequest, principal: Principal = Depends(require_connect)):
    account = clean_account_id(body.account or "main")
    conn = connections.get_connection(account)
    if not conn or not conn.get("token"):
        return {"ok": True, "insights": {}}
    try:
        data = await meta.get_insights(conn["ig_user_id"], conn["token"])
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    return {"ok": True, "insights": data}


# --------------------------------------------------------------------------
# Publishing — the approval gate decides, for people and machines alike
# --------------------------------------------------------------------------
@router.post("/api/ig/publish")
async def publish(body: IgRequest, principal: Principal = Depends(require_publisher)):
    account = clean_account_id(body.account or "main")
    record = await publishing.publish(
        str(body.postId or ""), account, principal,
        workspace_id=body.workspace_id or None,
    )
    audit.allowed(principal, "ig:publish", f"{body.postId}/{account}")
    return {"ok": True, **record}


@router.post("/api/ig/due")
async def publish_due(principal: Principal = Depends(require_cron)):
    """Scheduler only: publish every approved, due post on a 'Claude posts' account."""
    result = await publishing.publish_due(principal)
    return {"ok": True, **result}


# --------------------------------------------------------------------------
# Compatibility: the single ?action= entry point the old frontend calls
# --------------------------------------------------------------------------
@router.post("/api/ig")
async def ig_actions(request: Request, action: str = Query(...), body: IgRequest | None = None):
    """Same URLs and actions as production, routed to the handlers above.

    Each action resolves its own dependency, so the authorization is identical
    to calling the dedicated route.
    """
    body = body or IgRequest()

    if action in ("start", "upconnect"):
        principal = await require_connect(request, await _member(request))
        return await connect(body, principal)
    if action in ("upcheck", "check", "status"):
        principal = await require_connect(request, await _member(request))
        return await connection_status(body, principal)
    if action in ("fetchinsights", "insights"):
        principal = await require_connect(request, await _member(request))
        return await insights(body, principal)
    if action == "publish":
        principal = await require_publisher(request)
        return await publish(body, principal)
    if action == "due":
        principal = await require_cron(request)
        return await publish_due(principal)

    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Unknown action: {action}")


@router.get("/api/ig")
async def ig_actions_get(request: Request, action: str = Query(...), state: str = Query(default=""),
                         code: str = Query(default=""), error: str = Query(default="")):
    """The OAuth redirect production registered with Meta: /api/ig?action=callback."""
    if action == "callback":
        return await callback(request, state=state, code=code, error=error)
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Unknown action: {action}")


async def _member(request: Request) -> Principal:
    from dependencies.auth import get_current_user, require_member
    return await require_member(request, await get_current_user(request))
