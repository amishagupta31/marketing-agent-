# Baseline test report (Phase 0)

Run 17 Dec 2026 against `main` @ `6b22082` and the live deployment. Every check below was read-only: no data was written, no agent was woken, no credits were spent.

## 1. Checks run today

| # | Check | Method | Result |
|---|---|---|---|
| B01 | Function code parses | `node --check` on `api/reply.js`, `api/nudge.js`, `api/ig.js`, `cr-shim.js` | Pass |
| B02 | Page script parses | Inline `<script>` blocks of `index.html` extracted, `node --check` | Pass |
| B03 | `index.html` equals `new.html` | `cmp` | Pass (identical) |
| B04 | Python scripts compile | `py_compile` on `cr.py`, `apply_inbox.py`, `import_export.py` | Pass |
| B05 | Site pages | HTTP GET `/`, `/new`, `/old` | 200, 200, **404** (`/old` documented but missing) |
| B06 | Media and shim served | HTTP GET `/m/logo.png`, `/cr-shim.js` | 200, 200 |
| B07 | Functions deployed | HTTP GET `/api/reply`, `/api/nudge`, `/api/ig` | 405 each (expected for GET) |
| B08 | Database row counts | REST select of `docs.collection` with secret key | 321 rows; per collection in CURRENT_ARCHITECTURE.md |
| B09 | Export snapshot vs live | Compare `data/export` counts with B08 | posts 118 = 118; ideas 64 vs 67, tasks 61 vs 64, reports 32 vs 35 (live is newer) |
| B10 | Deployed RLS policies | `pg_policies` | Match `supabase/schema.sql` (4 on docs, 1 on members, 1 on storage) |
| B11 | Deployed triggers and functions | `information_schema.triggers`, `pg_proc` | `only_members_signup`, `kick_watcher`; 6 public functions as in repo |
| B12 | Vault secret for instant trigger | `vault.secrets` names | **None** (trigger inactive) |
| B13 | Instagram token table access | REST select with secret key | **Denied (42501)**: service_role lacks privileges |
| B14 | Storage | Bucket list, object list | `attachments` public, 0 objects |
| B15 | Members and Auth users | Counts | 1 member (owner), 1 confirmed Auth user |
| B16 | Secret scan | Pattern scan of tracked files and history | No secret values found |

## 2. Earlier evidence (not re-run today)

| Source | Scope | Result |
|---|---|---|
| Offline browser test (Playwright), 16 Dec 2026, branch `fix/needs-input-status` | 15 checks: page load offline, stuck posts, "needs input" state, Inbox card, chat answer, change request, no live network calls, no JS errors | 15/15 pass. Applies to the fix branch, not `main`. |
| `docs/platform/test-report-2026-11-25.md` (repo) | 19 API scenarios with fakes, screens at 390 px and 1366 px | Reported pass on 25 Nov; not reproducible now (test harness file `scripts/test/data.json` missing, Mac path hard-coded) |

## 3. Not tested and why

| Area | Reason |
|---|---|
| Login, sign-up guard, password reset | Would need a live login or a new Auth user; no staging project |
| Writes (approve, change request, chat, ideas, tasks) | Would change production data and wake agents |
| `/api/reply`, `/api/nudge`, `/api/ig` behaviour | A probe of production APIs was not run; env vars not visible |
| Agents and inbox workflow runs | No access to the client repo's Actions |
| Realtime | Needs two live sessions |
| Media rendering and voice | Mac-only tools; Kokoro blocked on the audit PC |

## 4. Manual verification procedure (until automated tests exist)

Run on staging once it exists (PHASE 1). Never on production without the owner's agreement.

1. Sign in as owner; sign in as a team member; try a non-member email (must be refused).
2. Open a `ready` post: preview, chat, cover and history tabs render; download works.
3. Team member: try Approve (must fail with "no permission"). Owner: Approve; confirm `approvals/<id>` = `{decision: "yes", version: <current>}`.
4. Request changes with a note; confirm status `changes`, `changeNote` saved, and one watcher run is queued.
5. Send a chat message; confirm exactly one Claude reply and `threadPending` cleared or kept as expected.
6. Add an idea, a task; tick the task; confirm persistence after reload and on a second device (Realtime).
7. Switch business GoMax / Mehshafa; confirm lists change.
8. Upload a feedback photo; confirm it shows and its URL works.
9. Push a sample `data/inbox/*.json`; confirm it is applied and moved to `applied/`.
10. `cr.py list posts`, `cr.py waiting --agent watcher` return without error.

## 5. Regression suite to build in PHASE 1

- Offline UI suite (exists locally as `serve_local.py --mock` + Playwright; to be committed in a portable form).
- RLS suite on staging: owner vs team vs non-member, for each collection and the RPC.
- Function tests for `/api/reply`, `/api/nudge`, `/api/ig` with mocked providers.
- Media path check: every `media/...` path in `posts` resolves.
