# User Onboarding Test Plan

**Date:** 2026-12-17  
**Status:** Design — tests cannot run until Phase 1 staging is complete and USER_DATA_MIGRATION_PLAN.md steps are executed on staging  
**Environment:** Staging only. Never run destructive or write tests against production.

---

## 1. Prerequisites

- Phase 1 staging validated (`validate_staging.py` and `auth_test.py` all passing)
- Migration steps M-01 through M-09 executed on staging
- `STAGING_SUPABASE_ACCESS_TOKEN` set in `.env.local`
- `STAGING_TEST_OWNER_PASSWORD` and `STAGING_TEST_TEAM_PASSWORD` set by `auth_test.py --setup`
- Staging allow-list includes `http://localhost:8081/**`

---

## 2. Test Cases

### T-01: Unauthorised users cannot register

**Category:** Security  
**Method:** REST `POST /auth/v1/signup` with an email not in `invitations`  
**Expected:** HTTP 400 / 422; error message contains "No valid invitation"  
**Covers prompt requirement:** 1

```
POST https://<staging>.supabase.co/auth/v1/signup
{ "email": "attacker@external.com", "password": "P@ssw0rd1234" }
→ 4xx; body contains exception message
→ No row in auth.users for attacker@external.com
```

### T-02: Admin can invite a user

**Category:** Functional  
**Method:** Admin API `POST /api/admin/invite` with owner JWT  
**Expected:** HTTP 200; row in `invitations` table with correct workspace_id, role, email, and future `expires_at`  
**Covers prompt requirement:** 2

### T-03: Invited user completes account setup

**Category:** Functional  
**Method:** Follow invite token link; set password; log in  
**Expected:** Auth account created; `invitations.accepted_at` set; `workspace_members` row present with correct role  
**Covers prompt requirement:** 3

### T-04: Email confirmation is enforced

**Category:** Security  
**Method:** Create user via invite; attempt login before confirming email  
**Expected:** Login fails with "Email not confirmed" (or equivalent); access denied  
**Covers prompt requirement:** 4

```
POST /auth/v1/token?grant_type=password { "email": "new@example.com", "password": "..." }
→ 400 { "error": "email_not_confirmed" } (or equivalent)
```

### T-05: Wrong credentials are rejected

**Category:** Security  
**Method:** `POST /auth/v1/token?grant_type=password` with correct email, wrong password  
**Expected:** HTTP 400; no access token returned  
**Covers prompt requirement:** 5  
*(Already covered in `auth_test.py` — extend to multi-workspace accounts)*

### T-06: User can access only their assigned workspace

**Category:** Isolation  
**Method:** Create two workspaces and two users, one per workspace. User A reads docs from workspace B via REST.  
**Expected:** HTTP 401 or 403; empty result; no cross-workspace data returned  
**Covers prompt requirement:** 6

```
-- Setup: workspace A has docs [id="a1"]; workspace B has docs [id="b1"]
-- User A JWT (workspace A member):
GET /rest/v1/docs?id=eq.b1
→ 200 [] (RLS filters it) OR 401/403
```

### T-07: Team members cannot perform owner-only actions

**Category:** Authorization  
**Method:** Team JWT attempts to write `approvals`, update `meta/goal`, approve a post  
**Expected:** Blocked at RLS; HTTP 401/403 or 0 rows affected  
**Covers prompt requirement:** 7  
*(Already covered in `auth_test.py` — extend to workspace_members roles)*

### T-08: Users cannot access Instagram tokens without permission

**Category:** Security  
**Method:** Any non-service-role JWT reads `ig_connections`  
**Expected:** HTTP 401/403; no token values returned  
**Covers prompt requirement:** 8  
*(Already covered in `auth_test.py`)*

### T-09: Users cannot promote themselves to admin

**Category:** Security  
**Method:** Team member JWT calls `/api/admin/users/:own_id/role` with body `{ "role": "platform_admin" }`  
**Expected:** HTTP 403; role unchanged in `workspace_members`  
**Covers prompt requirement:** 9

```
-- Pre: team member's role = 'team_member'
PATCH /api/admin/users/<own_id>/role { "role": "platform_admin" }  (with team member JWT)
→ 403
-- Post: SELECT role FROM workspace_members WHERE user_id = <own_id>
→ still 'team_member'
```

### T-10: Suspended users cannot access protected resources

**Category:** Security  
**Method:** Set `workspace_members.suspended_at = now()` for a known user; attempt login or REST read  
**Expected:** REST reads return 401/403; RLS denies access  
**Covers prompt requirement:** 10

```
-- Via admin API:
POST /api/admin/users/<uid>/suspend
-- Existing session: GET /rest/v1/docs?select=id&limit=1 (using old access token)
→ 401 or 403 (is_member() returns false)
-- Fresh login attempt:
POST /auth/v1/token?grant_type=password { "email": "...", "password": "..." }
→ depends on whether Supabase blocks login (session revocation required; see notes)
```

**Note:** Supabase does not synchronously revoke existing JWTs. The suspended_at flag blocks RLS immediately but an existing access token (up to 1 hour) may still authenticate. To force immediate revocation, the suspend endpoint must call `POST /auth/v1/admin/users/{uid}/logout` server-side.

### T-11: Removing membership revokes workspace access

**Category:** Security  
**Method:** Remove `workspace_members` row; attempt REST read with existing JWT  
**Expected:** `is_member()` returns false → 401/403  
**Covers prompt requirement:** 11

### T-12: Existing GoMax workflows remain functional

**Category:** Regression  
**Method:** Run all existing `auth_test.py` checks after migration  
**Expected:** All existing checks pass with 0 regressions  
**Covers prompt requirement:** 12

Sub-checks:
- Owner can approve a post
- Team can request changes
- `kick_watcher` trigger is disabled on staging
- `doc_merge` works for team members (non-protected collections)
- `meta/goal` write is still owner-only
- `ig_connections` still inaccessible to team
- Login/logout round-trip for both existing test accounts

---

## 3. Test Data Requirements

| Item | Value |
|---|---|
| Staging workspace A | `gomax` (backfilled from production) |
| Staging workspace B | `mehshafa` (created during migration) |
| Test user: workspace A owner | `staging-owner@example.com` (existing from `auth_test.py --setup`) |
| Test user: workspace A team | `staging-team@example.com` (existing) |
| Test user: workspace B only | `staging-b-team@example.com` (created during this test plan) |
| Test user: uninvited | `staging-stranger@example.com` (never in invitations) |
| Test user: suspended | `staging-suspended@example.com` (created then suspended) |

All test accounts use `@example.com` — no real emails sent.

---

## 4. Cleanup

Every test that writes data must delete it at the end of the test run:
- `invitations` rows inserted by T-02/T-03
- `workspace_members` rows for test users B, suspended
- `auth.users` rows for test users B, suspended (via Admin API DELETE)
- Any `docs` rows inserted by cross-workspace tests

Cleanup runs even if tests fail (try/finally pattern in the test script).

---

## 5. Execution Order

```
1. verify Phase 1 staging still healthy (validate_staging.py)
2. execute USER_DATA_MIGRATION_PLAN steps M-01 to M-09 on staging
3. run auth_test.py (existing — regression baseline)
4. run user_onboarding_test.py --target <staging_ref> (this plan, to be scripted)
5. record all results in STAGING_ENVIRONMENT.md and PHASE_COMPLETION.md
6. present results for approval before any production changes
```

---

## 6. Pass / Fail Criteria

A test run passes when:
- T-01 through T-12 all exit without failure
- Zero regressions in `auth_test.py`
- Zero rows leaked across workspace boundaries
- Cleanup leaves staging in the same state as before the test run

Any failure stops the run and must be reported before proceeding.

---

## 7. Additional Security Tests (from safety review)

These tests cover the critical and high issues found in the safety review. Static/isolated tests are marked [STATIC]; staging-required tests are marked [STAGING].

### T-13: Two simultaneous invitation consumptions are blocked [STATIC + STAGING]

**Category:** Concurrency / Security  
**Static verification:** The `only_invited_signup()` trigger uses `UPDATE ... RETURNING` which acquires an exclusive row lock. Postgres serialises concurrent transactions that UPDATE the same row. If two signups for the same email arrive simultaneously:
- Transaction A gets the lock and sets `accepted_at = now()`
- Transaction B blocks until A commits; it then finds no matching row (accepted_at is set) and raises the exception
- Result: exactly one auth.users row is created, invitation accepted once

**Staging test:** Requires two concurrent HTTP calls to `/auth/v1/signup` (not implementable without async coordination). Document as "verified by SQL logic analysis; full concurrent test requires load-testing tooling."

**Test script verification:** `invitation_test.py` check `T-13` verifies the trigger function body contains `UPDATE ... RETURNING` and not `SELECT ... then UPDATE`.

### T-14: Duplicate active invitation is prevented at database level [STAGING]

**Category:** Data integrity  
**Method:** Insert two active invitations for the same workspace+email  
**Expected:** Second INSERT raises unique constraint violation  
```sql
-- First invitation (succeeds)
insert into invitations (workspace_id, email, role) values ('gomax', 'test@example.com', 'team_member');
-- Second invitation (must fail)
insert into invitations (workspace_id, email, role) values ('gomax', 'test@example.com', 'team_member');
-- Expected: ERROR: duplicate key value violates unique constraint "invitations_pending_email_ws"
```

### T-15: Expired invitation is rejected [STAGING]

**Category:** Security  
**Method:** Create an invitation with `expires_at` in the past; attempt signup  
**Expected:** Trigger raises exception "No valid invitation found"  
```sql
insert into invitations (workspace_id, email, role, expires_at)
  values ('gomax', 'expired@example.com', 'team_member', now() - interval '1 day');
-- Signup attempt for expired@example.com
-- Expected: 4xx; auth.users row NOT created
```

### T-16: Invitation email mismatch is rejected [STAGING]

**Category:** Security  
**Method:** Create invitation for `a@example.com`; attempt signup as `b@example.com`  
**Expected:** Trigger raises exception; `b@example.com` cannot create an account  
**Note:** Also covers case-sensitivity — `A@example.com` vs `a@example.com` (the trigger uses `lower()` on both sides; this must pass).

### T-17: Failed membership creation does not leave orphan auth account [STATIC]

**Category:** Reliability  
**Static verification:** `workspace_members` INSERT is inside the same trigger body as the `invitations` UPDATE. Both run within the `auth.users` INSERT transaction. If the `workspace_members` INSERT fails (e.g., FK violation, role check failure), the entire transaction rolls back — no auth.users row, no consumed invitation.

This is guaranteed by Postgres transaction semantics. No test execution required; verified by code inspection of the trigger.

### T-18: Suspended user cannot access docs via legacy members table [STAGING]

**Category:** Security  
**Method:** Set `workspace_members.suspended_at = now()` for a user who also has a row in `members`; query docs with their JWT  
**Expected:** `is_member()` returns false; GET `/rest/v1/docs` returns 401/403  
**Verifies:** C-04 fix — the new `is_member()` has no fallback to `members` table

### T-19: Cross-workspace read isolation [STAGING]

**Category:** Isolation  
**Method:** Create user in workspace A. Attempt to read a doc with `workspace_id = 'mehshafa'`  
**Expected:** Row not returned (RLS filters it); HTTP 200 with empty array  
```
-- User A (workspace=gomax) JWT:
GET /rest/v1/docs?collection=eq.businesses&id=eq.mehshafa
→ 200 [] (businesses/mehshafa has workspace_id='mehshafa', filtered by RLS)
```

### T-20: Existing Instagram connection compatibility [STATIC]

**Category:** Integration  
**Static verification:** `ig_connections` currently has 0 rows. The `workspace_id` column is added in M-07 with NOT NULL; since there are no existing rows, no backfill is needed. The only risk is new rows inserted after M-07 without `workspace_id` — mitigated by deploying updated `ig.js` before running M-07.

**Verified:** `ig_connections` row count in backup = 0. FK on `workspace_id` references `workspaces(id)`; both `gomax` and `mehshafa` are seeded in M-02.

### T-21: Incorrect backfill detection query [STATIC]

**Category:** Data integrity  
**Method:** Run these verification queries after M-05 completes on staging:
```sql
-- No nulls
select count(*) from public.docs where workspace_id is null;
-- Expected: 0

-- Count by workspace
select workspace_id, count(*) from public.docs group by workspace_id;
-- Expected: gomax 320, mehshafa 1

-- businesses collection correct
select collection, id, workspace_id from public.docs where collection = 'businesses';
-- Expected: businesses/gomax → gomax, businesses/mehshafa → mehshafa

-- No doc assigned to a non-existent workspace
select d.workspace_id from public.docs d
left join public.workspaces w on w.id = d.workspace_id
where w.id is null;
-- Expected: 0 rows
```
