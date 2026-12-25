# Session management

## What changed

| | Before | Now |
|---|---|---|
| Access token | `localStorage["cr_token"]`, readable by any script on the page | HttpOnly cookie `cr_at` |
| Refresh token | returned by `/api/auth/login`, then **discarded** by the frontend | HttpOnly cookie `cr_rt`, used by `/api/auth/refresh` |
| Session length | one hour, then a silent dead end | rolls; refreshed on 401, every 45 minutes, and when the tab is shown |
| Logout | cleared localStorage; the token stayed valid at Supabase | revoked at Supabase, both cookies cleared |
| Expired session | requests failed with no recovery | refreshed once and replayed; if that fails the app returns to the sign-in screen |
| Who knows the session | three components, each with their own copy | one `AuthProvider`, which the store mirrors |

## How the cookies can be first-party

`frontend/next.config.ts` rewrites `/api/*` to `BACKEND_URL`. The browser only
ever talks to the Control Room's own origin, so `SameSite=Lax` cookies are
sent on every request and no cross-site cookie is needed. `NEXT_PUBLIC_API_BASE`
stays empty in every deployment that uses the proxy.

Cookie flags: `HttpOnly`, `Secure` (off only when `ENVIRONMENT=development`),
`SameSite=Lax`, `Path=/`. Lifetimes follow Supabase: one hour for the access
cookie, thirty days for the refresh cookie.

## Verification

`backend/core/security.py` verifies the access token on every request:

1. Asymmetric project (ES256/RS256): the signature is checked against the
   project's JWKS, cached for 10 minutes. No network call per request.
2. Legacy HS256 project: checked against `SUPABASE_JWT_SECRET` if it is set.
3. Otherwise, and whenever a local check cannot be made: Supabase's own
   `/auth/v1/user`, which is authoritative and also catches revoked sessions.

An unverified payload is never read. `alg: none`, a wrong key, an expired
token and anything that is not a JWT are all rejected, and rubbish is rejected
without a network call.
(`backend/tests/test_security_core.py`)

## Revocation

* Logout calls the Supabase admin sign-out for that token.
* Removing someone from `members` stops them at the next request, and their
  refresh is refused, so the session cannot be renewed.
* To cut an active session immediately, sign the user out through the Supabase
  admin API; the access cookie then fails verification at step 3.

## The Authorization header still works

Scripts, the agents and any existing consumer can keep sending
`Authorization: Bearer <token>`. It goes through exactly the same verification
and the same membership and permission checks as the cookie.
(`backend/tests/test_compatibility.py`)
