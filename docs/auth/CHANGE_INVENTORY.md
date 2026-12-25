# What changed

**No file, route, table, column, role, policy, user or integration was
deleted.** Nothing in this work removes anything from production.

## Added

| File | What it is |
|---|---|
| `backend/core/config.py` | Every environment variable, named once. |
| `backend/core/security.py` | Token verification (JWKS / HS256 / Auth API) and constant-time secret comparison. |
| `backend/core/permissions.py` | The role model — `owner`, `team` — and the collection rules that mirror `public.can_write()`. |
| `backend/core/session.py` | The HttpOnly session cookies. |
| `backend/core/validation.py` | E-mail, account id, collection and document id validators. |
| `backend/core/audit.py` | Security logging of allowed and denied actions. Never logs a secret. |
| `backend/dependencies/auth.py` | `get_current_user`, `require_authenticated_user`, `require_member`, `require_role`, `require_owner`, `require_permission`, `require_cron`, `require_publisher`. |
| `backend/services/members_service.py` | The trusted read of `public.members`. |
| `backend/services/approval_service.py` | The approval gate and the atomic publish claim. |
| `backend/services/publishing_service.py` | One path from a publish request to Instagram, for every caller. |
| `backend/services/ig_connection_service.py` | One interface to a connection, whichever provider made it. |
| `backend/services/upload_post_service.py` | The Upload-Post provider, kept working. |
| `backend/tests/` | 112 offline tests. |
| `backend/pytest.ini`, `backend/requirements-dev.txt` | Test configuration; pytest stays out of the production image. |
| `frontend/src/lib/auth.tsx` | The one `AuthProvider` the app reads its session from. |
| `supabase/publish_claim.sql` | `claim_publish()` and `release_publish_claim()`. Additive: two functions, no table touched. |
| `supabase/publish_claim_rollback.sql` | Undo for the above. |
| `docs/auth/*` | This set of documents. |

## Changed

| File | Change |
|---|---|
| `backend/main.py` | Logging; CORS limited to the methods and headers in use; `/health` reports missing settings by name. |
| `backend/routers/auth.py` | Cookie session, `/api/auth/refresh`, real logout, non-revealing errors, invite/recovery through one verified path. |
| `backend/routers/data.py` | Membership and permission enforced before every service-key call. **The critical fix.** |
| `backend/routers/admin.py` | Centralized dependencies; role changes guarded; owner-count guard; prefix instead of repeated paths (same URLs). |
| `backend/routers/ig.py` | Approval gate on publish, signed state, 302 callback, `due` restored, per-provider connect, named routes plus the old `?action=` entry point. |
| `backend/routers/nudge.py`, `backend/routers/reply.py` | Membership and collection rules. |
| `backend/services/supabase_service.py` | Separate service and auth clients; `.single()` removed. |
| `backend/services/instagram_service.py` | Signed state, Unified Login `config_id`, reels / stories / carousels, processing wait. |
| `backend/services/github_service.py` | `GITHUB_REPO` default corrected to `gomax_marketing_agent`. |
| `backend/.env.example` | Every variable the backend reads, with what it is for. |
| `frontend/src/lib/api.ts` | Same-origin, credentials, single-flight refresh, one endpoint per action. No token handling. |
| `frontend/src/lib/store.ts` | Role and permissions mirrored from the session; `callApi` replaced by named helpers. |
| `frontend/src/app/layout.tsx` | Wrapped in `AuthProvider`. |
| `frontend/src/components/layout/AuthGate.tsx` | One sign-in path; invite and recovery; link errors handled; no token stored. |
| `frontend/src/components/layout/AppShell.tsx` | Session comes from the provider; no boot token check. |
| `frontend/src/components/layout/Sidebar.tsx`, `panels/AdminPanel.tsx`, `panels/InboxPanel.tsx`, `panels/SettingsPanel.tsx` | Read the session from the provider. |
| `frontend/next.config.ts`, `frontend/.env.local.example` | The browser calls its own origin; `BACKEND_URL` is server-side. |
| `frontend/vercel.json` | CSP, HSTS, Permissions-Policy. |
| `tests/static/check_static.py` | Compiles every backend file; asserts the roles and owner-only collections have not changed; checks the migration files exist. |

## Changed in production code

Two files in `control-room/`, which **is** the live site. Both changes are
behaviour-identical; neither is deployed by this work. Pushing them to `main`
redeploys the Control Room, so the user decides when.

| File | Change | Why it is safe |
|---|---|---|
| `control-room/api/ig.js` | One `sameSecret()` helper using `crypto.timingSafeEqual`, used for the OAuth state signature and `x-cron-secret`. | Same accept/reject decision for every input; the HMAC itself is unchanged, so links already in flight and the existing `CRON_SECRET` keep working. `node --check` passes; `tests/static/check_static.py` 69/69. |
| `control-room/api/reply.js` | The caller's token is verified before the answer can mention configuration. | One extra request on a path that already made several with the same token; no change to any successful response. |

## Deleted

Nothing. Candidates and the evidence needed before each can go are in
`docs/auth/REMOVAL_CANDIDATES.md`.
