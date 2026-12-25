"""The single authorization pipeline every protected route goes through.

    Incoming request
      -> verify Supabase identity (signature checked, never the raw payload)
      -> resolve user id
      -> verify active membership (public.members, server-side)
      -> load the existing role
      -> evaluate the required permission
      -> allow or reject

Machine callers (the scheduler) authenticate separately with CRON_SECRET and
are never mixed with user identities: a machine principal has no role and no
user permissions, only the explicit abilities granted in MACHINE_PERMISSIONS.
"""
from __future__ import annotations

from typing import Any, Callable

from fastapi import Depends, HTTPException, Request, status

from core import audit, config
from core.permissions import (
    KNOWN_ROLES,
    P_IG_PUBLISH,
    has_permission,
    permissions_for,
)
from core.security import VerifiedIdentity, secret_matches, verify_access_token
from services.members_service import Membership, get_membership

# What a correctly authenticated machine may do. Publishing is included
# because the scheduler publishes due posts — through the same approval gate
# as a person (see services/approval_service.py).
MACHINE_PERMISSIONS = frozenset({P_IG_PUBLISH})


class Principal:
    """Whoever is making the request: a verified user, or a machine."""

    __slots__ = ("kind", "identity", "membership", "name")

    def __init__(self, kind: str, identity: VerifiedIdentity | None = None,
                 membership: Membership | None = None, name: str = ""):
        self.kind = kind          # "user" | "machine"
        self.identity = identity
        self.membership = membership
        self.name = name

    # --- identity ---
    @property
    def user_id(self) -> str | None:
        return self.identity.id if self.identity else None

    @property
    def email(self) -> str | None:
        return self.identity.email if self.identity else None

    @property
    def role(self) -> str | None:
        return self.membership.role if self.membership else None

    @property
    def is_owner(self) -> bool:
        return self.role == "owner"

    # --- authorization ---
    def can(self, permission: str) -> bool:
        if self.kind == "machine":
            return permission in MACHINE_PERMISSIONS
        if not self.membership or not self.membership.active:
            return False
        return has_permission(self.membership.role, permission)

    def label(self) -> str:
        """How this actor is recorded in post history."""
        if self.kind == "machine":
            return "Claude (scheduled)"
        if self.membership and self.membership.name:
            return self.membership.name
        return self.email or "Control Room"

    def as_public(self) -> dict[str, Any]:
        return {
            "id": self.user_id,
            "email": self.email,
            "member": self.membership.as_public() if self.membership else None,
            "role": self.role,
            "permissions": sorted(permissions_for(self.role)) if self.membership else [],
        }


# --------------------------------------------------------------------------
# Token extraction
# --------------------------------------------------------------------------
def access_token_from(request: Request) -> str | None:
    """The access token, from the HttpOnly session cookie or a Bearer header.

    The cookie is how the browser authenticates. The header is kept for the
    repo's own tooling (scripts and agents) and for any existing consumer that
    already sends one; both end up in the same verification.
    """
    cookie = request.cookies.get(config.ACCESS_COOKIE)
    if cookie:
        return cookie
    header = request.headers.get("Authorization") or ""
    if header.lower().startswith("bearer "):
        token = header[7:].strip()
        return token or None
    return None


def _unauthenticated(detail: str = "Not authenticated") -> HTTPException:
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail,
                         headers={"WWW-Authenticate": "Bearer"})


# --------------------------------------------------------------------------
# Dependencies
# --------------------------------------------------------------------------
async def get_current_user(request: Request) -> VerifiedIdentity:
    """A cryptographically verified Supabase identity. No membership yet."""
    token = access_token_from(request)
    if not token:
        raise _unauthenticated()
    identity = verify_access_token(token)
    if not identity:
        audit.denied(None, "authenticate", request.url.path, "invalid or expired token")
        raise _unauthenticated("Your session has expired. Sign in again.")
    return identity


async def require_authenticated_user(
    identity: VerifiedIdentity = Depends(get_current_user),
) -> Principal:
    """Verified identity only — for routes that do not need a membership."""
    return Principal("user", identity=identity)


async def require_member(request: Request,
                         identity: VerifiedIdentity = Depends(get_current_user)) -> Principal:
    """Verified identity + an active row in public.members."""
    membership = get_membership(identity.email, identity.id)
    principal = Principal("user", identity=identity, membership=membership)
    if not membership:
        audit.denied(principal, "membership", request.url.path, "not on the team list")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="You're not on the team list. Contact the owner.")
    if not membership.active:
        audit.denied(principal, "membership", request.url.path, "membership inactive")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Your access has been paused. Contact the owner.")
    if membership.role not in KNOWN_ROLES:
        audit.denied(principal, "membership", request.url.path, "unrecognised role")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Your account has no usable role. Contact the owner.")
    return principal


def require_role(*roles: str) -> Callable[..., Any]:
    """Require one of the given EXISTING roles ('owner', 'team')."""
    wanted = set(roles)

    async def dependency(request: Request, principal: Principal = Depends(require_member)) -> Principal:
        if principal.role not in wanted:
            audit.denied(principal, "role:" + "|".join(sorted(wanted)), request.url.path, "wrong role")
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="You don't have permission to do that.")
        return principal

    return dependency


require_owner = require_role("owner")


def require_permission(permission: str) -> Callable[..., Any]:
    """Require a named permission of the caller's existing role."""

    async def dependency(request: Request, principal: Principal = Depends(require_member)) -> Principal:
        if not principal.can(permission):
            audit.denied(principal, permission, request.url.path, "permission denied")
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="You don't have permission to do that.")
        return principal

    return dependency


# --------------------------------------------------------------------------
# Machine-to-machine
# --------------------------------------------------------------------------
def is_cron_request(request: Request) -> bool:
    """True only for a correctly signed scheduler request (constant time)."""
    return secret_matches(request.headers.get("x-cron-secret"), config.CRON_SECRET)


async def require_cron(request: Request) -> Principal:
    if not is_cron_request(request):
        audit.denied(None, "cron", request.url.path, "bad or missing x-cron-secret")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    return Principal("machine", name="scheduler")


async def require_publisher(request: Request) -> Principal:
    """A person with publish permission, or the scheduler.

    Both paths lead to exactly the same approval gate; this only decides who
    is allowed to ask for a publish at all.
    """
    if is_cron_request(request):
        return Principal("machine", name="scheduler")

    token = access_token_from(request)
    if not token:
        raise _unauthenticated()
    identity = verify_access_token(token)
    if not identity:
        audit.denied(None, "authenticate", request.url.path, "invalid or expired token")
        raise _unauthenticated("Your session has expired. Sign in again.")

    membership = get_membership(identity.email, identity.id)
    principal = Principal("user", identity=identity, membership=membership)
    if not membership or not membership.active:
        audit.denied(principal, P_IG_PUBLISH, request.url.path, "no active membership")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="You're not on the team list. Contact the owner.")
    if not principal.can(P_IG_PUBLISH):
        audit.denied(principal, P_IG_PUBLISH, request.url.path, "publishing is owner-only")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Only the owner can publish.")
    return principal
