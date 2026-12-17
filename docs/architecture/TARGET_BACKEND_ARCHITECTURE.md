# Target Backend Architecture

**Date:** 2026-12-17  
**Status:** Design — not implemented  
**Prerequisite:** Phase 1 staging complete; Phase 2 multi-tenant migration approved and executed

---

## 1. Current State Summary

The existing backend is a minimal JavaScript-on-Vercel system with no Python server, no API framework, no middleware layer, and direct Supabase access from the browser:

| Component | Current | Target |
|---|---|---|
| API layer | 3 Vercel JS functions (ig.js, reply.js, nudge.js) | Python FastAPI on Render |
| Auth verification | Each function manually checks Supabase auth | Shared middleware, single point |
| Workspace resolution | None — single workspace | Middleware-verified per request |
| DB access from API | Direct REST (service-role key) | SQLAlchemy async + Supabase pool |
| Background jobs | GitHub Actions (cron + webhook) | Python workers on Render |
| Media generation | Mac-local scripts (ffmpeg, Pillow, Playwright) | Worker tasks, Mac optional |
| AI calls | GitHub Actions Claude Code OAuth | FastAPI → Anthropic API direct |
| Agent orchestration | GitHub Actions YAML | Worker job queue |

---

## 2. Technology Stack

```
Browser (Next.js / TypeScript)
        │  HTTPS (JWT in Authorization header)
        ▼
Vercel Edge  ─────────────────────────────────────────────
  - Static assets, Next.js SSR pages
  - /api/* routes → proxy to FastAPI (or keep thin JS shims during migration)

FastAPI (Python 3.12+, Render)  ───────────────────────────
  - Single origin for all API calls
  - Auth middleware: verify Supabase JWT every request
  - Workspace middleware: resolve workspace_id, role, permissions
  - Route handlers: thin — validate input, call service layer, return response
  - Service layer: business logic, DB access, provider calls

Supabase ───────────────────────────────────────────────────
  - PostgreSQL: primary store (docs, workspace_members, invitations, audit_log)
  - Auth: JWT issuance, session management, email confirmation
  - Storage: media attachments (private bucket in target)
  - Realtime: browser subscriptions to docs table

Python Workers (Render background workers) ─────────────────
  - AI agent jobs (content generation, approval checks, viral scouting)
  - Media render jobs (ffmpeg, Pillow, Playwright)
  - Instagram publish jobs (scheduled, per-workspace)
  - Voice synthesis (Kokoro, ElevenLabs)

External Providers ─────────────────────────────────────────
  - Anthropic: Claude claude-sonnet-5-5 / claude-haiku-5-5
  - Meta Graph API v23+: Instagram OAuth, Content Publishing
  - Google Flow (via flow-mcp): image / video generation
  - Kokoro ONNX: local voice synthesis (Hindi)
  - ElevenLabs: voice synthesis (cloud)
  - UploadPost: alternative Instagram publish path
```

---

## 3. Authentication Flow

```
1. Browser → POST /auth/v1/token (Supabase Auth directly)
   ← access_token (JWT, 1 h), refresh_token (7 d)

2. Browser → FastAPI  with  Authorization: Bearer <access_token>
   
3. FastAPI AuthMiddleware:
   a. Decode JWT (HS256, Supabase JWT secret — never send to client)
   b. Verify exp, iat, aud
   c. Extract sub (user UUID), email
   d. Lookup workspace_members WHERE user_id = sub AND suspended_at IS NULL
   e. If no active membership: 401
   f. Attach WorkspaceContext { user_id, workspace_id, role } to request state

4. All subsequent handler code uses request.state.ctx — never re-reads JWT claims
   for authorization decisions
```

**Key security rules:**
- JWT secret never leaves the FastAPI server
- Supabase publishable key is frontend-only (anon read path)
- Service-role key is FastAPI-only (database writes, admin operations)
- Workspace ID is never trusted from request body or query string — always from workspace_members

---

## 4. Workspace Resolution Middleware

Every request that touches tenant data goes through:

```python
class WorkspaceContext:
    user_id: UUID
    workspace_id: str       # e.g. "gomax"
    role: str               # workspace_owner | workspace_admin | team_member | client
    suspended_at: None      # guaranteed None (middleware rejects if set)

async def workspace_middleware(request: Request, call_next):
    token = extract_bearer(request)
    claims = verify_jwt(token)                       # raises 401 on failure
    user_id = claims["sub"]
    
    # Allow multi-workspace users: workspace is specified in X-Workspace header
    # or first active workspace if only one
    requested_ws = request.headers.get("X-Workspace-Id")
    
    membership = await db.fetch_one(
        "SELECT workspace_id, role FROM workspace_members "
        "WHERE user_id = $1 AND (workspace_id = $2 OR $2 IS NULL) "
        "AND suspended_at IS NULL LIMIT 1",
        user_id, requested_ws
    )
    if not membership:
        raise HTTPException(401, "No active workspace membership")
    
    request.state.ctx = WorkspaceContext(
        user_id=user_id,
        workspace_id=membership["workspace_id"],
        role=membership["role"],
    )
    return await call_next(request)
```

---

## 5. Authorization Middleware

Role checks are inline on each route — no separate middleware, to keep the logic visible:

```python
def require_role(*roles):
    def dep(ctx: WorkspaceContext = Depends(get_ctx)):
        if ctx.role not in roles:
            raise HTTPException(403, "Insufficient role")
    return dep

# Usage:
@router.post("/docs/{collection}/{id}/approve")
async def approve(
    collection: str, id: str,
    _: None = Depends(require_role("workspace_owner", "platform_owner")),
    ctx: WorkspaceContext = Depends(get_ctx),
):
    ...
```

Roles that may never be assigned by a user to themselves are enforced at the database level (workspace_members RLS; see Phase 2 migration).

---

## 6. Database Access

FastAPI uses `asyncpg` (direct Postgres) rather than the Supabase REST API. This avoids the PostgREST query size limit, allows transactions, and removes PostgREST as a point of failure.

```
FastAPI  →  asyncpg pool  →  Supabase Postgres (transaction pooler, port 6543)
```

The service-role key is never used for direct DB access in the target — FastAPI connects as a named application role with limited grants:

```sql
create role gomax_api login password '...' ;
grant select, insert, update, delete on public.docs to gomax_api;
grant select, insert, update on public.workspace_members to gomax_api;
grant select, insert on public.invitations, public.audit_log to gomax_api;
-- ig_connections: service-role only (token storage)
```

RLS is kept as the final safety net but the application never relies on it being the only gate.

---

## 7. Project Structure (target FastAPI app)

```
backend/
  main.py                  # FastAPI app, middleware registration
  config.py                # Settings (Pydantic BaseSettings, reads .env)
  db.py                    # asyncpg pool, query helpers
  auth.py                  # JWT verification, WorkspaceContext
  middleware/
    workspace.py           # workspace resolution
    audit.py               # write to audit_log on mutating requests
  routers/
    auth.py                # /auth/* (invite acceptance, password reset)
    workspaces.py          # /workspaces/*
    users.py               # /admin/users/*
    docs.py                # /docs/* (content, approvals)
    agents.py              # /agents/jobs/*
    media.py               # /media/upload, /media/render
    instagram.py           # /ig/* (replaces current ig.js)
    admin.py               # /platform/admin/*
  services/
    invite.py              # invitation flow
    publish.py             # Instagram publish logic (from ig.js)
    ai_reply.py            # instant chat reply (from reply.js)
  workers/
    queue.py               # job queue (Redis or Supabase-backed simple queue)
    agent_runner.py        # wraps Claude Code SDK calls
    media_render.py        # ffmpeg/Pillow/Playwright job execution
    ig_publish.py          # scheduled publish worker
```

---

## 8. Security Boundaries

```
┌─────────────────────────────────────────────────────┐
│  PUBLIC (no auth required)                          │
│    GET /health                                      │
│    GET /auth/invite/{token}  (token validates itself│
└─────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────┐
│  AUTHENTICATED (valid JWT + active workspace)       │
│    GET/POST /docs/*                                 │
│    POST /docs/*/approve  → owner/admin only         │
│    GET /media/*                                     │
│    POST /agents/jobs  → triggers background work    │
└─────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────┐
│  ADMIN ONLY (workspace_owner / platform_admin)      │
│    POST /admin/invite                               │
│    PATCH /admin/users/:id/role                      │
│    POST /admin/users/:id/suspend                    │
└─────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────┐
│  PLATFORM ONLY (platform_owner / platform_admin)    │
│    POST /platform/workspaces                        │
│    GET /platform/workspaces (all)                   │
└─────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────┐
│  SERVICE ONLY (internal CRON_SECRET header)         │
│    POST /ig?action=due  (scheduled publish)         │
└─────────────────────────────────────────────────────┘
```

---

## 9. Error Handling

| Scenario | HTTP | Body |
|---|---|---|
| Missing / invalid JWT | 401 | `{"error": "unauthorized"}` |
| No active workspace membership | 401 | `{"error": "no_workspace"}` |
| Suspended account | 401 | `{"error": "account_suspended"}` |
| Insufficient role | 403 | `{"error": "forbidden", "required": ["workspace_owner"]}` |
| Validation error | 422 | Pydantic error detail |
| External provider failure | 502 | `{"error": "provider_error", "provider": "anthropic"}` |
| Rate limit | 429 | `{"error": "rate_limited", "retry_after": 60}` |

All errors are logged to `audit_log` with `actor_id`, `workspace_id`, `action = "error"`, and sanitised detail (no credentials, no PII beyond user_id).

---

## 10. Logging and Monitoring

- **Structured JSON logs** on stdout (Render streams to Datadog / Papertrail).
- **Request logs:** method, path, workspace_id, role, duration, status — no body values.
- **Audit log:** every mutating action on docs, members, invitations written to `public.audit_log` via the audit middleware.
- **Provider calls:** logged with provider name, model, token counts — no prompt content.
- **Secrets never appear in logs** — the audit middleware scrubs any key that matches known secret patterns before writing.
