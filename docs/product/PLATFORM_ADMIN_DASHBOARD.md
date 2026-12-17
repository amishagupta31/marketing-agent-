# Platform Admin Dashboard

**Date:** 2026-12-17  
**Status:** Design — not implemented  
**Audience:** Platform Owner, Platform Admin  
**Access:** Separate route prefix `/platform` — never shown to workspace users

---

## Overview

The Platform Admin Dashboard is the central operations interface for GoMax as a SaaS product. It is used by the GoMax team (Sharad, Sanidhi, contractors) to manage all client businesses, users, subscriptions, and system health.

It is entirely separate from any business-level dashboard. A workspace user who accidentally receives a `/platform` URL receives a 403 — no information leaks.

---

## 1. Overview Screen

**Route:** `/platform`  
**Permission:** `platform_owner`, `platform_admin`

**Purpose:** Single-screen health summary. First thing seen on login.

**Sections:**

| Section | Contents |
|---|---|
| Active businesses | Count of active businesses; count suspended |
| Active users | Total users across all workspaces; active in last 7 days |
| Today's jobs | Jobs run today: succeeded / failed / pending |
| Publishing | Posts published today; publish failures in last 24 h |
| Provider health | Anthropic ✓, Meta ✓, Supabase ✓ — live status pills |
| Recent alerts | Last 5 failed jobs with business name, type, time |

**Empty state:** "No businesses yet. Create the first one." with a Create Business button.  
**Loading state:** Skeleton tiles; data loads in parallel.  
**Error state:** Each section loads independently. A section that fails shows a retry button, not a full-page error.

**Acceptance criteria:**
- Page loads in < 2 s on a cold start
- Each tile refreshes on a 60-second interval
- Clicking any alert row navigates to the relevant job detail

---

## 2. Businesses Module

### 2a. Business List

**Route:** `/platform/businesses`

**Columns:** Name, Workspace ID, Status, Plan, Owner, Members, Created, Last active, Actions

**Status values:** `active` (green), `suspended` (amber), `deactivated` (red)

**Filters:** Status, Plan tier, Created date range  
**Search:** Name, workspace ID, owner email

**Actions per row:**
- View details
- Suspend / Activate / Deactivate
- Assign owner

**Empty state:** "No businesses registered."  
**Pagination:** 50 per page; server-side.

---

### 2b. Create Business

**Route:** `/platform/businesses/new`  
**Permission:** `platform_owner`, `platform_admin`

**Form fields:**

| Field | Validation |
|---|---|
| Business name | Required, 2–80 chars |
| Workspace ID | Required, 3–30 chars, lowercase alphanumeric + hyphens, unique |
| Owner email | Required, valid email, will receive invite |
| Plan tier | Select: Starter / Growth / Scale / Custom |
| Notes | Optional, internal |

**On submit:**
1. Create row in `workspaces` table
2. Create invitation for owner email
3. Send invite email via Supabase Auth
4. Redirect to business detail page

**Error states:**
- Workspace ID already taken → inline validation, suggest alternatives
- Owner email already a member of another workspace → warn, allow or block based on platform policy flag

---

### 2c. Business Detail

**Route:** `/platform/businesses/:workspace_id`

**Tabs:**

**Overview tab:**
- Business name, workspace ID, status, plan, created date
- Owner name and email
- Member count, active member count
- Integration status: Instagram connected Y/N, token expires in N days
- Last agent run time
- Last published post

**Members tab:**
- Table: User, Role, Joined, Last login, Status, Actions (suspend, change role, remove)
- Add member button (opens invite flow)

**Usage tab:**
- AI tokens used this month vs plan limit
- Posts published this month
- Media files generated this month
- Storage used

**Activity tab:**
- Last 50 audit_log entries for this workspace, most recent first
- Filter by action type

**Integrations tab:**
- Instagram connection status, account name, token expiry
- Actions: Force reconnect, Revoke

**Actions (top right):**
- Suspend Business — disables all logins for workspace, blocks agent jobs
- Reactivate Business
- Deactivate Business (soft delete — keeps data, blocks all access)
- Edit Plan

**Empty states:** Each tab shows "No data yet" when the business is new.  
**Error state:** If workspace_id not found → 404 page with link back to business list.

---

## 3. User Management Module

### 3a. User List

**Route:** `/platform/users`

**Columns:** Email, Name, Workspace(s), Role, Status, Last login, Invited, Actions

**Filters:** Workspace, Role, Status (active / suspended / pending invitation)  
**Search:** Email, name

**Actions per row:** View, Suspend, Reactivate, Remove from workspace

---

### 3b. Invite User

**Route:** `/platform/invitations/new`  
**Permission:** `platform_owner`, `platform_admin`

**Form:**

| Field | Note |
|---|---|
| Email | Required |
| Workspace | Select from active workspaces |
| Role | Select from permitted roles (cannot invite platform_owner) |
| Expires in | 7 days (default), 1 day, 30 days |

**On submit:** Creates row in `invitations`, sends email.

---

### 3c. Invitation List

**Route:** `/platform/invitations`

**Columns:** Email, Workspace, Role, Status (pending / accepted / expired / revoked), Sent, Expires, Actions

**Actions:** Resend, Revoke

**Filters:** Status, Workspace, Sent date range

---

### 3d. User Detail

**Route:** `/platform/users/:user_id`

**Sections:**
- Identity: email, name, auth provider, created, last login, MFA status
- Workspace memberships: table of workspace, role, joined, suspended_at
- Invitation history: all invitations sent to this email
- Audit log: all actions this user has taken (last 100)

**Actions:**
- Suspend all memberships
- Remove from specific workspace
- Force logout (invalidate all sessions via Supabase admin API)

---

## 4. Platform Monitoring Module

**Route:** `/platform/monitoring`

**Tabs:**

### Jobs tab

Table of `worker_jobs`, most recent first.

Columns: Job type, Workspace, Status, Attempts, Queued, Started, Finished, Error

Filters: Status (failed / running / pending / done), Job type, Workspace, Last N hours

Actions: Retry failed job (re-enqueue with attempts reset to 0)

**Key alert:** Any job `status = 'failed' AND attempts >= max_attempts` appears in the red banner at top.

---

### Publishing tab

Instagram publish jobs only.

Columns: Post ID, Workspace, Account, Scheduled for, Status, IG Media ID, Error

Actions: Force publish (re-enqueue), View post doc

---

### Errors tab

Aggregated error log from `audit_log WHERE action = 'error'`.

Grouped by: Error type, Provider, Workspace

Time range filter: last 1h / 6h / 24h / 7d

---

### Worker Health tab

One row per worker type: agent-worker, media-worker, ig-publish-worker, voice-worker.

Columns: Worker, Last heartbeat, Jobs processed today, Jobs failed today, Status

**Status:** `healthy` (heartbeat < 2 min ago), `degraded` (2–10 min), `down` (> 10 min or no heartbeat)

---

### Provider Status tab

One row per provider: Anthropic, Meta Graph, Supabase, GitHub, ElevenLabs.

Columns: Provider, Last successful call, Last error, Error rate (1h), Status pill

---

## 5. Subscriptions & Usage Module

**Route:** `/platform/subscriptions`

**Note:** No payment processing. This module tracks plan assignment and usage limits only.

### Plan List

Table of defined plans.

| Plan | AI tokens/mo | Posts/mo | Media renders/mo | Members | Price (display only) |
|---|---|---|---|---|---|
| Starter | 100,000 | 30 | 10 | 3 | ₹X/mo |
| Growth | 500,000 | 150 | 50 | 10 | ₹X/mo |
| Scale | 2,000,000 | Unlimited | 200 | 25 | ₹X/mo |
| Custom | Negotiated | Negotiated | Negotiated | Negotiated | Custom |

Plans stored in `subscription_plans` table. Editing a plan updates all workspaces on that plan.

### Workspace Usage

Table: Workspace, Plan, AI tokens used, Posts published, Media renders, Storage, Members, % of limit

Color coding: green < 70%, amber 70–90%, red > 90%

Filter: Workspace, Plan tier, Over-limit only

### Usage History

Per-workspace usage graph by month (bar chart). Metric selector: tokens, posts, renders.

---

## 6. Platform Settings Module

**Route:** `/platform/settings`  
**Permission:** `platform_owner` only (platform_admin: read-only)

**Tabs:**

### Provider Configuration

| Setting | Type | Note |
|---|---|---|
| Anthropic model (instant reply) | Select | claude-haiku-5-5, claude-sonnet-5-5 |
| Anthropic model (agent jobs) | Select | claude-sonnet-5-5, claude-opus-5-5 |
| Meta Graph API version | Text | e.g. v23.0 |
| Instagram publish provider | Select per workspace | meta_direct / uploadpost |
| UploadPost enabled | Toggle | Platform-wide |

**Security rule:** No secret values are shown or editable here. Provider secrets are set in Render env vars only. This screen shows configuration that affects behavior, not credentials.

---

### Feature Flags

| Flag | Default | Effect |
|---|---|---|
| `invite_only_signup` | ON | Blocks all signups without invitation |
| `workspace_creation_open` | OFF | Allow platform admins to create workspaces |
| `voice_synthesis_enabled` | ON | Allow voice worker jobs |
| `media_render_enabled` | ON | Allow media worker jobs |
| `uploadpost_enabled` | OFF | Use UploadPost for Instagram publish |
| `audit_log_retention_days` | 90 | Auto-delete audit_log entries older than N days |

Stored in `platform_settings` table, one row per key.

---

### Security Settings

| Setting | Note |
|---|---|
| Invitation expiry (default days) | 7 |
| Session max age | 24 h |
| MFA requirement | Off / Recommended / Required (platform admin only for now) |
| Allowed email domains | Optional allowlist |

---

### Maintenance Mode

Toggle: `maintenance_mode_enabled`

When ON:
- All browser requests to `/platform` and `/` return a maintenance page
- Background workers continue running
- FastAPI `/health` endpoint still returns 200
- Platform owner can bypass via `?bypass=<MAINTENANCE_BYPASS_TOKEN>`

---

## 7. Audit Logs Module

**Route:** `/platform/audit`

Displays `public.audit_log` for all workspaces (platform admins see all).

Columns: Time, Actor, Workspace, Action, Entity type, Entity ID, Detail, IP

Filters: Workspace, Actor, Action type, Time range

Export: CSV download, last 10,000 rows

**Sensitive data rule:** Detail column never contains tokens, passwords, or PII beyond user_id. The audit middleware strips these before writing.

---

## 8. Integrations Module

**Route:** `/platform/integrations`

One card per integration.

**Instagram:** Connected workspaces count, any expired tokens, last publish time, action: view all connections  
**GitHub Actions:** Last workflow run, status, link to Actions tab  
**Anthropic:** API key set Y/N (not the value), last successful call, error rate  
**UploadPost:** Enabled Y/N, last successful call  
**Render:** Service status (via Render API health endpoint), worker count

No secrets displayed.
