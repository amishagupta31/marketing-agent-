# Roles and permissions (as implemented)

## 1. The roles have not changed

`public.members.role check (role in ('owner','team'))` — unchanged.
No role was added, renamed, removed, merged or re-mapped. No user's role was
changed. No migration touches the `members` table.

Proof, held by tests that fail if anyone changes it:

* `backend/tests/test_security_core.py::test_the_existing_roles_are_the_only_roles`
* `backend/tests/test_security_core.py::test_a_team_member_keeps_exactly_its_current_abilities`
* `backend/tests/test_security_core.py::test_the_owner_keeps_every_team_ability_and_more`
* `tests/static/check_static.py` → "existing roles are preserved",
  "owner-only collections match schema.sql"

## 2. Permissions

A vocabulary over behaviour that already existed; it does not grant anything
new. `backend/core/permissions.py`:

| Permission | owner | team | Where it was before |
|---|---|---|---|
| `data:read` | ✓ | ✓ | `public.is_member()` |
| `data:write` | ✓ | ✓ | `public.can_write()`, non-decision collections |
| `decision:write` | ✓ | ✗ | `public.can_write()`: approvals, aiApprovals, fixApprovals |
| `goal:write` | ✓ | ✗ | `public.can_write()`: `meta/goal` |
| `ig:connect` | ✓ | ✗ | `ownerFrom()` in `control-room/api/ig.js` |
| `ig:publish` | ✓ | ✗ | `ownerFrom()` in `control-room/api/ig.js` |
| `admin:members` | ✓ | ✗ | `_require_owner` in the old `routers/admin.py` |
| `admin:workspaces` | ✓ | ✗ | same |
| `agent:nudge` | ✓ | ✓ | signed-in user in `control-room/api/nudge.js` |
| `agent:reply` | ✓ | ✓ | signed-in user in `control-room/api/reply.js` |

A machine principal (the scheduler) holds exactly one: `ig:publish`. It has no
role and cannot read or write anything else.

## 3. The pipeline

```
request
  → core/security.verify_access_token        signature checked; an unverified payload is never read
  → identity (Supabase user id + e-mail from the verified claims)
  → services/members_service.get_membership  public.members, server-side, never from the request
  → role                                      'owner' | 'team'
  → core/permissions.has_permission           the required permission for this route and document
  → allow, or 401 / 403 with a logged reason
```

`backend/dependencies/auth.py` is the only place this is written:

| Dependency | Use |
|---|---|
| `get_current_user()` | a verified identity, no membership yet |
| `require_authenticated_user()` | verified identity only |
| `require_member()` | verified identity + an active `members` row |
| `require_role("owner")` / `require_owner` | one of the existing roles |
| `require_permission(p)` | a named permission of that role |
| `require_cron()` | the scheduler, by `x-cron-secret`, compared in constant time |
| `require_publisher()` | an owner **or** the scheduler — both then face the same approval gate |

## 4. Rules the implementation keeps

* The role is read from the database for every request. It is never taken from
  the body, a query string, a header or a JWT claim.
  (`test_rbac.py::test_a_claimed_role_in_the_body_is_ignored`)
* Nobody can change their own membership row.
  (`test_rbac.py::test_nobody_can_escalate_their_own_role`)
* A role outside `('owner','team')` cannot be invented through the API.
  (`test_rbac.py::test_an_unknown_role_cannot_be_invented`)
* A member whose row is removed loses access on the next request, and cannot
  refresh a session. (`test_rbac.py::test_a_removed_member_loses_access_at_once`,
  `test_auth.py::test_refresh_is_refused_once_membership_is_removed`)
* A row marked `suspended_at` / `active=false` / `status='suspended'` is
  rejected. Those columns do not exist today; the code is tolerant of a
  deployment that adds one, and behaves exactly as now when it has not.
* The frontend hides what a role cannot do. It is never the boundary: every
  test above calls the API directly.

## 5. Not done, on purpose

The six-level hierarchy in `docs/architecture/ROLE_PERMISSION_MATRIX.md`
(platform owner, platform admin, workspace owner, workspace admin, team
member, client) is a **design for Phase 3**, and creating those roles now
would change the live role model. `backend/core/permissions.py` is the one
file that would change when that decision is taken.
