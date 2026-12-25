# Security fixes

Every item from `docs/auth/AUTH_ARCHITECTURE_AUDIT.md` section 4, what was
done, and the test that holds it in place. All tests are in `backend/tests/`
and run offline: `cd backend && python -m pytest`.

| # | Fix | Where | Test |
|---|---|---|---|
| A01 | Every data handler now resolves the caller's membership and role server-side and applies the same rule as `public.can_write()` before any service-key call. Non-members are rejected; `approvals`, `aiApprovals`, `fixApprovals` and `meta/goal` are owner-only; `ig_connections` and `members` are closed to the data API entirely. | `backend/routers/data.py`, `backend/core/permissions.py`, `backend/dependencies/auth.py` | `test_rbac.py` (25 tests) |
| A02 | One approval gate, used by every publishing path: the post exists, belongs to this workspace and account, is not archived, has an approval record, the decision is `yes`, the approved version equals the current version, and it is not already published. Re-checked after the claim is taken. | `backend/services/approval_service.py` | `test_publishing.py` (23 tests) |
| A03 | `state` is HMAC-SHA256 over `account.workspace.expiry` with the app secret, expires in 15 minutes, and is compared in constant time. | `backend/services/instagram_service.py` | `test_instagram.py::test_a_forged_state_is_rejected`, `…_tampered_…`, `…_expired_…` |
| A04 | The callback returns 302 back to the Control Room settings tab, with `?ig=connected|cancelled|failed`. | `backend/routers/ig.py` | `test_instagram.py::test_the_callback_stores_the_token_server_side_only` |
| A05 | `/api/nudge` and `/api/reply` require an active member; `/api/reply` applies the collection rule, so a thread can never be written onto an approval. | `backend/routers/nudge.py`, `backend/routers/reply.py` | `test_compatibility.py::test_reply_cannot_be_used_to_write_an_approval` |
| A06 | No token reaches the browser. Access and refresh tokens are HttpOnly, SameSite=Lax, Secure cookies set by the backend; `/api/auth/refresh` rolls them; the client refreshes once per 401 and replays the call. | `backend/core/session.py`, `backend/routers/auth.py`, `frontend/src/lib/api.ts`, `frontend/src/lib/auth.tsx` | `test_auth.py` (16 tests) |
| A07 | `POST /api/ig/due` (and `?action=due`) restored, cron-authenticated, running the same gate per post. | `backend/routers/ig.py`, `backend/services/publishing_service.py` | `test_publishing.py::test_the_scheduler_publishes_only_approved_due_posts` |
| A08 | Connections are read from and written to `public.ig_connections`, the table production uses, keyed by `account_id`. | `backend/services/ig_connection_service.py` | `test_instagram.py::test_the_callback_stores_the_token_server_side_only` |
| A09 | Login answers "Wrong email or password." for both a wrong password and an unknown address; recovery always answers `{"ok": true}`. | `backend/routers/auth.py` | `test_auth.py::test_unknown_user_gets_the_same_answer`, `…_recovery_never_reveals_…` |
| A10 | Membership lookup uses `limit(1)` and returns `None`, so a non-member gets 403 with a clear message. | `backend/services/members_service.py` | `test_rbac.py::test_a_supabase_login_without_membership_cannot_read_data` |
| A11 | Logout revokes the session through the Supabase admin API and clears both cookies even when the token was already dead. | `backend/routers/auth.py` | `test_auth.py::test_logout_clears_cookies_even_for_a_dead_token` |
| A12 | CORS is limited to the configured origins, the methods in use and three headers. | `backend/main.py` | — |
| A13 | Every denial is logged with the actor, the action and the reason. No token, password or key is ever logged. | `backend/core/audit.py` | `test_security_core.py::test_the_identity_never_prints_its_token` |

## Also fixed, from the earlier audit

| # | From | Fix |
|---|---|---|
| S12 | `docs/migration/SECURITY_AUDIT.md` | `control-room/api/ig.js` now compares the OAuth state signature and `x-cron-secret` with `crypto.timingSafeEqual` through one `sameSecret()` helper. The HMAC itself is unchanged, so links already in flight keep working. |
| S11 | same | `control-room/api/reply.js` verifies the caller's token before the answer can say anything about this deployment's configuration. |
| S16 | same | The new frontend sends a Content-Security-Policy, HSTS and Permissions-Policy (`frontend/vercel.json`). |
| BUG-01 | `docs/migration/NEW_STACK_READINESS_AUDIT.md` | `GITHUB_REPO` now defaults to `gomax_marketing_agent`. |

## Deliberately not changed

* **Legacy `cr-shim.js` sign-up and session.** It is the live product. Retiring
  it is Phase 8 and needs the new app to be feature-complete first
  (`docs/migration/NEW_STACK_READINESS_AUDIT.md` lists what is still missing).
* **S02, self-service first login.** Turning email confirmation on is a
  Supabase Auth setting on the production project, not a code change. It is on
  the deployment checklist.
* **S06, what a `team` member may edit.** Narrowing it would change business
  permissions. It is recorded, and the permission model is now in one file, so
  a decision to narrow it is a one-line change with tests.
* **S07, Instagram tokens in plain text.** Encrypting them changes the shape of
  a production table that the live app writes. Phase 3, with staging.
