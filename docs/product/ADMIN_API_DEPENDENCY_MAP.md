# Admin API Dependency Map

**Date:** 2026-12-17  
**Status:** Design — not implemented  
**References:** [API_CONTRACTS.md](../architecture/API_CONTRACTS.md), [TARGET_BACKEND_ARCHITECTURE.md](../architecture/TARGET_BACKEND_ARCHITECTURE.md), [MULTI_TENANT_ACCESS_MODEL.md](../architecture/MULTI_TENANT_ACCESS_MODEL.md)

---

## Conventions

- **New endpoint** = does not exist yet; must be built in FastAPI  
- **Existing endpoint** = exists in current Vercel JS functions or via Supabase REST  
- **Extended** = existing endpoint, needs new fields or checks  
- DB entities marked with `*` are new (defined in Phase 2 migration SQL)

---

## 1. Platform Admin Dashboard

### Overview screen

| Feature | Endpoint | Method | DB entities | Permission | Error handling |
|---|---|---|---|---|---|
| Active business count | `GET /platform/stats` | New | `workspaces*` | platform_owner, platform_admin | 503 if DB unreachable → show stale data with timestamp |
| Active user count | `GET /platform/stats` | New | `workspace_members*` | platform_owner, platform_admin | Same |
| Today's job summary | `GET /platform/stats` | New | `worker_jobs*` | platform_owner, platform_admin | Show "unavailable" tile |
| Provider health | `GET /platform/health/providers` | New | None — calls providers | platform_owner, platform_admin | Show degraded pill per provider |
| Recent alerts | `GET /platform/jobs?status=failed&limit=5` | New | `worker_jobs*` | platform_owner, platform_admin | Empty state if no failures |

---

### Business Management

| Feature | Endpoint | Method | DB entities | Permission | Workspace check | Error handling |
|---|---|---|---|---|---|---|
| List businesses | `GET /platform/businesses` | New | `workspaces*` | platform_owner, platform_admin | n/a | 500 → generic error |
| Create business | `POST /platform/workspaces` | New (exists in API_CONTRACTS) | `workspaces*`, `invitations*` | platform_owner, platform_admin | Workspace ID uniqueness enforced by DB unique constraint | 409 on duplicate ID |
| View business detail | `GET /platform/businesses/:workspace_id` | New | `workspaces*`, `workspace_members*`, `worker_jobs*`, `audit_log*`, `ig_connections` | platform_owner, platform_admin | n/a | 404 if not found |
| Suspend business | `POST /platform/businesses/:workspace_id/suspend` | New | `workspaces*` | platform_owner, platform_admin | n/a | 404 if not found; 400 if already suspended |
| Activate business | `POST /platform/businesses/:workspace_id/activate` | New | `workspaces*` | platform_owner, platform_admin | n/a | 400 if not suspended |
| Deactivate business | `POST /platform/businesses/:workspace_id/deactivate` | New | `workspaces*` | platform_owner only | n/a | 403 for platform_admin |
| Assign owner | `PATCH /platform/businesses/:workspace_id/owner` | New | `workspace_members*` | platform_owner, platform_admin | Checks target user exists and is a member | 404 user not found; 400 if user not a member |
| View business usage | `GET /platform/businesses/:workspace_id/usage` | New | `usage_snapshots*` (new) | platform_owner, platform_admin | n/a | 404 |

**New DB entity needed: `workspaces`** (in Phase 2 migration SQL — verify exists before building endpoint)

```sql
-- Verify before building:
select * from public.workspaces limit 1;
```

---

### User Management

| Feature | Endpoint | Method | DB entities | Permission | Workspace check | Error handling |
|---|---|---|---|---|---|---|
| List users (all workspaces) | `GET /platform/users` | New | `workspace_members*`, `auth.users` | platform_owner, platform_admin | n/a | 500 → generic |
| User detail | `GET /platform/users/:user_id` | New | `workspace_members*`, `invitations*`, `audit_log*` | platform_owner, platform_admin | n/a | 404 |
| Invite user | `POST /admin/invite` | New (in API_CONTRACTS) | `invitations*` | platform_owner, platform_admin | workspace_id required | 409 pending invite exists; 409 already member |
| Resend invitation | `POST /platform/invitations/:id/resend` | New | `invitations*` | platform_owner, platform_admin | Invitation must belong to an active workspace | 404; 400 if already accepted |
| Revoke invitation | `DELETE /platform/invitations/:id` | New | `invitations*` | platform_owner, platform_admin | n/a | 404 |
| Suspend user | `POST /platform/users/:user_id/suspend` | New | `workspace_members*` | platform_owner, platform_admin | Suspends all memberships | 404; 400 if already suspended |
| Reinstate user | `POST /platform/users/:user_id/reinstate` | New | `workspace_members*` | platform_owner, platform_admin | n/a | 404 |
| Remove from workspace | `DELETE /platform/businesses/:workspace_id/members/:user_id` | New | `workspace_members*` | platform_owner, platform_admin | Checks membership exists | 404 |
| Force logout | `POST /platform/users/:user_id/sessions/revoke` | New | Supabase Auth admin API | platform_owner, platform_admin | n/a | 502 if Supabase admin API fails |
| Promote to platform role | `PATCH /platform/users/:user_id/platform-role` | New | `platform_roles*` (new table) | platform_owner only | n/a | 403 for platform_admin |

---

### Monitoring

| Feature | Endpoint | Method | DB entities | Permission | Error handling |
|---|---|---|---|---|---|
| Job list | `GET /platform/jobs` | New | `worker_jobs*` | platform_owner, platform_admin | 500 → show last-known |
| Retry failed job | `POST /platform/jobs/:id/retry` | New | `worker_jobs*` | platform_owner, platform_admin | 404; 400 if job not in failed state |
| Publishing failures | `GET /platform/jobs?job_type=ig_publish&status=failed` | Filtered from above | `worker_jobs*` | platform_owner, platform_admin | Same |
| Worker health | `GET /platform/health/workers` | New | `worker_heartbeats*` (new) | platform_owner, platform_admin | Show stale badge if heartbeat > 2 min |
| Provider status | `GET /platform/health/providers` | New | None — live probe | platform_owner, platform_admin | Each probe runs independently; 1 failure ≠ whole endpoint failure |
| Audit logs | `GET /platform/audit` | New | `audit_log*` | platform_owner, platform_admin | Paginated; max 1000 per request |
| Export audit logs | `GET /platform/audit/export` | New | `audit_log*` | platform_owner, platform_admin | Streamed CSV; max 10,000 rows |

---

### Subscriptions

| Feature | Endpoint | Method | DB entities | Permission | Error handling |
|---|---|---|---|---|---|
| List plans | `GET /platform/subscription-plans` | New | `subscription_plans*` | platform_owner, platform_admin | 500 → generic |
| Create plan | `POST /platform/subscription-plans` | New | `subscription_plans*` | platform_owner, platform_admin | 409 on duplicate name |
| Update plan | `PATCH /platform/subscription-plans/:id` | New | `subscription_plans*` | platform_owner, platform_admin | 404 |
| Assign plan to workspace | `PATCH /platform/businesses/:workspace_id/plan` | New | `workspaces*` | platform_owner, platform_admin | 404 workspace; 404 plan |
| Workspace usage summary | `GET /platform/businesses/:workspace_id/usage` | Shared with business mgmt above | `usage_snapshots*` | platform_owner, platform_admin | 404 |

---

### Platform Settings

| Feature | Endpoint | Method | DB entities | Permission | Error handling |
|---|---|---|---|---|---|
| Read all settings | `GET /platform/settings` | New | `platform_settings*` | platform_owner (write), platform_admin (read) | 500 |
| Update setting | `PATCH /platform/settings/:key` | New | `platform_settings*` | platform_owner only | 403 for platform_admin; 404 if key unknown |
| Toggle feature flag | `PATCH /platform/settings/flags/:flag` | New | `platform_settings*` | platform_owner only | 403 |
| Enable maintenance mode | `POST /platform/maintenance/enable` | New | `platform_settings*` | platform_owner only | 403 |
| Disable maintenance mode | `POST /platform/maintenance/disable` | New | `platform_settings*` | platform_owner only | 403 |

**Security rule:** `GET /platform/settings` never returns secrets. Provider configuration shows only `configured: true/false` and model names, never key values.

---

## 2. Business Admin Dashboard

### Overview

| Feature | Endpoint | Method | DB entities | Permission | Workspace check | Error handling |
|---|---|---|---|---|---|---|
| Pending approvals count | `GET /docs/posts?status=ready&count=true` | Extended (new filter + count param) | `docs` | all members | Required — only own workspace | 500 |
| Scheduled today | `GET /docs/posts?scheduled_today=true` | Extended | `docs` | all members | Required | 500 |
| Agent last run | `GET /agents/jobs?limit=1&sort=finished_at` | Extended | `worker_jobs*` | all members | Required | 500 |
| Team summary | `GET /admin/users` | Existing in API_CONTRACTS | `workspace_members*` | workspace_owner, workspace_admin | Required | 500 |
| Usage this month | `GET /dashboard/usage` | New | `usage_snapshots*` | workspace_owner, workspace_admin | Required | 404 |
| Recent activity | `GET /dashboard/audit?limit=10` | New | `audit_log*` | all members | Required | 500 |

---

### AI Marketing Agent

| Feature | Endpoint | Method | DB entities | Permission | Workspace check | Error handling |
|---|---|---|---|---|---|---|
| List inbox threads | `GET /docs/inbox` | Existing (Supabase REST) → new endpoint | `docs` | all members | Required | 500 |
| View thread | `GET /docs/inbox/:id` | Extended | `docs` | all members | Required | 404 |
| Reply to thread | `PATCH /docs/inbox/:id` (merge op) | Existing (via PATCH /docs) | `docs` | team_member+ | Required | 403 for client; 404 not found |
| Nudge agent | `POST /agents/jobs` | Existing in API_CONTRACTS | `worker_jobs*` | team_member+ | Required | 429 cooldown active |
| List agent jobs | `GET /agents/jobs` | Extended (workspace-scoped) | `worker_jobs*` | all members | Required | 500 |
| Re-run agent job | `POST /agents/jobs/:id/retry` | New | `worker_jobs*` | workspace_owner, workspace_admin | Required | 403 |
| List ideas | `GET /docs/ideas` | Existing → new endpoint | `docs` | all members | Required | 500 |
| Approve idea | `POST /docs/ideas/:id/approve` | New | `docs` | workspace_owner, workspace_admin | Required | 403 |
| Dismiss idea | `POST /docs/ideas/:id/dismiss` | New | `docs` | workspace_owner, workspace_admin | Required | 403 |

---

### Content Studio

| Feature | Endpoint | Method | DB entities | Permission | Workspace check | Error handling |
|---|---|---|---|---|---|---|
| List posts | `GET /docs/posts` | Extended (filters, pagination) | `docs` | all members | Required | 500 |
| View post | `GET /docs/posts/:id` | Existing (GET /docs/:collection/:id) | `docs` | all members | Required | 404 |
| Create post | `POST /docs/posts` | Existing (POST /docs/:collection) | `docs` | team_member+ | Required | 403 for client |
| Edit post | `PATCH /docs/posts/:id` | Existing (PATCH /docs/:collection/:id) | `docs` | team_member+ | Required | 403; 404 |
| Delete post | `DELETE /docs/posts/:id` | New | `docs` | workspace_owner, workspace_admin | Required | 403; 404 |
| Add comment | `POST /docs/posts/:id/comments` | New | `docs` (embedded in data.comments) | all members | Required | 403 if not member |

---

### Approvals

| Feature | Endpoint | Method | DB entities | Permission | Workspace check | Error handling |
|---|---|---|---|---|---|---|
| List pending approvals | `GET /docs/posts?status=ready` | Extended | `docs` | workspace_owner, workspace_admin | Required | 403 for lower roles |
| Approve post | `POST /docs/posts/:id/approve` | Existing in API_CONTRACTS | `docs` | workspace_owner, workspace_admin | Required | 403; 404 |
| Request changes | `POST /docs/posts/:id/request-changes` | New | `docs` | workspace_owner, workspace_admin | Required | 403; 404 |
| Bulk approve | `POST /docs/posts/bulk-approve` | New | `docs` | workspace_owner, workspace_admin | Required | 403; partial success response |

---

### Media Library

| Feature | Endpoint | Method | DB entities | Permission | Workspace check | Error handling |
|---|---|---|---|---|---|---|
| List assets | `GET /media` | New | Supabase Storage bucket | all members | Required | 500 |
| Upload asset | `POST /media/upload` | New | Supabase Storage | team_member+ | Required | 413 file too large; 415 unsupported type |
| Delete asset | `DELETE /media/:path` | New | Supabase Storage | workspace_owner, workspace_admin | Required | 403; 404; 409 if used in active post |
| List render jobs | `GET /agents/jobs?job_type=media_render` | Extended | `worker_jobs*` | all members | Required | 500 |
| Re-run render | `POST /agents/jobs/:id/retry` | Shared with agent retry above | `worker_jobs*` | team_member+ | Required | 403 |

---

### Social Accounts

| Feature | Endpoint | Method | DB entities | Permission | Workspace check | Error handling |
|---|---|---|---|---|---|---|
| Check IG connection | `GET /ig/check` | Existing (ig.js upcheck) | `ig_connections` | all members | Required | 500 |
| Connect Instagram | `POST /ig/connect` | Existing (ig.js upconnect) | `ig_connections` | workspace_owner, workspace_admin | Required | 403 for lower roles |
| Instagram OAuth callback | `GET /ig/callback` | Existing (ig.js callback) | `ig_connections` | None — token validates | n/a | Redirect to error page on failure |
| Disconnect Instagram | `DELETE /ig/connection` | New | `ig_connections` | workspace_owner only | Required | 403; 404 |
| View publish schedule | `GET /docs/posts?status=approved&has_schedule=true` | Extended | `docs` | all members | Required | 500 |
| Skip scheduled post | `POST /docs/posts/:id/skip` | New | `docs` | workspace_owner, workspace_admin | Required | 403; 404 |
| Reschedule post | `PATCH /docs/posts/:id` (update scheduled_for) | Existing PATCH | `docs` | workspace_owner, workspace_admin | Required | 403; 404 |

---

### Team Management

| Feature | Endpoint | Method | DB entities | Permission | Workspace check | Error handling |
|---|---|---|---|---|---|---|
| List members | `GET /admin/users` | Existing in API_CONTRACTS | `workspace_members*` | workspace_owner, workspace_admin | Required | 500 |
| Invite member | `POST /admin/invite` | Existing in API_CONTRACTS | `invitations*` | workspace_owner, workspace_admin | Required | 409 pending; 409 member |
| Change member role | `PATCH /admin/users/:id/role` | Existing in API_CONTRACTS | `workspace_members*` | workspace_owner, workspace_admin | Required | 403 same/higher role; 400 self |
| Suspend member | `POST /admin/users/:id/suspend` | Existing in API_CONTRACTS | `workspace_members*` | workspace_owner, workspace_admin | Required | 403; 400 self |
| Reinstate member | `POST /admin/users/:id/reinstate` | Existing in API_CONTRACTS | `workspace_members*` | workspace_owner, workspace_admin | Required | 403; 404 |
| Remove member | `DELETE /admin/users/:id` | New | `workspace_members*` | workspace_owner, workspace_admin | Required | 403; 404 |
| List invitations | `GET /admin/invitations` | New | `invitations*` | workspace_owner, workspace_admin | Required | 500 |
| Resend invitation | `POST /admin/invitations/:id/resend` | New | `invitations*` | workspace_owner, workspace_admin | Required | 404; 400 if accepted |
| Revoke invitation | `DELETE /admin/invitations/:id` | New | `invitations*` | workspace_owner, workspace_admin | Required | 404 |

---

### Brand Settings

| Feature | Endpoint | Method | DB entities | Permission | Workspace check | Error handling |
|---|---|---|---|---|---|---|
| Read brand settings | `GET /docs/brand/brand-settings` | Existing (GET /docs/:collection/:id) | `docs` | workspace_owner, workspace_admin | Required | 404 on first load → show empty form |
| Save brand settings | `PATCH /docs/brand/brand-settings` | Existing (PATCH /docs) | `docs` | workspace_owner, workspace_admin | Required | 403; 500 |

---

## 3. New Database Entities Required

The following are needed to support the full admin dashboard. Cross-reference with Phase 2 migration SQL to avoid duplicates.

| Entity | Purpose | In Phase 2 SQL? |
|---|---|---|
| `workspaces` | Business registry | ✓ Yes |
| `workspace_members` | Per-workspace user memberships | ✓ Yes |
| `invitations` | Invitation tokens | ✓ Yes |
| `audit_log` | Immutable action log | ✓ Yes |
| `ig_connections` | Instagram OAuth tokens | Exists (pre-Phase 2) |
| `worker_jobs` | Background job queue | Defined in BACKGROUND_WORKER_ARCHITECTURE.md — not yet in migration SQL |
| `subscription_plans` | Plan definitions | Not yet — new |
| `platform_settings` | Feature flags, config | Not yet — new |
| `usage_snapshots` | Monthly usage per workspace | Not yet — new |
| `worker_heartbeats` | Worker liveness tracking | Not yet — new |
| `platform_roles` | Platform-level role assignments | Not yet — new (separate from workspace_members) |

**Note:** `worker_jobs`, `subscription_plans`, `platform_settings`, `usage_snapshots`, `worker_heartbeats`, and `platform_roles` are Phase 3 entities. They must not be added to the Phase 2 migration SQL.

---

## 4. Supabase Realtime Subscriptions (browser)

| Feature | Table | Filter | Used in |
|---|---|---|---|
| Approval badge count | `docs` | `workspace_id = X AND data->>'status' = 'ready'` | Business admin nav badge |
| Agent job status | `worker_jobs` | `workspace_id = X` | Agent jobs screen |
| Overview ticker | `audit_log` | `workspace_id = X` | Overview recent activity |
| Worker health | `worker_heartbeats` | None — platform only | Platform monitoring |

All Realtime subscriptions use the anon key with RLS. The RLS policy on each table ensures the subscription only delivers events for the authenticated user's workspace.
