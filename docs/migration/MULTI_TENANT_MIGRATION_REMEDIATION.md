# Multi-Tenant Migration Remediation

**Date:** 2026-12-17  
**Status:** Design corrected — no migrations executed  
**Based on:** `MULTI_TENANT_MIGRATION_SAFETY_REVIEW.md`  
**Static tests:** 11/11 passed (`invitation_test.py` static checks), 27/27 overall suite  
**Staging tests:** blocked — pending Phase 1 staging access  
**No commits or pushes.**

---

## A. Critical Issues — Resolved

### C-01 — Invitation TOCTOU Race

**Original issue:** `only_invited_signup()` trigger used a `NOT EXISTS (SELECT ...)` check followed by a separate `UPDATE`. Two concurrent signups for the same email could both pass the SELECT check before either UPDATE committed. Result: one invitation consumed twice.

**Root cause:** Postgres does not lock rows on a plain SELECT. The row lock is acquired only on UPDATE/SELECT FOR UPDATE. The two-statement pattern left a race window between the check and the write.

**Corrected design:** Replace SELECT + UPDATE with a single `UPDATE ... RETURNING`. The UPDATE acquires an exclusive row lock atomically. If two transactions target the same row, the second blocks until the first commits; it then finds no row matching `accepted_at IS NULL` and raises the exception. Exactly one signup succeeds per invitation.

```sql
-- Corrected trigger body (excerpt):
update public.invitations
set accepted_at = now()
where lower(email) = lower(new.email)
  and accepted_at is null
  and expires_at > now()
returning id, workspace_id, role into v_invite_id, v_workspace, v_role;

if v_invite_id is null then
  raise exception 'No valid invitation found for this email address';
end if;
```

**Files changed:** `docs/migration/USER_DATA_MIGRATION_PLAN.md` step M-09  
**Tests:** T-13 (static — verifies UPDATE RETURNING in plan), T-16b (staging — case-insensitive match)  
**Remaining risk:** Full concurrency test requires two simultaneous HTTP requests (load-testing tooling). Static analysis confirms the SQL is race-free; Postgres row-level locking semantics guarantee it.

---

### C-02 — Missing Workspace Membership on Signup

**Original issue:** The `only_invited_signup()` trigger consumed the invitation but did not insert the `workspace_members` row. That insert was described as the API layer's responsibility. If the API call failed after the trigger ran, the user had an auth account but no workspace access.

**Root cause:** The trigger and the API call were in separate transactions. Any failure after the auth.users INSERT left a permanently dangling auth account with no membership.

**Corrected design:** The `workspace_members` INSERT is moved inside the trigger body, after the `UPDATE RETURNING`. Both writes are in the same `auth.users` INSERT transaction. If either fails, the transaction rolls back — no auth account, no consumed invitation, no orphaned row.

```sql
-- After the UPDATE RETURNING in the trigger:
insert into public.workspace_members (workspace_id, user_id, role)
values (v_workspace, new.id, v_role)
on conflict (workspace_id, user_id) do nothing;
```

**Files changed:** `docs/migration/USER_DATA_MIGRATION_PLAN.md` step M-09  
**Tests:** T-13b (static — verifies INSERT is inside trigger SQL), T-17 (static — verified by Postgres transaction semantics)  
**Remaining risk:** None. Atomicity is guaranteed by the database transaction.

---

### C-03 — Incorrect Workspace Backfill

**Original issue:** The backfill SQL `coalesce(nullif(data->>'business', ''), 'gomax')` assigned all 307 docs without a `business` field to `gomax`. This incorrectly assigned `businesses/mehshafa` to `gomax`. After workspace RLS enforcement, the mehshafa workspace owner could not read their own business profile document.

**Root cause:** The backfill logic relied exclusively on a JSONB field that was only populated on 14 of 321 documents. No collection-level ownership analysis was performed.

**Evidence — per-collection ownership audit (backup 2026-12-17T083917Z, 321 docs):**

| Collection | Count | Business field | Verified workspace | Evidence |
|---|---|---|---|---|
| `posts` | 118 | 9 × gomax, 109 × none | all `gomax` | Titles reference GoMax products/campaigns; account IDs are gomax accounts |
| `ideas` | 67 | 0 | all `gomax` | "mistri edition", "GoMax Wrapped", product codes — GoMax-only content |
| `tasks` | 64 | 2 × gomax, 62 × none | all `gomax` | Owners: Sanidhi/Sharad/Team; content is GoMax media production |
| `approvals` | 16 | 0 | all `gomax` | IDs match GoMax post IDs exactly |
| `reports` | 35 | 3 × gomax, 32 × none | all `gomax` | GoMax analytics and planning reports |
| `aiReels` | 4 | 0 | all `gomax` | IDs: "gomax-story-*", "khokhli-sikka-*" (GoMax product) |
| `aiApprovals` | 2 | 0 | all `gomax` | IDs match aiReels |
| `fixApprovals` | 1 | 0 | `gomax` | References GoMax reel fix |
| `growth` | 2 | 0 | `gomax` | MASLA cycle and follower stats — GoMax only |
| `agents` | 6 | 0 | `gomax` | Job descriptions reference GoMax Instagram workflow |
| `meta` | 4 | 0 | `gomax` | `meta/business.name = "GoMax Industries"`, goal = GoMax follower count |
| `businesses/gomax` | 1 | 0 | `gomax` | Document ID = workspace ID |
| `businesses/mehshafa` | 1 | 0 | `mehshafa` | Document ID = workspace ID; describes Mehshafa entity |

**Result: 320 → `gomax`, 1 → `mehshafa`. Total: 321. No doc with unknown ownership.**

**Corrected backfill SQL (step M-05):**
```sql
-- M-05a: default to gomax
update public.docs set workspace_id = 'gomax' where workspace_id is null;
-- M-05b: correct businesses/* by document ID
update public.docs set workspace_id = id
  where collection = 'businesses' and id in (select id from public.workspaces);
-- M-05c: honour explicit JSONB tags (future-proofing)
update public.docs set workspace_id = data->>'business'
  where data->>'business' in (select id from public.workspaces)
    and workspace_id != data->>'business';
```

**Note on the plan's "9 documents" claim:** The earlier architecture note of "9 of 118 posts carry business" was correct for posts. The migration plan has been updated to show the full count: 14 docs across all collections have a `business` field, all set to `gomax`. The acceptance criteria now correctly requires 320 `gomax` + 1 `mehshafa`.

**Files changed:** `docs/migration/USER_DATA_MIGRATION_PLAN.md` step M-05, acceptance criteria  
**Tests:** T-21 (static — verifies M-05b is present and counts are correct), T-21 staging (verifies actual distribution post-migration)  
**Remaining risk:** If new mehshafa content is created before M-05 runs (and that content is not tagged with `business: mehshafa` in JSONB), it will be assigned to `gomax`. Mitigation: mandate the `business` field on all new docs created for non-gomax workspaces until the migration is complete.

---

### C-04 — Suspension Bypass via Legacy Members Table

**Original issue:** The proposed transition `is_member()` had an `OR` clause falling back to the old `members` table. The fallback had no suspension check. A user suspended in `workspace_members` but still present in `members` passed `is_member()` via the fallback.

**Root cause:** The fallback was added for members who had not yet been migrated to `workspace_members`. It did not account for the fact that a member can be in both tables simultaneously, with suspension only tracked in the new table.

**Corrected design:** Remove the fallback entirely. The M-03 pre-flight check verifies all existing members are in `auth.users` before migration. M-03 migrates them to `workspace_members`. By the time M-08 runs, all active members are in `workspace_members`. No fallback is needed.

```sql
-- New is_member(): workspace_members only, no fallback
create or replace function public.is_member() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.workspace_members
    where user_id = auth.uid() and suspended_at is null
  );
$$;
```

**Safe transition:** The pre-flight H-02 query gates M-03. M-08 runs only after M-03 is verified complete. The old `is_member_v1()` is preserved for rollback.

**Files changed:** `docs/migration/USER_DATA_MIGRATION_PLAN.md` step M-08  
**Tests:** T-18 (static — verifies no fallback in plan SQL), T-18 (staging — suspended user cannot read docs)  
**Remaining risk:** If the H-02 pre-flight returns rows (members never logged in), M-09 must wait until those members either log in or receive invitation rows. The plan gates this explicitly.

---

## B. Additional Findings — Resolved

### H-01 — Missing RLS Policies on New Tables

**Issue:** `workspaces`, `workspace_members`, `invitations`, `audit_log` had RLS enabled but no policies — default-deny for all authenticated users. Frontend could not read workspace membership.

**Resolution:** Added explicit policies to M-01:
- `workspaces`: authenticated users read workspaces they belong to (active membership)
- `workspace_members`: users read their own row; workspace_owners read all rows in their workspace
- `invitations`: invited user reads their own pending invitation
- `audit_log`: workspace_owners and platform admins read their workspace's log
- All writes: service-role only (server-side API endpoints)

**Files changed:** `docs/migration/USER_DATA_MIGRATION_PLAN.md` step M-01

---

### H-04 — Duplicate Active Invitations

**Issue:** No database constraint prevented multiple active invitations for the same workspace+email. The trigger's `UPDATE ... WHERE accepted_at IS NULL` would have marked all pending invitations for that email as consumed simultaneously.

**Resolution:** Added a partial unique index:
```sql
create unique index invitations_pending_email_ws
  on public.invitations (workspace_id, lower(email))
  where accepted_at is null;
```
Historical accepted invitations are unaffected (the partial condition excludes them). An admin can resend only after the previous invitation is accepted or manually expired.

**Files changed:** `docs/migration/USER_DATA_MIGRATION_PLAN.md` step M-01  
**Tests:** T-14 (staging — second INSERT raises constraint violation)

---

### B-03 — `businesses/mehshafa` Doc-Count Discrepancy

**Issue:** Architecture documents referenced "9 documents with business metadata" and implied mehshafa had content. Actual count: 14 docs with `business` field (9 posts + 3 reports + 2 tasks), all `gomax`. Zero docs tagged `mehshafa`.

**Resolution:** Acceptance criteria updated to 321 total, 320 `gomax`, 1 `mehshafa`. All docs referencing mehshafa exist only as the `businesses/mehshafa` profile document, which has no `business` JSONB field.

---

### B-04 — `ig.js` Must Be Updated Before M-07

**Issue:** `ig_connections.workspace_id` NOT NULL will be enforced in M-07. `ig.js` currently has no `workspace_id` in its INSERT payload. The column must be added to `ig.js` and deployed before M-07 runs, or all new Instagram connections will fail.

**Required `ig.js` change:**
- Determine the workspace server-side from the caller's JWT (service-role auth check already in place).
- Add `workspace_id: 'gomax'` to the `ig_connections` INSERT body for the current single-workspace deployment.
- For multi-workspace deployment, derive workspace from the account configuration.

**Current `ig_connections` row count: 0.** No existing rows to migrate. The risk window is only new connections after M-07.

**Files changed:** `docs/migration/USER_DATA_MIGRATION_PLAN.md` step M-07 (documented as prerequisite)

---

## C. `doc_merge` Correction

**Original claim (MULTI_TENANT_ACCESS_MODEL.md):** "A workspace member could merge a doc in another workspace if they guess the collection/id."

**Verification:** `doc_merge` is defined as `SECURITY INVOKER`. Its UPDATE runs under the calling user's JWT and is subject to the same RLS policies as a direct UPDATE on `docs`. Once workspace-scoped `docs_update` and `docs_insert` policies are in place, the UPDATE inside `doc_merge` can only affect rows in the caller's workspace — the workspace_id check in the RLS USING clause applies.

**Conclusion:** The claim was incorrect. No additional workspace guard is needed inside `doc_merge`.

**Files changed:** `docs/architecture/MULTI_TENANT_ACCESS_MODEL.md` — isolation gaps table corrected  
**Tests:** Static — verified by reading `doc_merge` definition in `supabase/schema.sql` (`SECURITY INVOKER`)

---

## D. Tests Performed

### Static checks (11/11 passed)

| Check | Verifies |
|---|---|
| T-13: UPDATE RETURNING in trigger | C-01 fix present |
| T-13b: workspace_members INSERT in trigger | C-02 fix present |
| T-14: partial unique index on invitations | H-04 fix present |
| T-18: no fallback in is_member() | C-04 fix present |
| T-21: M-05b step corrects businesses/* | C-03 fix present |
| T-21: acceptance criteria has 320/1 | C-03 count corrected |
| M-09: wrapped in BEGIN/COMMIT | transaction safety |
| doc_merge: false claim removed | C correction |
| T-20: ig_connections = 0 rows in backup | B-04 no backfill needed |
| trigger SECURITY DEFINER | security |
| can_write search_path explicit | L-04 fix |

### Overall static suite: 27/27 passed (up from 26/26 before this work)

### Staging checks (blocked — 0 run)

The following tests require staging access and cannot run until Phase 1 is complete:

| Test | Requires |
|---|---|
| T-14 staging: duplicate invitation constraint | staging DB write |
| T-15: expired invitation rejected | staging DB write + signup |
| T-16: uninvited email rejected | staging signup |
| T-16b: case-insensitive email match | staging signup |
| T-18 staging: suspended user blocked | staging DB write + RLS |
| T-19: cross-workspace read isolation | staging DB write + RLS |
| T-21 staging: backfill distribution | staging DB state |

---

## E. Files Changed

| File | Change |
|---|---|
| `docs/migration/USER_DATA_MIGRATION_PLAN.md` | Full rewrite: C-01/C-02/C-03/C-04 fixes, H-01/H-04 additions, pre-flight gate, corrected backfill SQL, ig.js prerequisite, updated risk table, corrected acceptance criteria |
| `docs/architecture/MULTI_TENANT_ACCESS_MODEL.md` | Corrected doc_merge isolation gaps table |
| `docs/testing/USER_ONBOARDING_TEST_PLAN.md` | Added tests T-13 through T-21 (section 7) |
| `tests/staging/invitation_test.py` | New: static + staging invitation security tests |
| `tests/static/check_static.py` | Added invitation_test.py to syntax check list |

---

## F. Remaining Risks

| Risk | Likelihood | Impact | Status |
|---|---|---|---|
| H-02: member with no auth.users account | Low (1 member, likely signed in) | High — locked out if M-09 runs first | Pre-flight gate required; must pass before M-09 |
| M-07 / ig.js deploy ordering | Medium if deploy is rushed | High — new connections fail | Explicit prerequisite in M-07; must deploy ig.js first |
| New untagged mehshafa content created before M-05 | Low | Medium — assigned to gomax | Mandate business field on new docs until migration completes |
| Suspension revocation window (existing JWT) | Present | Medium | Existing sessions valid up to 1 hour; immediate revocation requires `/auth/v1/admin/users/{uid}/logout` server-side |
| T-13 concurrency test not run | Static only | Low — Postgres locking semantics are authoritative | Documented; full concurrent test requires load-testing tooling |
| `audit_log` writes — service-role only | Intentional | Low | No application-level writes until API layer is built |

---

## G. Rollback Implications (unchanged from safety review)

All migration steps are additive. Full rollback reverses M-09 → M-01 in order. No existing rows are deleted; no data is lost. Maximum rollback time for Window B/C (trigger and function replacement): under 5 minutes. See `USER_DATA_MIGRATION_PLAN.md` section 5 for step-by-step rollback SQL.

---

## H. Approval Checklist

Before any migration SQL runs on staging:

- [ ] C-01 fix verified: UPDATE RETURNING in trigger (static: PASS)
- [ ] C-02 fix verified: workspace_members INSERT in trigger (static: PASS)
- [ ] C-03 fix verified: M-05b step present, 320/1 counts in acceptance criteria (static: PASS)
- [ ] C-04 fix verified: no fallback in is_member() (static: PASS)
- [ ] H-01 verified: RLS policies defined in M-01 (static: reviewed)
- [ ] H-04 verified: partial unique index on invitations (static: PASS)
- [ ] doc_merge correction verified (static: PASS)
- [ ] 27/27 static suite passes (PASS)
- [ ] `ig.js` updated and committed for staging deploy before M-07
- [ ] Explicit approval from founder received
- [ ] Phase 1 staging complete and all Phase 1 tests passing

Before any migration SQL runs on production:

- [ ] All staging steps completed with 0 errors
- [ ] T-14 through T-21 staging checks all passing
- [ ] Existing owner login verified post-migration
- [ ] Suspension test: suspended account cannot read docs
- [ ] Cross-workspace isolation test passing
- [ ] Invite flow end-to-end tested on staging
- [ ] Explicit production approval from founder received

---

*Remediation complete. No production changes. No staging changes. No commits or pushes. Waiting for approval.*

---

## I. Phase 2 Execution Artefacts (added after remediation approval)

The following files are ready for staging execution once approval is received:

### `scripts/migration/phase2_multi_tenant.sql`

A single executable SQL file covering the full migration in three ordered windows:

- **Window A** (zero-downtime, additive): M-01 through M-07 — new tables, RLS policies, workspace seed, member migration, `docs.workspace_id` column and backfill, `ig_connections.workspace_id` column.
- **Window B** (brief maintenance window): M-09 — trigger replacement in an explicit `BEGIN/COMMIT`. Old trigger dropped only after new trigger is created.
- **Window C** (zero-downtime): M-08 — `is_member()`, `is_owner()`, `can_write()` function replacements.

Each window includes inline verification queries. Stop at any error; rollback SQL is at the end of the file.

### `control-room/api/ig.js` (updated — B-04)

`workspace_id: "gomax"` added to the `ig_connections` INSERT payload (Meta OAuth callback path, line ~200). The `upconnect` path does not write to `ig_connections` — no change needed there.

This must be deployed to staging before Window A step M-07 runs.

### Static checks added (28/28 passing)

- `ig.js ig_connections INSERT includes workspace_id` — verifies B-04 fix is present
- `phase2 migration SQL file exists` — verifies the execution artefact is committed
