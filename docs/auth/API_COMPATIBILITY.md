# API compatibility

The production Control Room (`control-room/`) does not call the FastAPI
backend at all: it goes straight to Supabase and to its own Vercel functions.
So **no production consumer is affected by any change here.** The consumers of
this API are the new frontend, the repo's scripts and the scheduler.

## Endpoints

| Endpoint | Before | Now | Breaking? |
|---|---|---|---|
| `POST /api/auth/login` | 200 `{access_token, refresh_token, user, member}` | 200 `{ok, user, member, role}` + two `Set-Cookie` | **Yes**, for a consumer that read `access_token`. Only the new frontend did, and it was changed with it. |
| `POST /api/auth/refresh` | — | new | No |
| `POST /api/auth/logout` | 200 | 200, revokes and clears cookies | No |
| `POST /api/auth/reset` | 200, raised on a Supabase error | always 200 `{ok:true}` | No |
| `POST /api/auth/set-password` | 200 `{ok, email}` | 200 `{ok, email, member}` + cookies | No (additive) |
| `GET /api/auth/me` | 200 `{email, id, member}` | 200 `{ok, id, email, member, role, permissions}` | No (additive) |
| `GET /api/data/{collection}` | any valid token | active member | No for a member; a non-member now gets 403, which was the bug |
| `PUT/DELETE /api/data/{collection}/{id}` | any valid token | member, owner for decisions | Same |
| `POST /api/data/rpc/merge` | any valid token | member, owner for decisions | Same |
| `GET /api/data/meta/{id}` | `{data: …}` | `{data: …}`, `{}` when absent | No |
| `POST /api/nudge` | any valid token | active member | No for a member |
| `POST /api/reply` | any valid token, any collection | member, content collections only | No for the intended use |
| `GET/POST /api/admin/*` | owner | owner | No |
| `POST /api/admin/members/{email}/role` | — | new | No |
| `POST /api/ig?action=start\|upconnect` | owner-ish | owner, provider-aware | No |
| `POST /api/ig?action=upcheck` | owner | owner | No |
| `POST /api/ig?action=publish` | **no approval check** | the approval gate | Yes, and deliberately: an unapproved publish now fails with 409 |
| `POST /api/ig?action=due` | did not exist | scheduler only | No |
| `GET /api/ig?action=callback` | returned JSON | 302 back to the app | No consumer but Meta's browser redirect |
| `POST /api/ig/{connect,status,insights,publish,due}` | — | new, same handlers | No |
| `GET /health` | `{ok}` | `{ok, version, missing_config}` | No (additive) |

## Authentication

* `Authorization: Bearer <supabase access token>` works on every protected
  endpoint, exactly as before. Scripts and agents need no change.
  (`backend/tests/test_compatibility.py`)
* The browser now uses cookies. Both go through the same verification and the
  same membership and permission checks.

## Data shapes

Unchanged: a collection is still `[{id, …data}]`, a meta document is still
`{"data": {...}}`, and `rpc/merge` still merges shallowly through `doc_merge`.
(`backend/tests/test_compatibility.py`)

## Environment variables

| Variable | Change |
|---|---|
| `SUPABASE_ANON_KEY` | Now used (sign-in, refresh, recovery). It was already in `backend/.env`. |
| `SUPABASE_JWT_SECRET` | New, optional. Only for a legacy HS256 project. |
| `CRON_SECRET` | Now used by the backend too. Same value as Vercel's, so the existing scheduler works against either. |
| `META_CONFIG_ID` | Now used by the backend (Unified Login), as `api/ig.js` already does. |
| `UPLOAD_POST_API_KEY` | Now used by the backend. |
| `REQUIRE_PUBLISH_CLAIM`, `PUBLISH_CLAIM_TTL_SECONDS` | New, defaults are right. |
| `COOKIE_SECURE`, `COOKIE_SAMESITE`, `COOKIE_DOMAIN`, `ACCESS_COOKIE_MAX_AGE`, `REFRESH_COOKIE_MAX_AGE`, `ENVIRONMENT` | New, optional. |
| `NEXT_PUBLIC_BACKEND_URL` | No longer read. Replaced by the server-side `BACKEND_URL` and the same-origin proxy. |
