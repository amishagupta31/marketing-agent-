# Redundant implementations: what may go, and what has to be true first

Nothing in this list has been removed. Each line says what evidence closes it.

| # | Candidate | Why it is still here | What has to be true |
|---|---|---|---|
| R1 | `control-room/cr-shim.js` login, sign-up, forgot-password and new-password forms | It is the live product's only way in. | The new Control Room is feature-complete (writes, detail drawer, chat, IG settings — see `docs/migration/NEW_STACK_READINESS_AUDIT.md`), cut over, and run for a full publishing week. |
| R2 | `control-room/index.html` / `new.html` | Same. | Same as R1. |
| R3 | `control-room/api/ig.js` | It is what publishes today. | R1, and the new backend has published a real post for every account. |
| R4 | `control-room/api/reply.js`, `api/nudge.js` | Live chat replies and agent waking. | R1, and the new `/api/reply` reaches parity (BUG-02 … BUG-04 in the readiness audit are still open). |
| R5 | Self-service first sign-up (`signUp` in `cr-shim.js`) | Removing it from the live page is a product change: a member who has never set a password uses it. | Every member on the team list has a login, **and** invitations are in use. Until then `supabase/signup_guard.sql` keeps it limited to the team list. Not reproduced in the new app. |
| R6 | `docs` collection `ig_connections` | Written by the old `backend/routers/ig.py`. | Already unreachable: closed in `core/permissions.FORBIDDEN_COLLECTIONS`. Check the collection is empty in production before dropping the rows: `select id from public.docs where collection='ig_connections';` |
| R7 | `backend/services/upload_post_service.py` and the `uploadpost` branch | Accounts publish through it today. | The sequence in `docs/auth/INSTAGRAM_MIGRATION_REPORT.md` section 4. |
| R8 | `NEXT_PUBLIC_BACKEND_URL` | Replaced by the same-origin proxy. | Already unused in code. Remove it from the Vercel project when the new frontend is deployed. |
| R9 | `backend/jiter.py` | **Not a candidate.** It is a deliberate pure-Python stand-in for a compiled `jiter` DLL that is blocked on the development machine, imported by name at runtime by the Anthropic SDK's JSON path. Leave it. | — |

## Already consolidated (no file to delete)

* Five hand-rolled auth blocks in the routers → `backend/dependencies/auth.py`.
* Two owner checks → `require_owner` / `require_permission`.
* Two membership lookups → `services/members_service.get_membership`.
* Two places deciding "is this approved" → `services/approval_service.is_approved_now`.
* Two Instagram connection stores → `public.ig_connections`.
* Three components each holding a session → one `AuthProvider`.
