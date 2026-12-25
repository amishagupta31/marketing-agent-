# Test results

Run 21 Dec 2026 on this working tree. Every suite is offline: no production
call, no credentials, no network, no agent woken, no credit spent.

## Backend — `cd backend && python -m pytest`

```
112 passed in 3.65s
```

| File | Tests | Covers |
|---|---|---|
| `tests/test_auth.py` | 16 | valid login; wrong password; unknown user; no membership; suspended member; expired/invalid access token; successful refresh; revoked refresh token; refresh after the membership is removed; logout with a dead token; `/me` role and permissions; recovery that reveals nothing; invalid and expired link tokens; invitation acceptance; short passwords |
| `tests/test_rbac.py` | 25 | unauthenticated rejected on every protected route; a Supabase login with no `members` row rejected for read and write; removed member; suspended member; everything a `team` member can do today; `team` refused on `approvals`, `aiApprovals`, `fixApprovals` and `meta/goal` through PUT, merge and DELETE; `owner` allowed on the same; other `meta` documents still writable by `team`; credential collections closed to everyone; admin closed to `team`; invite; duplicate invite; invented role; self-escalation; own-row change; role change between existing roles; a role claimed in the body ignored |
| `tests/test_publishing.py` | 23 | approved current version publishes; no approval, refused decision, stale approval, post edited after approval — all rejected with nothing sent; unknown post; wrong account; wrong workspace; archived; team member; unauthenticated; wrong cron secret; empty cron secret; the scheduler publishes only approved due posts; skips posts not yet due; records the machine; duplicate publishing sends once; a live claim blocks a second publisher; a failed publish releases the claim and can be retried; a retry still needs the approval; a missing database lock refuses the publish; unapproved and approved covers |
| `tests/test_instagram.py` | 21 | state round-trip, forged, tampered, expired; owner-only connect; unauthenticated connect; bad account id; provider chooses the path; callback stores the token server-side only; no valid state stores nothing; cancelled; token exchange failure; no shared account; handle picks among several; other accounts untouched; status never returns a token; team member cannot read status; insights without a connection; the `?action=` entry point keeps the same authorization; unknown action; the legacy callback URL |
| `tests/test_security_core.py` | 16 | unsigned token; wrong key; correct key; expired; `alg: none`; rubbish rejected without a network call; the identity never prints its token; constant-time comparison incl. empties; the two roles are the only roles; `team` abilities; `owner` ⊇ `team`; unknown role gets nothing; the three decision collections; only `meta/goal` among meta documents |
| `tests/test_compatibility.py` | 11 | Bearer header still authenticates and carries the same role limits; the cookie wins over a stale header; collection and meta shapes unchanged; merge keeps the rest of the document; `/health` leaks nothing; nudge; reply cannot write an approval; reply on a content document |

## Repository static suite — `python tests/static/check_static.py`

```
69/69 passed
```

Includes the pre-existing 28 checks (`index.html` = `new.html`, the Vercel
functions and the page script parse, the export JSON parses, every media file
an active post points to exists, no secret committed) plus, added here: every
`backend/**/*.py` compiles, the two existing roles are still the only roles,
the owner-only collections still match `schema.sql`, and both migration files
exist.

## Frontend

```
npx tsc --noEmit     clean
npm run build        ✓ compiled, 4/4 static pages, / = 119 kB first load
```

## Not run here, and why

| Suite | Why |
|---|---|
| `tests/ui/test_baseline.py` | Drives the **legacy** page with Playwright. It is unaffected by this work (that page was not changed) and needs a Chromium install. Run it before any deploy that touches `control-room/`. |
| `tests/restore/run_restore_test.py` | Needs a backup folder and PGlite. Unrelated to this work. |
| `tests/staging/auth_test.py`, `tests/staging/invitation_test.py` | Need a staging Supabase project, which does not exist yet (`docs/migration/PHASE_1_STATUS.md`, task 6). **These are the tests that prove the new flow against real Supabase Auth and real RLS, and they are the gate before cutover.** |
| An end-to-end publish | Would post to Instagram. Only with the owner's approval, on one real post, at cutover. |
