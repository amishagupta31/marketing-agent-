"""The one authorization model for the Control Room.

EXISTING ROLES ARE PRESERVED EXACTLY. `public.members.role` has a CHECK
constraint of ('owner','team') (supabase/schema.sql) and both values keep
their current meaning and their current abilities:

    owner  — everything a team member can do, plus the decisions that are the
             client's alone: approvals, AI approvals, fix approvals, the
             follower goal, connecting Instagram, publishing, and admin.
    team   — read everything; create and edit posts, ideas, tasks, reports,
             AI reels, growth and the remaining meta documents.

No role is added, renamed, removed or re-mapped here. The permission names
below are a vocabulary over the behaviour that already exists in
`public.can_write()` and in the production handlers (`control-room/api/ig.js`
`ownerFrom`, `index.html` `state.isOwner`). Database RLS stays in place as a
second layer; this module is the application layer that service-role calls
must pass through.
"""
from __future__ import annotations

# --- Roles ---------------------------------------------------------------
ROLE_OWNER = "owner"
ROLE_TEAM = "team"
KNOWN_ROLES = (ROLE_OWNER, ROLE_TEAM)

# --- Permissions ---------------------------------------------------------
P_DATA_READ = "data:read"
P_DATA_WRITE = "data:write"
P_DECISION_WRITE = "decision:write"      # approvals, aiApprovals, fixApprovals
P_GOAL_WRITE = "goal:write"              # meta/goal
P_IG_CONNECT = "ig:connect"
P_IG_PUBLISH = "ig:publish"
P_ADMIN_MEMBERS = "admin:members"
P_ADMIN_WORKSPACES = "admin:workspaces"
P_AGENT_NUDGE = "agent:nudge"
P_AGENT_REPLY = "agent:reply"

ROLE_PERMISSIONS: dict[str, frozenset[str]] = {
    ROLE_TEAM: frozenset({P_DATA_READ, P_DATA_WRITE, P_AGENT_NUDGE, P_AGENT_REPLY}),
    ROLE_OWNER: frozenset({
        P_DATA_READ, P_DATA_WRITE, P_AGENT_NUDGE, P_AGENT_REPLY,
        P_DECISION_WRITE, P_GOAL_WRITE,
        P_IG_CONNECT, P_IG_PUBLISH,
        P_ADMIN_MEMBERS, P_ADMIN_WORKSPACES,
    }),
}

# --- Collection rules (mirror of public.can_write) -----------------------
# Writing any of these collections is the client's decision: owner only.
DECISION_COLLECTIONS = frozenset({"approvals", "aiApprovals", "fixApprovals"})
# meta/<id> documents that are owner-only.
OWNER_ONLY_META_IDS = frozenset({"goal"})
# Never reachable through the data API at all: credential material and the
# membership list, which have their own endpoints and their own checks.
FORBIDDEN_COLLECTIONS = frozenset({"ig_connections", "members", "auth", "secrets"})


def permissions_for(role: str | None) -> frozenset[str]:
    """Permissions of an existing role. An unknown role gets nothing."""
    return ROLE_PERMISSIONS.get((role or "").strip(), frozenset())


def has_permission(role: str | None, permission: str) -> bool:
    return permission in permissions_for(role)


def required_permission_for_write(collection: str, doc_id: str | None) -> str:
    """Which permission a write to <collection>/<id> needs.

    Exactly the rule `public.can_write(c, i)` already enforces in RLS.
    """
    if collection in DECISION_COLLECTIONS:
        return P_DECISION_WRITE
    if collection == "meta" and (doc_id or "") in OWNER_ONLY_META_IDS:
        return P_GOAL_WRITE
    return P_DATA_WRITE


def is_forbidden_collection(collection: str) -> bool:
    return collection in FORBIDDEN_COLLECTIONS
