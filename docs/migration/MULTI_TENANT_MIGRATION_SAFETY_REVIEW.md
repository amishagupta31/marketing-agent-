# Multi-Tenant Migration Safety Review

**Date:** 2026-12-17  
**Reviewer role:** Independent Principal Database Architect / SaaS Security Engineer  
**Method:** Static analysis only. No SQL executed. No production or staging access.  
**Documents reviewed:** `USER_DATA_MIGRATION_PLAN.md`, `MULTI_TENANT_ACCESS_MODEL.md`, `USER_ONBOARDING_ARCHITECTURE.md`, `ROLE_PERMISSION_MATRIX.md`, `USER_ONBOARDING_TEST_PLAN.md`, `supabase/schema.sql`, `supabase/ig_connections.sql`, production backup `dmpyizhgwuogusqoftxr-20261217T083917Z` (321 docs, 1 member)

---

## Summary

The design is architecturally sound. The proposed workspace model, role hierarchy and invite flow are appropriate for the project's size. However, **5 issues require SQL corrections before execution** and **4 design gaps require resolution before staging**. None are blockers to design approval, but all must be fixed before any migration SQL runs.

---

## Critical Findings

### C-01 — TOCTOU race in `only_invited_signup` trigger

**Severity: Critical**  
**File:** `USER_DATA_MIGRATION_PLAN.md` step M-09

The proposed trigger body has a check-then-act pattern:
```sql
if not exists (select 1 from invitations where ... and accepted_at is null ...) then
  raise exception ...;
end if;
update invitations set accepted_at = now() where lower(email) = ...;
```

A SELECT followed by an UPDATE with no row lock allows two concurrent signups with the same email to both pass the `NOT EXISTS` check before either UPDATE executes. The result: two auth.users rows created, one invitation — both accepted, neither blocked.

**Required fix — replace with atomic UPDATE + check:**
```sql
create or replace function public.only_invited_signup()
returns trigger language plpgsql security definer set search_path = public as $$
declare v_id uuid;
begin
  update public.invitations
  set accepted_at = now()
  where lower(email) = lower(new.email)
    and accepted_at is null
    and expires_at > now()
  returning id into v_id;

  if v_id is null then
    raise exception 'No valid invitation found for this email address';
  end if;
  return new;
end $$;
```

The `UPDATE ... RETURNING` acquires an exclusive row lock. If two transactions run concurrently, the second blocks until the first commits; the second then finds `accepted_at` already set and raises the exception. This is atomically correct.

---

### C-02 — Trigger does not insert `workspace_members` row

**Severity: Critical**  
**File:** `USER_DATA_MIGRATION_PLAN.md` step M-09, `USER_ONBOARDING_ARCHITECTURE.md` section 3

The trigger marks the invitation accepted but does not insert the `workspace_members` row. The architecture doc says "auth.users INSERT fires ... workspace_members row inserted" but neither document shows the SQL.

If `workspace_members` insertion is left to the API layer and that call fails (timeout, deploy error), the user has an auth account but zero workspace access. They can log in but see nothing — a silent partial state.

**Required fix — insert workspace_members inside the trigger:**
```sql
-- Inside the trigger, after the UPDATE RETURNING:
insert into public.workspace_members (workspace_id, user_id, role)
select i.workspace_id, new.id, i.role
from public.invitations i
where i.id = v_id
on conflict (workspace_id, user_id) do nothing;
```

Both the invitation acceptance and the membership creation are then in the same `auth.users` INSERT transaction. If anything fails, both roll back — no partial state.

---

### C-03 — Backfill assigns `businesses/mehshafa` to workspace `gomax`

**Severity: Critical (data correctness)**  
**File:** `USER_DATA_MIGRATION_PLAN.md` step M-05

Verified against backup: `businesses/mehshafa` has no `business` field in its JSONB data. The backfill SQL:
```sql
update public.docs set workspace_id = coalesce(nullif(data->>'business', ''), 'gomax')
```
assigns this row to `gomax`. After workspace RLS is enforced, the mehshafa workspace owner would be unable to read their own business profile.

The same applies to any future mehshafa-specific meta, growth or report docs created before the `business` field is mandated.

**Required fix — patch `businesses/X` rows by collection/id, not by JSONB field:**
```sql
-- Step M-05a: backfill by JSONB field (existing logic)
update public.docs
set workspace_id = coalesce(nullif(data->>'business', ''), 'gomax')
where workspace_id is null;

-- Step M-05b: correct the businesses collection by ID
update public.docs
set workspace_id = id          -- id = 'gomax' or 'mehshafa'
where collection = 'businesses' and id in (select id from public.workspaces);

-- Verify
select collection, id, workspace_id from public.docs
where collection = 'businesses';
-- Expected: businesses/gomax -> gomax, businesses/mehshafa -> mehshafa
```

---

### C-04 — Suspension bypass during transition period

**Severity: Critical (security)**  
**File:** `USER_DATA_MIGRATION_PLAN.md` step M-08

The proposed transition `is_member()` function:
```sql
select exists (select 1 from workspace_members where user_id = auth.uid() and suspended_at is null)
  OR exists (select 1 from members where lower(email) = lower(auth.jwt()->>'email'));
```

The `OR` branch on the old `members` table has no suspension check. A user suspended in `workspace_members` can still pass `is_member()` if their email is in the old `members` table. During the entire transition period, suspension is effectively non-functional.

**Required fix — add suspension gate to both branches:**
```sql
create or replace function public.is_member() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.workspace_members
    where user_id = auth.uid() and suspended_at is null
  ) or (
    -- Fallback: old members table, only while workspace_members is incomplete
    -- Suspended flag: check workspace_members explicitly for auth.uid()
    exists (select 1 from public.members where lower(email) = lower(auth.jwt()->>'email'))
    and not exists (
      select 1 from public.workspace_members
      where user_id = auth.uid() and suspended_at is not null
    )
  );
$$;
```

Alternatively — and more cleanly — disable the fallback branch as soon as M-03 completes on staging and all existing members are verified in `workspace_members`. The fallback exists only to cover members not yet migrated; once M-03 is verified, it should be removed.

---

## High-Risk Issues

### H-01 — `workspace_members`, `workspaces`, `invitations` and `audit_log` have no RLS policies

**File:** `USER_DATA_MIGRATION_PLAN.md` step M-01

RLS is enabled on all four new tables but no policies are defined. With RLS enabled and no policies, all authenticated users are denied access (Postgres default-deny). This means:
- The admin frontend cannot query `workspace_members` with a user JWT.
- An invited user cannot check their invitation status.
- `audit_log` writes from application code will fail unless done via service-role key.

The design assumes admin API endpoints will use the service-role key server-side — this is acceptable and correct. But the policies must be explicitly defined and the design must state that ALL access to these tables from application code goes through Vercel API routes using the service-role key, never directly from the browser.

**Required:** add explicit RLS policies or explicitly document service-role-only access as the deliberate architecture for each table.

Minimal required policies for read-only access from frontend (authenticated user reads their own membership):
```sql
create policy workspace_members_self_read on public.workspace_members
  for select to authenticated
  using (user_id = auth.uid());

create policy workspaces_read on public.workspaces
  for select to authenticated
  using (exists (
    select 1 from public.workspace_members wm
    where wm.workspace_id = id and wm.user_id = auth.uid() and wm.suspended_at is null
  ));
```

---

### H-02 — M-03 silently skips members who have never logged in

**File:** `USER_DATA_MIGRATION_PLAN.md` step M-03

The JOIN on `auth.users` silently skips members whose email is in `members` but who have never created an auth.users account. The plan notes this as a risk but says "complete on next login" — but after M-09 replaces the signup trigger, those members can no longer sign up without an invitation. They are locked out permanently.

**Required action before executing M-09:**
1. Run a dry-run query to identify any members in `members` not in `auth.users`.
2. For each such member, either:
   - Insert an invitation row so the new trigger allows their signup, OR
   - Confirm they have an auth account under a different email (then map correctly).

**Dry-run query:**
```sql
select m.email, m.role
from public.members m
left join auth.users u on lower(u.email) = lower(m.email)
where u.id is null;
```

Currently 1 member exists (`gomaxindustries2272@gmail.com`). If they have an auth account (confirmed: they are the owner who has logged in), M-03 is safe. This must be verified on staging before production.

---

### H-03 — Plan states "9 documents with business metadata" — actual count is 14

**File:** `USER_DATA_MIGRATION_PLAN.md` section 1 heading / acceptance criteria

The backup contains 14 docs with a `business` field (9 posts + 3 reports + 2 tasks), all set to `gomax`. Zero docs are tagged `mehshafa`. The migration plan and acceptance criteria say "9" in some places and "321" in others — the correct number for the full docs table is **321**, with **14** carrying a business tag, **all set to gomax**, and **0 set to mehshafa**.

The plan's statement that mehshafa content exists and needs to be segregated is factually incorrect for the current dataset. The backfill correctly assigns all 321 docs to `gomax` after the C-03 fix for `businesses/mehshafa`. The `mehshafa` workspace is created but empty of content docs.

**Required:** update acceptance criteria to match verified numbers: 321 docs, all assigned `gomax` after backfill (except `businesses/mehshafa` → `mehshafa` per C-03 fix).

---

### H-04 — `invitations` table allows duplicate active invitations for same email

**File:** `USER_DATA_MIGRATION_PLAN.md` step M-01

No unique constraint prevents multiple active (un-accepted) invitations for the same email+workspace. The trigger's UPDATE:
```sql
update invitations set accepted_at = now()
where lower(email) = lower(new.email) and accepted_at is null
```
marks ALL pending invitations for that email as accepted when any one is used. If an admin resends (creating a new row without expiring the old one), the first valid token used accepts all of them.

**Required fix:**
```sql
-- Add after the invitations table CREATE:
create unique index invitations_pending_email_ws
  on public.invitations (workspace_id, lower(email))
  where accepted_at is null;
```

This prevents two active invitations for the same workspace+email at the database level, without touching old accepted rows.

---

## Medium-Risk Issues

### M-01 — `doc_merge` isolation claim in design docs is incorrect

**File:** `MULTI_TENANT_ACCESS_MODEL.md` section 6

The access model states: "A workspace member could merge a doc in another workspace if they guess the collection/id."

This is **incorrect**. `doc_merge` is `SECURITY INVOKER` — it runs under the calling user's JWT and is subject to the same RLS policies as a direct UPDATE. When workspace-scoped RLS is in place, the UPDATE inside `doc_merge` can only affect rows in the caller's workspace. No special guard is needed.

**Action:** Correct the documentation. No code change required. Deferring the guard to Phase 3 is appropriate — there is nothing to guard.

---

### M-02 — M-03 hard-codes all existing members into workspace `gomax`

**File:** `USER_DATA_MIGRATION_PLAN.md` step M-03

The backfill assigns every member to `gomax`. This is correct for the current state (1 owner, all GoMax). It would be incorrect if any team members were added specifically for mehshafa. The plan does not document this assumption.

**Required:** add an explicit pre-migration check:
```sql
-- Verify no members exist who should NOT be in gomax
select email, role, name from public.members;
-- Review this list manually before proceeding
```

For the current 1-member state this is trivially safe, but the step must include this gate for future runs.

---

### M-03 — No `NOT NULL` default on `docs.workspace_id` before INSERT policies are updated

**File:** `USER_DATA_MIGRATION_PLAN.md` steps M-04 through M-06

Between M-04 (add nullable column) and M-06 (set NOT NULL), new docs inserted by the application could arrive with `workspace_id = NULL`. The existing RLS insert policy (`can_write(collection, id)`) does not check `workspace_id`. NULL rows would then be excluded from workspace-scoped reads after M-06.

**Required:** either run M-04 through M-06 in a single maintenance window (no live application traffic between them), or update the insert policy in the same step as M-04 to enforce `workspace_id IS NOT NULL`:
```sql
-- During M-04, also update the insert policy:
create policy docs_insert on public.docs for insert to authenticated
  with check (public.can_write(collection, id) and workspace_id is not null);
```

---

### M-04 — `is_member()` is `SECURITY DEFINER` — table grants matter

**File:** `supabase/schema.sql`, `USER_DATA_MIGRATION_PLAN.md` step M-08

`is_member()` is `SECURITY DEFINER` and runs as the function owner. When M-08 extends it to query `workspace_members`, the function owner must have SELECT on `workspace_members`. In Supabase the function owner is typically `postgres` (superuser), so this is not a problem in practice — but it must be verified on staging before production. The grant section of the migration plan does not include a grant for `workspace_members`.

**Required:** confirm function owner has SELECT on all queried tables, or add explicit grants:
```sql
grant select on public.workspace_members to postgres;
-- (or to the specific role that owns the function)
```

---

### M-05 — Trigger replacement (M-09) is not wrapped in a transaction

**File:** `USER_DATA_MIGRATION_PLAN.md` step M-09

Steps in the migration plan are described as independent. The trigger replacement (drop old, create new function, create new trigger) is three separate statements. If the session disconnects between them, the old trigger is gone and the new one is not yet installed — signups are unguarded for however long the gap lasts.

**Required:** wrap M-09 in an explicit transaction block:
```sql
begin;
  drop trigger if exists only_members_signup on auth.users;
  create or replace function public.only_invited_signup() ...;
  create trigger only_invited_signup before insert on auth.users ...;
commit;
```

---

## Low-Risk Issues

### L-01 — Audit log has no INSERT policy or trigger

The `audit_log` table has RLS enabled but no policy. Application code writing to it via user JWT will fail silently. This is acceptable IF all audit writes go through the service-role key on the server side, but it means no audit trail from client-side operations. Define who writes audit rows and how before the first audit-dependent feature ships.

### L-02 — `invitations.invited_by` references `auth.users(id)` with no ON DELETE behavior

If a platform admin who sent an invitation is deleted from auth.users, the foreign key with no `ON DELETE` clause defaults to `RESTRICT` (Postgres default for FK with no explicit clause). This prevents deleting that admin's auth account until their invitations are cleaned up. Use `ON DELETE SET NULL` to allow admin deletion without cascading invitation loss.

### L-03 — Invitation token is `uuid` — URL exposure risk

The invitation link carries the UUID token in the URL (e.g., `/accept?token=abc123`). UUIDs in URLs can appear in browser history, server logs and email forwarding headers. This is standard practice for invitation flows and is acceptable given the 7-day expiry, but the design should note that invitation tokens must be transmitted over HTTPS only and that server-side request logs must not retain them in plaintext.

### L-04 — `can_write` is not `SECURITY DEFINER`

`can_write(c, i)` is defined without `SECURITY DEFINER` or `SECURITY INVOKER` explicitly — it defaults to `SECURITY INVOKER`. This means it runs under the caller's role and inherits their search path. The fix for the multi-tenant version should explicitly mark it `SECURITY INVOKER set search_path = public` to prevent search path injection. The existing `is_member()` and `is_owner()` are `SECURITY DEFINER` — `can_write` should be consistent.

---

## RLS Conceptual Verification

After the workspace-scoped RLS is in place:

| Caller | `docs` read | `docs` write | `members` read | `ig_connections` |
|---|---|---|---|---|
| Anonymous | ✗ (no authenticated grant) | ✗ | ✗ | ✗ |
| Existing owner (gomaxindustries2272@gmail.com) | ✓ gomax only | ✓ (owner role) | ✓ all rows | ✗ (no policy) |
| Existing team member | ✓ gomax only | ✓ (non-approval) | own row only | ✗ |
| Workspace owner (new) | ✓ own WS | ✓ | ✓ own WS members | ✗ |
| Workspace admin (new) | ✓ own WS | ✓ | own row only | ✗ |
| Team member from workspace B trying to read workspace A | ✗ (workspace_id mismatch in RLS) | ✗ | ✗ | ✗ |
| Suspended user | ✗ (`is_member()` returns false once C-04 fix applied) | ✗ | ✗ | ✗ |
| Service role (Vercel API, GitHub Actions) | ✓ all | ✓ all | ✓ all | ✓ all |

No recursive RLS policies: `is_member()` / `my_workspace()` are `SECURITY DEFINER` and don't invoke other RLS-gated functions.  
No privilege escalation path: role changes are API-layer only; no DB function allows self-promotion.  
Service-role bypass: correct and intentional — `ig.js`, `nudge.js`, `reply.js` all run server-side with the service key.

---

## Integration Compatibility

| Integration | Status after migration | Risk |
|---|---|---|
| `kick_watcher` | Unaffected — fires on `docs` INSERT/UPDATE; no workspace field read | None |
| `doc_merge` | Unaffected — SECURITY INVOKER; workspace RLS applies automatically | None (see M-01 correction) |
| Agent workflows (`agents.yml`) | Use service-role key; bypass RLS; unaffected | None |
| Instagram OAuth callback | URL allow-list unchanged; `ig_connections` gains `workspace_id` column; Vercel `ig.js` uses service-role key | Low — `ig.js` must pass `workspace_id` when inserting tokens after migration |
| Approval / publishing flow | Unchanged — `approvals` / `aiApprovals` RLS uses `can_write` which checks `is_owner()` | None until `is_owner()` is updated |
| Control Room frontend | `state.biz` / `bizList()` must be updated to read workspace from DB | Medium — frontend changes required before second workspace is live |
| Vercel API endpoints | `ig.js` hardcodes `SB_URL` and uses service-role key; unaffected until `workspace_id` column is added to `ig_connections` | Low |
| `only_members_signup` trigger | Replaced — existing owner must have auth.users row before M-09 runs | Low — verify in staging |

**One integration gap requires a code change:** when `ig_connections.workspace_id` is added (step M-07), `ig.js` must include `workspace_id` in its INSERT. Without it, the INSERT will fail once the NOT NULL constraint is added.

---

## Recommended Migration Order (corrected)

The proposed order is correct in structure. Apply these changes:

```
Phase 2 — staging only until production approval

Window A (additive, zero-downtime):
  M-01  Create workspaces, workspace_members, invitations, audit_log tables
        + RLS policies for workspace_members and workspaces (H-01)
  M-02  Seed workspaces (gomax, mehshafa)
  M-03  Dry-run: verify existing members in auth.users (H-02 gate)
        Migrate members to workspace_members
  M-04  Add docs.workspace_id (nullable)
        Update insert policy to require workspace_id IS NOT NULL (M-03)
  M-05a Backfill by JSONB business field
  M-05b Fix businesses/* by collection/id (C-03)
  M-05c Verify: SELECT count(*) FROM docs WHERE workspace_id IS NULL → 0
        Verify: SELECT * FROM docs WHERE collection='businesses'
  M-06  ALTER docs.workspace_id SET NOT NULL
  M-07  Add ig_connections.workspace_id; backfill; NOT NULL
        Update ig.js to include workspace_id in INSERT

Window B (requires maintenance window — trigger replacement):
  Pre-check: dry-run H-02 query → 0 rows unexpected
  BEGIN;
    M-09a: DROP old signup trigger
    M-09b: CREATE only_invited_signup() with C-01 (atomic UPDATE) + C-02 (workspace_members INSERT) fixes
    M-09c: CREATE trigger
  COMMIT;

Window C (after Window B verified):
  M-08  Replace is_member() with C-04 fix applied
        (defer to Window C so the fallback covers any members still signing up during Window B)
  Auth: set mailer_autoconfirm = false
```

---

## Rollback Strategy

| Step | Rollback | Notes |
|---|---|---|
| Window A (M-01 to M-07) | `DROP TABLE audit_log, invitations, workspace_members, workspaces CASCADE; ALTER TABLE docs DROP COLUMN workspace_id; ALTER TABLE ig_connections DROP COLUMN workspace_id;` | Additive only — no existing data removed |
| Window B (M-09) | `DROP TRIGGER only_invited_signup ON auth.users; CREATE TRIGGER only_members_signup ... EXECUTE FUNCTION only_members_signup();` | Old function still exists; can re-create trigger immediately |
| Window C (M-08) | `DROP FUNCTION is_member(); CREATE OR REPLACE FUNCTION is_member() ...` from `schema.sql` | `is_member_v1()` still exists as backup |

Maximum rollback time (from worst case): < 5 minutes for Window B/C (all single-statement DDL). Window A is longer due to the column backfill but is non-destructive.

---

## SQL Corrections Required (Summary)

| ID | File location | Change |
|---|---|---|
| C-01 | M-09 trigger | Replace SELECT+UPDATE with atomic UPDATE RETURNING |
| C-02 | M-09 trigger | Add workspace_members INSERT inside trigger body |
| C-03 | M-05 backfill | Add step M-05b to fix businesses/* by collection/id |
| C-04 | M-08 functions | Add suspension check to fallback branch of is_member() |
| H-01 | M-01 | Add RLS policies for workspaces and workspace_members |
| H-04 | M-01 | Add partial unique index on invitations (workspace_id, lower(email)) where accepted_at is null |
| M-05 | M-04/M-06 gap | Update insert policy to require workspace_id IS NOT NULL during backfill window |
| M-09 | M-09 | Wrap trigger replacement in explicit BEGIN/COMMIT |

---

## Explicit Approval Checklist

Before any migration SQL runs on staging:

- [ ] C-01 fix applied to `only_invited_signup()` trigger SQL
- [ ] C-02 fix applied — `workspace_members` INSERT added to trigger
- [ ] C-03 fix applied — `businesses/mehshafa` backfill step added
- [ ] C-04 fix applied — suspension check in transition `is_member()`
- [ ] H-01 resolved — RLS policies defined for new tables (or service-role-only access explicitly documented)
- [ ] H-04 resolved — partial unique index on invitations added
- [ ] H-02 gate added to M-03 — dry-run query before migration proceeds
- [ ] M-05 gap closed — insert policy updated with workspace_id IS NOT NULL
- [ ] M-09 wrapped in BEGIN/COMMIT
- [ ] `ig.js` updated to include workspace_id in ig_connections INSERT
- [ ] Acceptance criteria corrected: 321 docs, all gomax except businesses/mehshafa → mehshafa

Before any migration SQL runs on production:

- [ ] All staging steps completed with 0 errors
- [ ] Existing owner login verified on staging post-migration
- [ ] Suspension test: suspended account cannot read docs
- [ ] Cross-workspace isolation test: workspace B user cannot read workspace A docs
- [ ] Invite flow end-to-end tested on staging
- [ ] `auth_test.py` and `validate_staging.py` all passing post-migration
- [ ] Explicit approval from founder received

---

*Review complete. No production changes. No staging changes. No commits or pushes. Waiting for approval.*
