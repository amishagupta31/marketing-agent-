# Role Permission Matrix

**Date:** 2026-12-17  
**Status:** Design — not implemented

---

## 1. Role Hierarchy

```
Platform Owner          (1 person: Sharad / gomaxindustries2272@gmail.com)
  └── Platform Admin    (future: trusted ops staff)
        └── Workspace Owner   (per-workspace — maps to current "owner")
              └── Workspace Admin
                    └── Team Member   (current "team")
                          └── Client / Viewer
```

Roles are stored in `workspace_members.role` (proposed). A user may have different roles in different workspaces.

---

## 2. Current Mapping

| Current role | Maps to |
|---|---|
| `owner` in `members` | Workspace Owner (and implicitly Platform Owner for the single workspace) |
| `team` in `members` | Team Member |
| (none) | — |

---

## 3. Permission Matrix

`✓` = allowed · `✗` = blocked · `—` = not applicable

| Action | Platform Owner | Platform Admin | Workspace Owner | Workspace Admin | Team Member | Client/Viewer |
|---|---|---|---|---|---|---|
| **Platform** | | | | | | |
| Create workspace | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ |
| Invite user (any workspace) | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ |
| Suspend / reactivate user | ✓ | ✓ | own WS only | ✗ | ✗ | ✗ |
| View all workspaces | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ |
| **Workspace membership** | | | | | | |
| Invite user to workspace | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ |
| Assign / change role | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ |
| Remove member from workspace | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ |
| View members list | ✓ | ✓ | ✓ | ✓ | own row only | ✗ |
| **Content** | | | | | | |
| Read posts / ideas / tasks | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ (read-only) |
| Create / edit posts | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ |
| Approve post | ✓ | ✗ | ✓ | ✗ | ✗ | ✗ |
| Write approvals collection | ✓ | ✗ | ✓ | ✗ | ✗ | ✗ |
| Update meta/goal | ✓ | ✗ | ✓ | ✗ | ✗ | ✗ |
| Delete post | ✓ | ✗ | ✓ | ✗ | ✗ | ✗ |
| **Instagram** | | | | | | |
| Connect Instagram account | ✓ | ✗ | ✓ | ✗ | ✗ | ✗ |
| Read ig_connections tokens | server only | server only | server only | server only | ✗ | ✗ |
| Publish to Instagram | ✓ | ✗ | ✓ | ✗ | ✗ | ✗ |
| **Settings** | | | | | | |
| Update business profile | ✓ | ✗ | ✓ | ✗ | ✗ | ✗ |
| View audit log | ✓ | ✓ | own WS | ✗ | ✗ | ✗ |

---

## 4. Self-Promotion Prevention

Enforced at two layers:
1. **API layer:** Every role-change endpoint checks that `caller.role >= target_new_role`. A Team Member cannot call the role-change endpoint at all. A Workspace Owner cannot assign Platform Admin.
2. **Database:** RLS policy on `workspace_members` allows UPDATE only where the caller's own role in the platform is `platform_admin` or `platform_owner`, checked via a security-definer function. Never evaluated from the JWT alone.

A user's own JWT claim cannot be used to elevate themselves because `is_owner()` and future equivalents read from the database table, not from the JWT `role` claim.

---

## 5. Suspension Enforcement

When `workspace_members.suspended_at IS NOT NULL`:
- `is_member()` returns false → all RLS policies deny access.
- Existing sessions remain valid until their natural expiry (Supabase default: 1 hour access token, 7-day refresh).
- **To revoke immediately:** call Supabase Admin API `DELETE /auth/v1/admin/users/{uid}` or `POST /auth/v1/admin/users/{uid}/logout` (server-side only, via service-role key).

---

## 6. Role Storage

**Proposed column:** `workspace_members.role text CHECK (role IN ('platform_owner','platform_admin','workspace_owner','workspace_admin','team_member','client'))`

**Backward-compatible mapping during migration:**
- Existing `members.role = 'owner'` → `workspace_members.role = 'workspace_owner'`
- Existing `members.role = 'team'` → `workspace_members.role = 'team_member'`

The existing `is_owner()` function is updated to query `workspace_members` and check `role IN ('workspace_owner','platform_owner','platform_admin')`. Existing RLS policies continue to work without change.
