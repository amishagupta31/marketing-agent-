from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from services.supabase_service import get_service_client

router = APIRouter(prefix="/api/auth", tags=["auth"])
bearer = HTTPBearer(auto_error=False)


class LoginBody(BaseModel):
    email: str
    password: str


class ResetBody(BaseModel):
    email: str


def _sb():
    return get_service_client()


async def get_current_user(creds: HTTPAuthorizationCredentials = Depends(bearer)):
    if not creds:
        raise HTTPException(status_code=401, detail="Not authenticated")
    sb = _sb()
    res = sb.auth.get_user(creds.credentials)
    if not res or not res.user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return res.user


@router.post("/login")
async def login(body: LoginBody):
    sb = _sb()
    try:
        res = sb.auth.sign_in_with_password({"email": body.email, "password": body.password})
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))
    if not res.session:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Check team membership
    member = sb.table("members").select("role,name").eq("email", body.email.lower()).single().execute()
    if not member.data:
        sb.auth.sign_out()
        raise HTTPException(status_code=403, detail="You're not on the team list. Contact the owner.")

    return {
        "access_token": res.session.access_token,
        "refresh_token": res.session.refresh_token,
        "user": {"email": res.user.email, "id": str(res.user.id)},
        "member": member.data,
    }


@router.post("/logout")
async def logout(user=Depends(get_current_user)):
    _sb().auth.sign_out()
    return {"ok": True}


@router.post("/reset")
async def reset(body: ResetBody):
    import os
    site = os.getenv("SITE_URL", "http://localhost:3000")
    _sb().auth.reset_password_email(body.email, options={"redirect_to": site + "?reset=1"})
    return {"ok": True}


@router.get("/me")
async def me(user=Depends(get_current_user)):
    sb = _sb()
    member = sb.table("members").select("role,name").eq("email", user.email.lower()).single().execute()
    return {
        "email": user.email,
        "id": str(user.id),
        "member": member.data,
    }
