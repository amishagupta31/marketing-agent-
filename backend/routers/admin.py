from fastapi import APIRouter, Request, HTTPException
from services.supabase_service import verify_token, get_service_client, get_members, add_member
from models.schemas import AdminCreateWorkspace, AdminInviteUser
import uuid

router = APIRouter()


async def _require_owner(req: Request) -> dict:
    token = req.headers.get("Authorization", "").replace("Bearer ", "")
    if not token:
        raise HTTPException(status_code=401, detail="No token")
    user = await verify_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    # Check owner role
    sb = get_service_client()
    res = sb.from_("members").select("role").eq("email", user["email"].lower()).single().execute()
    if not res.data or res.data.get("role") != "owner":
        raise HTTPException(status_code=403, detail="Owner access required")
    return user


@router.get("/api/admin/workspaces")
async def list_workspaces(req: Request):
    await _require_owner(req)
    sb = get_service_client()
    res = sb.from_("docs").select("id,data").eq("collection", "businesses").execute()
    workspaces = [{"id": r["id"], **r["data"]} for r in (res.data or [])]
    return {"ok": True, "workspaces": workspaces}


@router.post("/api/admin/workspaces")
async def create_workspace(req: Request, body: AdminCreateWorkspace):
    await _require_owner(req)
    sb = get_service_client()
    # Check not already exists
    existing = sb.from_("docs").select("id").eq("collection", "businesses").eq("id", body.id).execute()
    if existing.data:
        raise HTTPException(status_code=409, detail=f"Workspace '{body.id}' already exists")
    sb.from_("docs").insert({
        "collection": "businesses",
        "id": body.id,
        "data": {"name": body.name, "logo": body.logo},
    }).execute()
    return {"ok": True, "id": body.id}


@router.get("/api/admin/members")
async def list_members(req: Request):
    await _require_owner(req)
    members = await get_members()
    return {"ok": True, "members": members}


@router.post("/api/admin/invite")
async def invite_member(req: Request, body: AdminInviteUser):
    await _require_owner(req)
    sb = get_service_client()
    # Check not already a member
    existing = sb.from_("members").select("email").eq("email", body.email.lower()).execute()
    if existing.data:
        raise HTTPException(status_code=409, detail="User is already a member")
    # Create Supabase auth invitation
    try:
        sb.auth.admin.invite_user_by_email(body.email)
    except Exception:
        pass  # Invitation sent even if user already exists in auth
    # Add to members table
    await add_member(body.email, body.role, body.email.split("@")[0])
    return {"ok": True, "email": body.email, "role": body.role}


@router.delete("/api/admin/members/{email}")
async def remove_member(req: Request, email: str):
    await _require_owner(req)
    sb = get_service_client()
    sb.from_("members").delete().eq("email", email.lower()).execute()
    return {"ok": True}
