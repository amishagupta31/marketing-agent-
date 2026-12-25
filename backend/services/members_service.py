"""The trusted server-side source of membership and role.

Role is NEVER taken from the request, from a JWT claim the client can set, or
from the frontend. It is read here from `public.members`, the same table the
database's own `is_member()` / `is_owner()` functions read.
"""
from __future__ import annotations

import logging
from typing import Any

from core.permissions import KNOWN_ROLES
from services.supabase_service import get_service_client

log = logging.getLogger("gomax.members")


class Membership:
    """A row of public.members, resolved for a verified identity."""

    __slots__ = ("email", "role", "name", "active", "raw")

    def __init__(self, email: str, role: str, name: str | None, active: bool, raw: dict[str, Any]):
        self.email = email
        self.role = role
        self.name = name
        self.active = active
        self.raw = raw

    def as_public(self) -> dict[str, Any]:
        """What may be returned to the browser: role and name only."""
        return {"role": self.role, "name": self.name}


def _is_active(row: dict[str, Any]) -> bool:
    """Tolerant of schemas with and without a suspension column.

    `public.members` today has (email, role, name). If a deployment later adds
    `active` or `suspended_at`, membership is honoured accordingly without a
    code change; where the columns do not exist, every row is active, which is
    exactly today's behaviour.
    """
    if row.get("suspended_at"):
        return False
    if "active" in row and row.get("active") is False:
        return False
    if "status" in row and str(row.get("status") or "").lower() in ("suspended", "removed", "disabled"):
        return False
    return True


def get_membership(email: str, user_id: str | None = None) -> Membership | None:
    """Look up a member. `email` must come from a verified token, never a body.

    If the deployment has added a `user_id` column (recommended in
    docs/architecture/ROLE_PERMISSION_MATRIX.md), it is preferred; otherwise the
    verified e-mail is the key, which is what the live RLS functions use.
    """
    sb = get_service_client()
    row: dict[str, Any] | None = None

    if user_id:
        try:
            res = sb.table("members").select("*").eq("user_id", user_id).limit(1).execute()
            rows = res.data or []
            row = rows[0] if rows else None
        except Exception:
            row = None  # column not present in this deployment

    if row is None:
        if not email:
            return None
        res = sb.table("members").select("*").eq("email", email.lower()).limit(1).execute()
        rows = res.data or []
        row = rows[0] if rows else None

    if not row:
        return None

    role = str(row.get("role") or "").strip()
    if role not in KNOWN_ROLES:
        # Never guess. An unrecognised role gets no permissions (see
        # core.permissions.permissions_for) but the row is still returned so
        # the caller can log it.
        log.warning("members row has an unrecognised role: %r", role)

    return Membership(
        email=str(row.get("email") or email).lower(),
        role=role,
        name=row.get("name"),
        active=_is_active(row),
        raw=row,
    )


def list_members() -> list[dict[str, Any]]:
    sb = get_service_client()
    res = sb.table("members").select("*").execute()
    return res.data or []


def add_member(email: str, role: str, name: str) -> None:
    sb = get_service_client()
    sb.table("members").insert({"email": email.lower(), "role": role, "name": name}).execute()


def remove_member(email: str) -> None:
    sb = get_service_client()
    sb.table("members").delete().eq("email", email.lower()).execute()
