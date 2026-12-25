"""Owner-only administration: workspaces, members, invitations.

Role names and role values are never changed here except by an explicit
owner action on another person's row, and the owner can never be left
without an owner (see `_guard_role_change`). Nobody can change their own row.
"""
from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from core import audit, config
from core.permissions import KNOWN_ROLES, P_ADMIN_MEMBERS, P_ADMIN_WORKSPACES
from core.validation import clean_email
from dependencies.auth import Principal, require_permission
from models.schemas import AdminCreateWorkspace, AdminInviteUser
from services import members_service
from services.supabase_service import get_service_client

log = logging.getLogger("gomax.admin")
router = APIRouter(prefix="/api/admin", tags=["admin"])

require_members_admin = require_permission(P_ADMIN_MEMBERS)
require_workspaces_admin = require_permission(P_ADMIN_WORKSPACES)


class RoleChange(BaseModel):
    role: str


def _guard_role_change(principal: Principal, email: str, new_role: str | None = None) -> None:
    if email == (principal.email or ""):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="You can't change your own membership.")
    if new_role is not None and new_role not in KNOWN_ROLES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"Unknown role. Existing roles are: {', '.join(KNOWN_ROLES)}.")
    owners = [m for m in members_service.list_members() if m.get("role") == "owner"]
    losing_owner = any((m.get("email") or "").lower() == email for m in owners) and new_role != "owner"
    if losing_owner and len(owners) <= 1:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="That is the only owner. Make someone else an owner first.")


@router.get("/workspaces")
async def list_workspaces(principal: Principal = Depends(require_workspaces_admin)):
    sb = get_service_client()
    res = sb.table("docs").select("id,data").eq("collection", "businesses").execute()
    return {"ok": True, "workspaces": [{"id": r["id"], **(r.get("data") or {})} for r in (res.data or [])]}


@router.post("/workspaces")
async def create_workspace(body: AdminCreateWorkspace,
                           principal: Principal = Depends(require_workspaces_admin)):
    sb = get_service_client()
    existing = sb.table("docs").select("id").eq("collection", "businesses").eq("id", body.id).execute()
    if existing.data:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail=f"Workspace '{body.id}' already exists")
    sb.table("docs").insert({
        "collection": "businesses",
        "id": body.id,
        "data": {"name": body.name, "logo": body.logo},
    }).execute()
    audit.allowed(principal, "workspace:create", body.id)
    return {"ok": True, "id": body.id}


@router.get("/members")
async def list_members(principal: Principal = Depends(require_members_admin)):
    members = [{"email": m.get("email"), "role": m.get("role"), "name": m.get("name")}
               for m in members_service.list_members()]
    return {"ok": True, "members": members}


@router.post("/invite")
async def invite_member(body: AdminInviteUser, principal: Principal = Depends(require_members_admin)):
    """Invite someone by e-mail. No open sign-up exists: an invitation, or the
    owner adding the address, is the only way onto the team list."""
    email = clean_email(body.email)
    role = (body.role or "team").strip()
    if role not in KNOWN_ROLES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"Unknown role. Existing roles are: {', '.join(KNOWN_ROLES)}.")

    already = members_service.get_membership(email)
    if already:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="That person is already a member.")

    # The team list first: the signup guard trigger requires the row to exist
    # before Supabase will create the auth user.
    members_service.add_member(email, role, email.split("@")[0])

    sb = get_service_client()
    invited = True
    try:
        sb.auth.admin.invite_user_by_email(
            email, options={"redirect_to": config.SITE_URL.rstrip("/") + "/?invite=1"})
    except Exception as exc:
        # Already has a login: the invitation is not needed, they can sign in
        # or use "Forgot password". The membership row above still stands.
        invited = False
        log.info("invite not sent for an existing login: %s", type(exc).__name__)

    audit.allowed(principal, "member:invite", email)
    return {"ok": True, "email": email, "role": role, "invited": invited}


@router.post("/members/{email}/role")
async def change_role(email: str, body: RoleChange,
                      principal: Principal = Depends(require_members_admin)):
    """Change another member's role between the roles that already exist."""
    target = clean_email(email)
    new_role = (body.role or "").strip()
    _guard_role_change(principal, target, new_role)
    membership = members_service.get_membership(target)
    if not membership:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No such member.")
    get_service_client().table("members").update({"role": new_role}).eq("email", target).execute()
    audit.allowed(principal, "member:role", f"{target}->{new_role}")
    return {"ok": True, "email": target, "role": new_role}


@router.delete("/members/{email}")
async def remove_member(email: str, principal: Principal = Depends(require_members_admin)):
    target = clean_email(email)
    _guard_role_change(principal, target)
    members_service.remove_member(target)
    audit.allowed(principal, "member:remove", target)
    return {"ok": True}
