# API Contracts

**Date:** 2026-12-17  
**Status:** Design — not implemented  
**Scope:** All HTTP endpoints in the target FastAPI backend, plus existing Vercel endpoints they replace

---

## Conventions

- Base URL (target): `https://api.gomax.app` (Render service)
- Auth: `Authorization: Bearer <supabase_access_token>` on all authenticated endpoints
- Workspace: `X-Workspace-Id: <workspace_id>` header; omit to auto-select single workspace
- All bodies: `Content-Type: application/json`
- All responses: `Content-Type: application/json`
- Pagination: `?page=1&per_page=50`; response includes `{ data: [], total, page, per_page }`
- Timestamps: ISO-8601 UTC strings

---

## 1. Auth Endpoints

### POST /auth/invite/accept

Accept an invitation and register the user. Replaces the custom trigger-based flow.

**Auth:** None (invitation token is the credential)

**Body:**
```json
{
  "token": "uuid-v4-invitation-id",
  "email": "user@example.com",
  "password": "min-8-chars"
}
```

**Responses:**

| Status | Body |
|---|---|
| 200 | `{ "access_token": "...", "refresh_token": "...", "user_id": "uuid" }` |
| 400 | `{ "error": "invalid_invite" }` — expired, used, or not found |
| 409 | `{ "error": "email_mismatch" }` — email doesn't match invitation |
| 429 | `{ "error": "rate_limited" }` |

**Notes:**
- Server verifies token exists, `accepted_at IS NULL`, `expires_at > NOW()`, `lower(email)` match
- Atomic: marks accepted + creates Supabase auth user + inserts workspace_members in one transaction
- On success: triggers welcome email via Supabase Auth email templates

---

### GET /auth/invite/{token}

Validate an invitation token (for the accept page to pre-fill email and show workspace name).

**Auth:** None

**Response 200:**
```json
{
  "valid": true,
  "email": "user@example.com",
  "workspace_id": "gomax",
  "workspace_name": "GoMax Industries",
  "role": "team_member",
  "expires_at": "2027-01-17T00:00:00Z"
}
```

**Response 404:** `{ "valid": false, "error": "not_found" }`  
**Response 410:** `{ "valid": false, "error": "expired" }`  
**Response 409:** `{ "valid": false, "error": "already_used" }`

---

## 2. Workspace Admin Endpoints

### GET /admin/users

List all workspace members.

**Auth:** Required. Role: `workspace_owner`, `workspace_admin`, `platform_owner`, `platform_admin`

**Response 200:**
```json
{
  "data": [
    {
      "user_id": "uuid",
      "email": "user@example.com",
      "role": "team_member",
      "joined_at": "2026-12-01T00:00:00Z",
      "suspended_at": null
    }
  ],
  "total": 1
}
```

---

### POST /admin/invite

Create an invitation for a new workspace member.

**Auth:** Required. Role: `workspace_owner`, `workspace_admin`, `platform_owner`, `platform_admin`

**Body:**
```json
{
  "email": "newuser@example.com",
  "role": "team_member",
  "expires_in_days": 7
}
```

**Responses:**

| Status | Body |
|---|---|
| 201 | `{ "invitation_id": "uuid", "expires_at": "..." }` |
| 400 | `{ "error": "invalid_role" }` — cannot invite platform roles via workspace endpoint |
| 409 | `{ "error": "pending_invite_exists" }` — active invitation for this email+workspace already exists |
| 409 | `{ "error": "already_member" }` — user is already an active member |

---

### PATCH /admin/users/{user_id}/role

Change a member's role.

**Auth:** Required. Role: `workspace_owner`, `platform_owner`, `platform_admin`

**Body:**
```json
{ "role": "workspace_admin" }
```

**Rules:**
- Cannot set a role equal to or higher than the caller's own role
- Cannot demote yourself

**Response 200:** `{ "user_id": "...", "role": "workspace_admin", "updated_at": "..." }`  
**Response 403:** `{ "error": "cannot_assign_role" }`  
**Response 400:** `{ "error": "cannot_self_demote" }`

---

### POST /admin/users/{user_id}/suspend

Suspend a workspace member.

**Auth:** Required. Role: `workspace_owner`, `workspace_admin`, `platform_owner`, `platform_admin`

**Body:** `{}` (empty)

**Rules:**
- Cannot suspend yourself
- Cannot suspend a user with an equal or higher role

**Response 200:** `{ "user_id": "...", "suspended_at": "..." }`  
**Response 403:** `{ "error": "forbidden" }`

---

### POST /admin/users/{user_id}/reinstate

Lift suspension.

**Auth:** Required. Role: `workspace_owner`, `workspace_admin`, `platform_owner`, `platform_admin`

**Response 200:** `{ "user_id": "...", "suspended_at": null }`

---

## 3. Content / Docs Endpoints

These replace direct Supabase REST calls from the browser. They add workspace-scoping and role checks that PostgREST/RLS cannot enforce at the application level.

### GET /docs/{collection}

List documents in a collection for the caller's workspace.

**Auth:** Required. Role: any active member.

**Query params:** `?page=1&per_page=50&sort=created_at&dir=desc`

**Response 200:**
```json
{
  "data": [
    {
      "id": "uuid",
      "collection": "posts",
      "data": { ... },
      "workspace_id": "gomax",
      "created_at": "...",
      "updated_at": "..."
    }
  ],
  "total": 50
}
```

---

### GET /docs/{collection}/{id}

Fetch a single document.

**Auth:** Required. Workspace-scoped — 404 if doc belongs to a different workspace.

**Response 200:** single document object  
**Response 404:** `{ "error": "not_found" }`

---

### POST /docs/{collection}

Create a new document.

**Auth:** Required. Role: `team_member` and above.

**Body:**
```json
{ "data": { ... } }
```

**Response 201:** created document object  
**Response 403:** `{ "error": "forbidden" }` — collection is protected (approvals, meta-goal)

**Protected collections (write blocked for non-owners):** `approvals`, `aiApprovals`, `fixApprovals`, `meta-goal`

---

### PATCH /docs/{collection}/{id}

Merge-update a document (deep merge of `data` field, same as cr.py merge op).

**Auth:** Required. Role: `team_member` and above.

**Body:**
```json
{ "data": { "field": "new value" } }
```

**Response 200:** updated document object  
**Response 404:** not found or wrong workspace  
**Response 403:** protected collection

---

### POST /docs/{collection}/{id}/approve

Set approval status on a document.

**Auth:** Required. Role: `workspace_owner`, `workspace_admin`, `platform_owner`, `platform_admin`

**Body:**
```json
{ "approved": true, "note": "looks good" }
```

**Response 200:** `{ "id": "...", "approved_at": "...", "approved_by": "uuid" }`

---

## 4. AI Reply Endpoint

Replaces `api/reply.js`.

### POST /ai/reply

Generate an instant AI reply to a post thread.

**Auth:** Required. Role: any active member.

**Body:**
```json
{
  "doc_id": "uuid",
  "thread_id": "string",
  "prompt": "user message"
}
```

**Response 200:**
```json
{
  "reply": "AI response text",
  "tokens_used": { "input": 400, "output": 120 },
  "wake_agent": false
}
```

**Notes:**
- Calls Anthropic API (claude-haiku-5-5 for speed)
- If reply contains `[[WAKE_AGENT]]`, triggers GitHub dispatch (same as reply.js)
- Workspace-scoped: doc_id must belong to caller's workspace

---

## 5. Instagram Endpoints

Replaces `api/ig.js`. All 6 actions become separate REST endpoints.

### POST /ig/connect

Initiate Instagram OAuth connection.

**Auth:** Required. Role: `workspace_owner`, `workspace_admin`

**Body:**
```json
{ "account_id": "string" }
```

**Response 200:** `{ "auth_url": "https://www.instagram.com/oauth/authorize?..." }`

---

### GET /ig/check

Check current connection status.

**Auth:** Required. Role: any active member.

**Response 200:**
```json
{
  "connected": true,
  "username": "gomaxindustries",
  "account_type": "BUSINESS",
  "token_expires_at": "2027-01-01T00:00:00Z"
}
```

---

### GET /ig/callback

OAuth callback handler (redirected from Instagram).

**Auth:** None — Instagram redirects here with `?code=...&state=...`

**Query:** `?code=...&state=<account_id>|<workspace_id>`

**Behaviour:** Exchanges code for token, upserts `ig_connections`, redirects to control room.

---

### POST /ig/publish

Publish a post to Instagram immediately.

**Auth:** Required. Role: `workspace_owner`, `workspace_admin`, `team_member`

**Body:**
```json
{
  "doc_id": "uuid",
  "caption": "Post caption",
  "media_url": "https://...",
  "media_type": "IMAGE"
}
```

**Response 200:** `{ "ig_media_id": "...", "permalink": "https://..." }`  
**Response 400:** `{ "error": "no_connection" }` — no active IG connection for workspace  
**Response 502:** `{ "error": "provider_error", "provider": "instagram" }`

---

### GET /ig/due

Trigger scheduled publish check. Called by Render cron, not the browser.

**Auth:** `Authorization: Bearer <CRON_SECRET>` (not a user JWT)

**Response 200:** `{ "published": 2, "skipped": 1, "errors": 0 }`

---

## 6. Agent Job Endpoints

Replaces `api/nudge.js` direct GitHub dispatch.

### POST /agents/jobs

Dispatch an agent job.

**Auth:** Required. Role: any active member.

**Body:**
```json
{
  "agent": "watcher",
  "reason": "inbox reply received",
  "doc_id": "uuid"
}
```

**Rules:**
- 45-second per-agent-instance cooldown (same as nudge.js)
- Checks for already-running workflow via GitHub API before dispatch

**Response 202:** `{ "job_id": "uuid", "queued_at": "..." }`  
**Response 429:** `{ "error": "cooldown_active", "retry_after": 30 }`

---

### GET /agents/jobs/{job_id}

Check job status.

**Response 200:**
```json
{
  "job_id": "uuid",
  "agent": "watcher",
  "status": "running",
  "started_at": "...",
  "finished_at": null
}
```

---

## 7. Platform Admin Endpoints (platform_owner / platform_admin only)

### POST /platform/workspaces

Create a new workspace (onboard a new business).

**Auth:** Required. Role: `platform_owner`, `platform_admin`

**Body:**
```json
{
  "workspace_id": "mehshafa",
  "name": "Meh Shafa",
  "owner_email": "owner@mehshafa.com"
}
```

**Response 201:** `{ "workspace_id": "...", "created_at": "..." }`

---

### GET /platform/workspaces

List all workspaces.

**Auth:** Required. Role: `platform_owner`, `platform_admin`

**Response 200:**
```json
{
  "data": [
    { "workspace_id": "gomax", "name": "GoMax Industries", "member_count": 3 },
    { "workspace_id": "mehshafa", "name": "Meh Shafa", "member_count": 1 }
  ]
}
```

---

## 8. Existing Endpoint Compatibility

For the transition period, existing JavaScript Vercel endpoints remain live and proxy to FastAPI or run as-is. See [EXISTING_API_COMPATIBILITY.md](EXISTING_API_COMPATIBILITY.md) for the full mapping.

| Existing | Target | Method |
|---|---|---|
| `/api/ig?action=upconnect` | `POST /ig/connect` | Proxy |
| `/api/ig?action=upcheck` | `GET /ig/check` | Proxy |
| `/api/ig?action=start` | `GET /ig/callback` | Proxy |
| `/api/ig?action=callback` | `GET /ig/callback` | Proxy |
| `/api/ig?action=publish` | `POST /ig/publish` | Proxy |
| `/api/ig?action=due` | `GET /ig/due` | Proxy |
| `/api/reply` | `POST /ai/reply` | Proxy |
| `/api/nudge` | `POST /agents/jobs` | Proxy |
