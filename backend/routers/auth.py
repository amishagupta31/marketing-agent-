"""Sign in, session lifecycle, invitation and password recovery.

One identity provider (Supabase Auth), one session (HttpOnly cookies set
here), one membership check (services/members_service.py). Invitation and
recovery stay separate business operations but share the token validation and
the password-setting code below.
"""
from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from core import audit, config
from core.validation import clean_email
from core.security import verify_access_token
from core.session import clear_session, set_session
from dependencies.auth import Principal, require_member
from services.members_service import get_membership
from services.supabase_service import get_auth_client, get_service_client

log = logging.getLogger("gomax.auth")
router = APIRouter(prefix="/api/auth", tags=["auth"])

GENERIC_LOGIN_ERROR = "Wrong email or password."
NOT_A_MEMBER = "You're not on the team list. Contact the owner."
LINK_EXPIRED = "This link has expired or has already been used. Ask the owner to send a new one."


class LoginBody(BaseModel):
    email: str
    password: str = Field(min_length=1)


class ResetBody(BaseModel):
    email: str


class SetPasswordBody(BaseModel):
    access_token: str = Field(min_length=1)
    password: str = Field(min_length=6)


def _ended(code: int, detail: str) -> JSONResponse:
    """End the session: the answer itself clears both cookies, so a stale or
    revoked session can never keep sitting in the browser."""
    response = JSONResponse(status_code=code, content={"detail": detail})
    clear_session(response)
    return response


def _sign_out_quietly(access_token: str | None) -> None:
    if not access_token:
        return
    try:
        get_service_client().auth.admin.sign_out(access_token)
    except Exception:
        pass


@router.post("/login")
async def login(body: LoginBody, response: Response):
    """Password sign-in. Membership is checked before a session is handed out."""
    email = clean_email(body.email)
    auth = get_auth_client()
    try:
        result = auth.auth.sign_in_with_password({"email": email, "password": body.password})
    except Exception:
        # Never reveal whether the address exists.
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=GENERIC_LOGIN_ERROR)
    if not result or not result.session or not result.user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=GENERIC_LOGIN_ERROR)

    membership = get_membership((result.user.email or "").lower(), str(result.user.id))
    if not membership or not membership.active:
        _sign_out_quietly(result.session.access_token)
        audit.denied(None, "login", "/api/auth/login", "no active membership")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=NOT_A_MEMBER)

    set_session(response, result.session.access_token, result.session.refresh_token)
    return {
        "ok": True,
        "user": {"id": str(result.user.id), "email": result.user.email},
        "member": membership.as_public(),
        "role": membership.role,
    }


@router.post("/refresh")
async def refresh(request: Request, response: Response):
    """Exchange the refresh cookie for a new session. Revoked tokens fail here."""
    refresh_token = request.cookies.get(config.REFRESH_COOKIE)
    if not refresh_token:
        return _ended(status.HTTP_401_UNAUTHORIZED, "No session.")
    try:
        result = get_auth_client().auth.refresh_session(refresh_token)
    except Exception:
        return _ended(status.HTTP_401_UNAUTHORIZED, "Your session has expired. Sign in again.")
    if not result or not result.session or not result.user:
        return _ended(status.HTTP_401_UNAUTHORIZED, "Your session has expired. Sign in again.")

    membership = get_membership((result.user.email or "").lower(), str(result.user.id))
    if not membership or not membership.active:
        _sign_out_quietly(result.session.access_token)
        return _ended(status.HTTP_403_FORBIDDEN, NOT_A_MEMBER)

    set_session(response, result.session.access_token, result.session.refresh_token)
    return {
        "ok": True,
        "user": {"id": str(result.user.id), "email": result.user.email},
        "member": membership.as_public(),
        "role": membership.role,
    }


@router.post("/logout")
async def logout(request: Request, response: Response):
    """Always clears the cookies, even if the token was already invalid."""
    access_token = request.cookies.get(config.ACCESS_COOKIE)
    if not access_token:
        header = request.headers.get("Authorization") or ""
        if header.lower().startswith("bearer "):
            access_token = header[7:].strip()
    _sign_out_quietly(access_token)
    clear_session(response)
    return {"ok": True}


@router.post("/reset")
async def reset(body: ResetBody):
    """Send a recovery e-mail. The answer never says whether the address exists."""
    try:
        get_auth_client().auth.reset_password_email(
            clean_email(body.email),
            options={"redirect_to": config.SITE_URL.rstrip("/") + "/?reset=1"},
        )
    except Exception as exc:
        log.info("recovery mail not sent: %s", type(exc).__name__)
    return {"ok": True}


@router.post("/set-password")
async def set_password(body: SetPasswordBody, response: Response):
    """Finish an invitation or a recovery link.

    The one-time token from the link is verified cryptographically before the
    password is touched, and the person must still be on the team list. On
    success a real session is established, so there is no second sign-in step.
    """
    identity = verify_access_token(body.access_token)
    if not identity:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=LINK_EXPIRED)

    membership = get_membership(identity.email, identity.id)
    if not membership or not membership.active:
        audit.denied(None, "set-password", "/api/auth/set-password", "no active membership")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=NOT_A_MEMBER)

    service = get_service_client()
    try:
        service.auth.admin.update_user_by_id(identity.id, {"password": body.password})
    except Exception as exc:
        log.warning("password update failed: %s", type(exc).__name__)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="That password could not be saved. Try a longer one.")

    # Establish the session with the password just chosen.
    try:
        result = get_auth_client().auth.sign_in_with_password(
            {"email": identity.email, "password": body.password})
        if result and result.session:
            set_session(response, result.session.access_token, result.session.refresh_token)
    except Exception:
        pass  # password is set; the person can sign in normally

    return {"ok": True, "email": identity.email, "member": membership.as_public()}


@router.get("/me")
async def me(principal: Principal = Depends(require_member)):
    """Who is signed in, and what their existing role allows."""
    return {"ok": True, **principal.as_public()}
