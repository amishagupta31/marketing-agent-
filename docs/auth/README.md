# Authentication and authorization

| Document | What it answers |
|---|---|
| [AUTH_ARCHITECTURE_AUDIT.md](AUTH_ARCHITECTURE_AUDIT.md) | What existed, which app is in production, which roles exist, which implementations were duplicated, what was broken. |
| [RBAC.md](RBAC.md) | The roles — unchanged — the permissions, the pipeline, and the proof that nothing was renamed or re-mapped. |
| [SECURITY_FIXES.md](SECURITY_FIXES.md) | Each finding, the fix, and the test that holds it. |
| [PUBLISHING_GATE.md](PUBLISHING_GATE.md) | The one approval gate and the atomic claim. |
| [SESSION_MANAGEMENT.md](SESSION_MANAGEMENT.md) | Cookies, refresh, revocation, token verification. |
| [INSTAGRAM_MIGRATION_REPORT.md](INSTAGRAM_MIGRATION_REPORT.md) | Both providers, what the backend does now, and the order for retiring Upload-Post. |
| [CHANGE_INVENTORY.md](CHANGE_INVENTORY.md) | Every file added and changed. Nothing deleted. |
| [REMOVAL_CANDIDATES.md](REMOVAL_CANDIDATES.md) | What may be removed later, and what has to be true first. |
| [API_COMPATIBILITY.md](API_COMPATIBILITY.md) | Endpoint by endpoint, what changed and who it affects. |
| [TEST_RESULTS.md](TEST_RESULTS.md) | What was run, what passed, what was not run and why. |
| [DEPLOYMENT_AND_ROLLBACK.md](DEPLOYMENT_AND_ROLLBACK.md) | The checklist, and how to undo each step. |
| [PRODUCTION_DATA_AUDIT.md](PRODUCTION_DATA_AUDIT.md) | Read-only audit of live production against the 17 Dec backup: what is verified intact, two discrepancies, migrations still required. |

## In one paragraph

The GoMax Control Room has one identity provider (Supabase Auth) and two
roles (`owner`, `team`), and both are unchanged. The new backend now resolves
every caller's identity cryptographically, reads their membership and role
from `public.members` on the server, and applies the same rule its
service-role key would otherwise bypass — which is the authorization gap it
had. Publishing goes through a single approval gate that checks the exact
approved version and takes an atomic claim, for the owner and the scheduler
alike. The browser holds no token: the session is HttpOnly cookies, refreshed
by the backend. Nothing was deleted, and the live Control Room is untouched.
