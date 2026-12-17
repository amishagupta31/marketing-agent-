# Admin Feature Permission Matrix

**Date:** 2026-12-17  
**Status:** Design — not implemented

---

## Role Hierarchy

```
platform_owner
    └── platform_admin
            └── workspace_owner
                    └── workspace_admin
                            └── team_member
                                    └── client
```

**Key rules:**
1. Platform roles (`platform_owner`, `platform_admin`) are not workspace roles. They do not inherit workspace permissions automatically.
2. A platform admin who accesses a workspace dashboard does so with a separate workspace membership (or read-only observer path), not via role inheritance.
3. No user can assign a role equal to or higher than their own.
4. No user can change their own role.
5. Suspension blocks all access regardless of role.

---

## Role Definitions

| Role | Scope | Description |
|---|---|---|
| `platform_owner` | Platform | Full control. Only role that can change platform settings, create platform admins, or deactivate workspaces. One person (Sharad / Sanidhi). |
| `platform_admin` | Platform | Manage businesses, users, invitations, subscriptions, monitoring. Cannot change platform settings or promote to platform_owner. |
| `workspace_owner` | One workspace | Full control within their workspace. Created by platform admin when business is registered. Cannot invite platform-level roles. |
| `workspace_admin` | One workspace | Manage team, approve content, manage integrations. Cannot change subscription plan or deactivate workspace. |
| `team_member` | One workspace | Create and edit content, run agents, upload media. Cannot approve content or manage team. |
| `client` | One workspace | Read-only access to their workspace's content. Can leave comments. Cannot create, edit, or approve. |

---

## Platform Admin Permissions

| Feature | platform_owner | platform_admin |
|---|---|---|
| View platform overview | ✓ | ✓ |
| **Business Management** | | |
| View all businesses | ✓ | ✓ |
| Create business | ✓ | ✓ |
| View business details | ✓ | ✓ |
| Activate business | ✓ | ✓ |
| Suspend business | ✓ | ✓ |
| Deactivate business | ✓ | ✗ |
| Assign workspace owner | ✓ | ✓ |
| Edit subscription plan | ✓ | ✓ |
| View business usage | ✓ | ✓ |
| View business activity | ✓ | ✓ |
| **User Management** | | |
| Invite user to workspace | ✓ | ✓ |
| Assign workspace role | ✓ | ✓ |
| Resend invitation | ✓ | ✓ |
| Revoke invitation | ✓ | ✓ |
| Suspend user (all workspaces) | ✓ | ✓ |
| Reinstate user | ✓ | ✓ |
| Remove workspace membership | ✓ | ✓ |
| Promote user to platform_admin | ✓ | ✗ |
| Promote user to platform_owner | ✓ | ✗ |
| Force logout user | ✓ | ✓ |
| **Monitoring** | | |
| View system monitoring | ✓ | ✓ |
| Retry failed jobs | ✓ | ✓ |
| View all audit logs | ✓ | ✓ |
| Export audit logs | ✓ | ✓ |
| **Subscriptions** | | |
| View all subscription plans | ✓ | ✓ |
| Create / edit plans | ✓ | ✓ |
| View workspace usage | ✓ | ✓ |
| **Platform Settings** | | |
| View platform settings | ✓ | read-only |
| Edit provider configuration | ✓ | ✗ |
| Toggle feature flags | ✓ | ✗ |
| Edit security settings | ✓ | ✗ |
| Enable maintenance mode | ✓ | ✗ |
| **Integrations** | | |
| View integration status | ✓ | ✓ |
| Revoke workspace IG token | ✓ | ✓ |

---

## Workspace Permissions

| Feature | workspace_owner | workspace_admin | team_member | client |
|---|---|---|---|---|
| **Overview** | | | | |
| View overview | ✓ | ✓ | ✓ | ✓ |
| **AI Agent** | | | | |
| View inbox / threads | ✓ | ✓ | ✓ | read-only |
| Reply in thread | ✓ | ✓ | ✓ | ✗ |
| Trigger agent (nudge) | ✓ | ✓ | ✓ | ✗ |
| View agent jobs | ✓ | ✓ | ✓ | ✗ |
| Re-run agent job | ✓ | ✓ | ✗ | ✗ |
| View ideas | ✓ | ✓ | ✓ | ✗ |
| Approve / dismiss idea | ✓ | ✓ | ✗ | ✗ |
| **Content Studio** | | | | |
| View all posts | ✓ | ✓ | ✓ | ✓ |
| Create post (manual) | ✓ | ✓ | ✓ | ✗ |
| Edit post | ✓ | ✓ | ✓ | ✗ |
| Delete post | ✓ | ✓ | ✗ | ✗ |
| View post history | ✓ | ✓ | ✓ | ✓ |
| Add comment to post | ✓ | ✓ | ✓ | ✓ |
| **Approvals** | | | | |
| View approvals queue | ✓ | ✓ | ✗ | ✗ |
| Approve post | ✓ | ✓ | ✗ | ✗ |
| Request changes | ✓ | ✓ | ✗ | ✗ |
| **Media Library** | | | | |
| View assets | ✓ | ✓ | ✓ | read-only |
| Upload asset | ✓ | ✓ | ✓ | ✗ |
| Delete asset | ✓ | ✓ | ✗ | ✗ |
| Trigger media render | ✓ | ✓ | ✓ | ✗ |
| View render jobs | ✓ | ✓ | ✓ | ✗ |
| **Content Calendar** | | | | |
| View calendar | ✓ | ✓ | ✓ | ✓ |
| Reschedule post (drag) | ✓ | ✓ | ✗ | ✗ |
| Skip scheduled post | ✓ | ✓ | ✗ | ✗ |
| **Social Accounts** | | | | |
| View connected accounts | ✓ | ✓ | read-only | ✗ |
| Connect Instagram | ✓ | ✓ | ✗ | ✗ |
| Disconnect Instagram | ✓ | ✗ | ✗ | ✗ |
| View publish schedule | ✓ | ✓ | read-only | ✗ |
| **Team Management** | | | | |
| View team members | ✓ | ✓ | ✗ | ✗ |
| Invite team member | ✓ | ✓ | ✗ | ✗ |
| Change member role (below own) | ✓ | ✓ (≤ workspace_admin) | ✗ | ✗ |
| Suspend member (below own) | ✓ | ✓ (≤ team_member) | ✗ | ✗ |
| Reinstate member | ✓ | ✓ | ✗ | ✗ |
| Remove member | ✓ | ✓ | ✗ | ✗ |
| View invitations | ✓ | ✓ | ✗ | ✗ |
| Resend invitation | ✓ | ✓ | ✗ | ✗ |
| Revoke invitation | ✓ | ✓ | ✗ | ✗ |
| **Brand Settings** | | | | |
| View brand settings | ✓ | ✓ | ✗ | ✗ |
| Edit brand settings | ✓ | ✓ | ✗ | ✗ |
| **Usage** | | | | |
| View own workspace usage | ✓ | ✓ | ✗ | ✗ |

---

## Cross-Role Constraints (Enforcement Rules)

These are enforced at the FastAPI layer, not only in the UI.

### Self-promotion prevention
A user cannot assign themselves a role equal to or higher than their current role.

```python
if new_role_rank >= caller_role_rank:
    raise HTTPException(403, "cannot_assign_equal_or_higher_role")
if target_user_id == caller_user_id:
    raise HTTPException(400, "cannot_change_own_role")
```

### Suspension cascade
Suspending a workspace_owner suspends that user's access but does not block the workspace. The workspace continues operating. A new workspace_owner must be assigned by the platform admin.

Suspending a workspace suspends all members implicitly (login blocked) without changing individual `suspended_at` values — so reinstating the workspace restores all members.

### Role-to-role assignment limits

| Caller role | Highest role they can assign |
|---|---|
| `platform_owner` | `platform_admin` |
| `platform_admin` | `workspace_owner` |
| `workspace_owner` | `workspace_admin` |
| `workspace_admin` | `team_member` |
| `team_member` | — (cannot invite) |
| `client` | — (cannot invite) |

### Protected collections
Regardless of workspace role, the following document collections cannot be written via the API by any workspace-level user:

- `approvals`
- `aiApprovals`
- `fixApprovals`
- `meta-goal`

These can only be written by the platform-level service worker or by the workspace_owner via the Approve action (which uses a dedicated endpoint, not the generic PATCH /docs endpoint).

---

## Permission Enforcement Points

| Layer | What it enforces |
|---|---|
| Supabase RLS | Workspace isolation — users can only read/write their own workspace's docs |
| FastAPI auth middleware | Valid JWT, active membership, not suspended |
| FastAPI route decorators | Role checks per endpoint |
| FastAPI service layer | Self-promotion prevention, role-assignment limits, protected collections |
| Database constraints | `workspace_members` unique key prevents duplicate memberships |
| Partial unique index | `invitations_pending_email_ws` prevents duplicate active invitations |

No single layer is the sole guard. Defence in depth.
