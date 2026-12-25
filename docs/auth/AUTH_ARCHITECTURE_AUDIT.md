# Authentication and authorization: audit of what exists

Audited 21 Dec 2026 on `main` @ `3900d17`, from the code in this repo. No
production call was made, no production data was read or written.

## 1. The two applications

| | Legacy Control Room | New Control Room |
|---|---|---|
| Where | `control-room/` → https://gomax-control-room.vercel.app | `frontend/` (Next.js) + `backend/` (FastAPI) |
| Status | **In production.** Every push to `main` republishes it. | **Not in production.** No traffic, no users. |
| Identity | Supabase Auth, in the browser (`control-room/cr-shim.js`) | Supabase Auth, through the backend |
| Session | `supabase-js`, `persistSession: true` → localStorage | HttpOnly cookies set by the backend |
| Data access | Browser → PostgREST with the user's JWT; **RLS enforces everything** | Browser → backend → Supabase **service key**, RLS bypassed |
| Membership | `members` row read in the browser, and in RLS | `public.members`, read server-side |
| Publishing | `control-room/api/ig.js` | `backend/routers/ig.py` |

Both use the same Supabase project, the same `auth.users`, the same
`public.members` and the same `public.docs`. There is one identity provider
already; what differed was how each app established a session and who checked
permissions.

## 2. Roles as they actually exist

`public.members.role` has `check (role in ('owner','team'))` (`supabase/schema.sql:17`).
There are exactly two roles, and the production backup of 17 Dec holds one
member: `gomaxindustries2272@gmail.com`, role `owner`.

| Role | Where it is enforced today |
|---|---|
| `owner` | `public.is_owner()` and `public.can_write()` in RLS; `ownerFrom()` in `control-room/api/ig.js`; `state.isOwner` in `control-room/index.html` (UI only) |
| `team` | `public.is_member()`; everything that is not owner-only |

What `owner` can do and `team` cannot, in the live system:
approve / un-approve a post (`approvals`), approve an AI reel (`aiApprovals`),
decide a fix (`fixApprovals`), set the follower goal (`meta/goal`), connect an
Instagram account, publish, and see the Admin tab.

What `team` can do: read everything, and create, edit and delete posts, ideas,
tasks, reports, AI reels, growth and every other `meta` document.
(Recorded as finding S06 in `docs/migration/SECURITY_AUDIT.md`; it is current
behaviour and has been preserved, not widened and not narrowed.)

## 3. Duplicate implementations found

| # | Duplicate | Where | Decision |
|---|---|---|---|
| D1 | Two login forms | `control-room/cr-shim.js` `loginForm()` and `frontend/.../AuthGate.tsx` | Kept both for now: the legacy one is the live product. The new one is now the single path inside the new app. |
| D2 | Two session stores | `supabase-js` localStorage (legacy) and `localStorage["cr_token"]` (new) | The new app's token-in-localStorage is **removed**; the session is HttpOnly cookies. |
| D3 | Two membership checks per request path | browser `members` read + RLS (legacy); `_auth()` + nothing (new) | One server-side check: `dependencies/auth.py:require_member`. |
| D4 | Four hand-rolled auth blocks in the backend | `routers/data.py:_auth`, `routers/ig.py:_auth`, `routers/nudge.py`, `routers/reply.py`, `routers/admin.py:_require_owner` | All replaced by the shared dependencies. No router does its own check. |
| D5 | Two owner checks | `admin.py:_require_owner` and `ig.js:ownerFrom` | One `require_owner` / `require_permission` in the backend; `ig.js` is untouched production. |
| D6 | Two Instagram connection stores | `public.ig_connections` (production) and `docs/ig_connections` (new backend) | The new backend now uses `public.ig_connections`, the table production already writes. The `docs` collection is closed off. |
| D7 | Two password-setting paths | `cr-shim.js` `newPassForm()` (`updateUser`) and `/api/auth/set-password` | One backend endpoint for the new app; the legacy page is unchanged. |
| D8 | First-time self sign-up | `cr-shim.js` `signUp` (legacy) | Not reproduced in the new app. Invitation only. |

## 4. Findings (new backend, before this work)

| # | Severity | Finding |
|---|---|---|
| A01 | **Critical** | `routers/data.py` verified a token and then read and wrote **every collection with the service key**. Any Supabase login of this project — including one with no `members` row — could read all client data and write `approvals`, `aiApprovals`, `fixApprovals` and `meta/goal`. RLS could not help: the service key bypasses it. |
| A02 | **Critical** | `routers/ig.py` `action=publish` published any post with a video URL. It never looked at `approvals`. The business rule "nothing goes live without approval of that exact version" was not enforced anywhere in the new stack. |
| A03 | **High** | OAuth `state` was `f"{account}:{workspace}"` — unsigned, no expiry. Anyone could forge a callback. |
| A04 | **High** | The OAuth callback returned JSON instead of redirecting, so connecting never completed. |
| A05 | **High** | `routers/nudge.py` and `routers/reply.py` accepted any valid token, member or not; `reply.py` would merge into **any** collection and id, `approvals` included. |
| A06 | **High** | `/api/auth/login` returned the refresh token in the body; the frontend stored the access token in `localStorage` and **threw the refresh token away**, so every session died after an hour with no way back. |
| A07 | Medium | `action=due` did not exist: scheduled publishing was absent from the new backend. |
| A08 | Medium | Connections were written to `docs/ig_connections`, where the production table is `public.ig_connections` — existing connections would not have been found. |
| A09 | Medium | Login reported the raw Supabase error, which distinguishes "no such user" from "wrong password". |
| A10 | Medium | `.single()` on `members` raises when there is no row, so `/api/auth/me` 500s for a non-member instead of 403. |
| A11 | Low | No logout on the server; `/api/auth/logout` called `sign_out()` on the shared service client. |
| A12 | Low | CORS allowed every header and method with credentials. |
| A13 | Low | No security logging: a denied write left no trace. |

Each is fixed in `docs/auth/SECURITY_FIXES.md`.
