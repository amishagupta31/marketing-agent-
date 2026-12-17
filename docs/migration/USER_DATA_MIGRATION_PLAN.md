# User Data Migration Plan

**Date:** 2026-12-17 (revised after safety review)  
**Status:** Design — no migrations executed  
**Prerequisite:** Phase 1 complete; staging validated; explicit approval received  
**Revisions:** C-01 TOCTOU fix, C-02 workspace_members insert, C-03 backfill correction, C-04 suspension fix, H-01 RLS policies, H-04 duplicate-invite constraint applied

---

## 1. What Changes

| Object | Change | Reversible? |
|---|---|---|
| `public.members` | Kept as-is during migration; deprecated after workspace_members is live | Yes — no drop |
| New table `public.workspaces` | Added | Yes — drop if rollback |
| New table `public.workspace_members` | Added | Yes — drop if rollback |
| New table `public.invitations` | Added | Yes — drop if rollback |
| New table `public.audit_log` | Added | Yes — drop if rollback |
| `public.docs.workspace_id` | New nullable column, then backfilled, then NOT NULL | Reversible (drop column) |
| `public.ig_connections.workspace_id` | New nullable column, then NOT NULL | Reversible (drop column) |
| `public.is_member()` | Replaced — no fallback to old members table once M-03 verified | Old version preserved as `is_member_v1()` |
| `public.is_owner()` | Extended to check `workspace_members` | Old version preserved |
| `public.can_write(c,i)` | Extended with workspace guard; marked SECURITY INVOKER explicitly | Old version preserved |
| `only_members_signup` trigger | Replaced — now gates on `invitations` and creates membership atomically | Old trigger definition saved |
| Auth: `mailer_autoconfirm` | Set to `false` on production (currently `true`) | Reversible via PATCH |
| Auth allow-list | Extended with new workspace domains | Reversible |
| `control-room/api/ig.js` | Must include `workspace_id` before NOT NULL is enforced on `ig_connections` | Code change |

---

## 2. Migration Steps (staging only until approved for production)

### Pre-flight: H-02 dry-run — verify existing members in auth.users

**Run this before anything else. Stop if any rows are returned.**

```sql
select m.email, m.role
from public.members m
left join auth.users u on lower(u.email) = lower(m.email)
where u.id is null;
-- Expected: 0 rows (all members have created auth accounts)
-- If rows are returned: insert invitation rows for those emails BEFORE running M-09
```

---

### Step M-01: Create new tables (non-breaking, additive)

```sql
-- All new tables. No existing tables changed.

create table if not exists public.workspaces (
  id   text primary key,
  name text not null,
  created_at timestamptz not null default now()
);
alter table public.workspaces enable row level security;

create table if not exists public.workspace_members (
  id           uuid primary key default gen_random_uuid(),
  workspace_id text not null references public.workspaces(id) on delete cascade,
  user_id      uuid not null references auth.users(id) on delete cascade,
  role         text not null check (role in ('platform_owner','platform_admin','workspace_owner','workspace_admin','team_member','client')),
  suspended_at timestamptz,
  created_at   timestamptz not null default now(),
  unique (workspace_id, user_id)
);
alter table public.workspace_members enable row level security;

create table if not exists public.invitations (
  id           uuid primary key default gen_random_uuid(),
  workspace_id text not null references public.workspaces(id) on delete cascade,
  email        text not null,
  role         text not null check (role in ('workspace_owner','workspace_admin','team_member','client')),
  token        uuid not null unique default gen_random_uuid(),
  invited_by   uuid references auth.users(id) on delete set null,
  accepted_at  timestamptz,
  expires_at   timestamptz not null default (now() + interval '7 days'),
  created_at   timestamptz not null default now()
);
alter table public.invitations enable row level security;

-- Prevent multiple active invitations for the same workspace+email (H-04)
create unique index if not exists invitations_pending_email_ws
  on public.invitations (workspace_id, lower(email))
  where accepted_at is null;

create table if not exists public.audit_log (
  id           bigserial primary key,
  workspace_id text references public.workspaces(id),
  actor_id     uuid references auth.users(id),
  action       text not null,
  target_id    text,
  detail       jsonb,
  created_at   timestamptz not null default now()
);
alter table public.audit_log enable row level security;
```

**RLS policies for new tables (H-01):**

```sql
-- workspaces: authenticated users can read workspaces they belong to
create policy workspaces_member_read on public.workspaces
  for select to authenticated
  using (exists (
    select 1 from public.workspace_members wm
    where wm.workspace_id = id
      and wm.user_id = auth.uid()
      and wm.suspended_at is null
  ));

-- workspace_members: users read their own row; workspace_owners read all rows in their workspace
create policy workspace_members_self_read on public.workspace_members
  for select to authenticated
  using (user_id = auth.uid());

create policy workspace_members_owner_read on public.workspace_members
  for select to authenticated
  using (exists (
    select 1 from public.workspace_members caller
    where caller.workspace_id = workspace_members.workspace_id
      and caller.user_id = auth.uid()
      and caller.role in ('platform_owner','platform_admin','workspace_owner')
      and caller.suspended_at is null
  ));

-- invitations: invited user can read their own pending invitation
create policy invitations_self_read on public.invitations
  for select to authenticated
  using (lower(email) = lower(auth.jwt()->>'email') and accepted_at is null);

-- audit_log: workspace_owners and admins read their workspace's log
create policy audit_log_owner_read on public.audit_log
  for select to authenticated
  using (exists (
    select 1 from public.workspace_members wm
    where wm.workspace_id = audit_log.workspace_id
      and wm.user_id = auth.uid()
      and wm.role in ('platform_owner','platform_admin','workspace_owner')
      and wm.suspended_at is null
  ));

-- audit_log writes: service_role only (via API endpoints — no authenticated INSERT policy)
grant all on public.workspaces, public.workspace_members, public.invitations, public.audit_log to service_role;
grant select on public.workspaces, public.workspace_members, public.invitations to authenticated;
```

---

### Step M-02: Seed workspaces from existing data

```sql
insert into public.workspaces (id, name) values
  ('gomax',    'GoMax Industries'),
  ('mehshafa', 'Mehshafa')
on conflict (id) do nothing;
```

---

### Step M-03: Migrate existing members to workspace_members

**Run pre-flight H-02 query first. Stop if it returns any rows.**

```sql
insert into public.workspace_members (workspace_id, user_id, role)
select
  'gomax',
  u.id,
  case when m.role = 'owner' then 'workspace_owner' else 'team_member' end
from public.members m
join auth.users u on lower(u.email) = lower(m.email)
on conflict (workspace_id, user_id) do nothing;

-- Verify
select count(*) from public.workspace_members;
-- Expected: same count as members who have auth accounts
select m.email, m.role, (u.id is not null) as has_auth_account
from public.members m
left join auth.users u on lower(u.email) = lower(m.email);
```

---

### Step M-04: Add workspace_id column to docs (nullable first) + update insert policy

```sql
alter table public.docs add column if not exists workspace_id text references public.workspaces(id);

-- Immediately require workspace_id on new inserts (prevents NULL rows during backfill window)
drop policy if exists docs_insert on public.docs;
create policy docs_insert on public.docs for insert to authenticated
  with check (public.can_write(collection, id) and workspace_id is not null);
```

---

### Step M-05: Backfill docs.workspace_id (corrected — C-03)

**All 321 docs are GoMax content. `businesses/mehshafa` is the only exception — it describes the mehshafa workspace and must be assigned to `mehshafa`. See C-03 mapping report in section 4.**

```sql
-- M-05a: Default all rows to gomax
update public.docs
set workspace_id = 'gomax'
where workspace_id is null;

-- M-05b: Correct the businesses collection — assign by document ID, not by JSONB field
-- (businesses/gomax → gomax, businesses/mehshafa → mehshafa)
update public.docs
set workspace_id = id
where collection = 'businesses'
  and id in (select id from public.workspaces);

-- M-05c: Also correct any doc whose JSONB business field names a known workspace
-- (future-proofs against manually tagged docs)
update public.docs
set workspace_id = data->>'business'
where data->>'business' is not null
  and data->>'business' in (select id from public.workspaces)
  and workspace_id != data->>'business';

-- Verify: no nulls
select count(*) from public.docs where workspace_id is null;
-- Expected: 0

-- Verify: distribution
select workspace_id, count(*) from public.docs group by workspace_id;
-- Expected: gomax 320, mehshafa 1

-- Verify: businesses collection
select collection, id, workspace_id from public.docs where collection = 'businesses';
-- Expected: businesses/gomax → gomax, businesses/mehshafa → mehshafa
```

---

### Step M-06: Enforce NOT NULL

```sql
alter table public.docs alter column workspace_id set not null;
```

---

### Step M-07: Add workspace_id to ig_connections + update ig.js

**Before running this step, deploy the updated `ig.js` that includes `workspace_id` in its INSERT.**

```sql
alter table public.ig_connections add column if not exists workspace_id text references public.workspaces(id);
-- ig_connections has 0 rows in production — no backfill needed
-- New rows inserted by ig.js will carry workspace_id
alter table public.ig_connections alter column workspace_id set not null;
```

**Required `ig.js` change (must be deployed before this step):**
In every `INSERT` to `ig_connections`, add `workspace_id` to the payload.  
The workspace is determined server-side from the caller's JWT (verified by the service-role auth check in ig.js), not from request body input.

---

### Step M-08: Update RLS functions (C-04 — no legacy fallback)

```sql
-- Save old version for rollback
create or replace function public.is_member_v1() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.members where lower(email) = lower(auth.jwt()->>'email'));
$$;

-- New version: workspace_members only. No fallback to old members table.
-- Safe because M-03 pre-flight verified all members are in auth.users,
-- and M-03 migrated them to workspace_members before this step runs.
create or replace function public.is_member() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.workspace_members
    where user_id = auth.uid()
      and suspended_at is null
  );
$$;

-- is_owner: now checks workspace_members
create or replace function public.is_owner() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.workspace_members
    where user_id = auth.uid()
      and suspended_at is null
      and role in ('platform_owner','platform_admin','workspace_owner')
  );
$$;

-- can_write: explicitly SECURITY INVOKER (unchanged semantics, explicit now)
create or replace function public.can_write(c text, i text) returns boolean
language sql stable security invoker set search_path = public as $$
  select public.is_member() and (
    public.is_owner() or (c not in ('approvals','aiApprovals','fixApprovals') and not (c = 'meta' and i = 'goal'))
  );
$$;
```

---

### Step M-09: Replace only_members_signup trigger (C-01 + C-02 fixes applied)

**Run in a single transaction. The old trigger is gone only after the new one is created.**

```sql
begin;

  -- New signup gate: atomic invitation consumption + workspace membership creation
  create or replace function public.only_invited_signup()
  returns trigger language plpgsql security definer set search_path = public as $$
  declare
    v_invite_id  uuid;
    v_workspace  text;
    v_role       text;
  begin
    -- Atomic UPDATE RETURNING acquires an exclusive row lock (C-01 fix).
    -- Two concurrent signups for the same email: the second blocks until the first
    -- commits; it then finds accepted_at already set and returns no row.
    update public.invitations
    set accepted_at = now()
    where lower(email) = lower(new.email)
      and accepted_at is null
      and expires_at > now()
    returning id, workspace_id, role into v_invite_id, v_workspace, v_role;

    if v_invite_id is null then
      raise exception 'No valid invitation found for this email address';
    end if;

    -- Create workspace membership in the same transaction (C-02 fix).
    -- If this INSERT fails, the whole auth.users INSERT rolls back — no partial state.
    insert into public.workspace_members (workspace_id, user_id, role)
    values (v_workspace, new.id, v_role)
    on conflict (workspace_id, user_id) do nothing;

    return new;
  end $$;

  drop trigger if exists only_members_signup on auth.users;
  create trigger only_invited_signup
    before insert on auth.users
    for each row execute function public.only_invited_signup();

commit;
```

**Rollback for M-09:**
```sql
begin;
  drop trigger if exists only_invited_signup on auth.users;
  create trigger only_members_signup
    before insert on auth.users
    for each row execute function public.only_members_signup();
commit;
```

---

## 3. C-03 Workspace Backfill Mapping Report

**Verified against backup `dmpyizhgwuogusqoftxr-20261217T083917Z` (321 docs, 2026-12-17).**

No doc has a `business: mehshafa` JSONB field. The `mehshafa` workspace exists as a business entity but has no content documents. The `businesses/mehshafa` document describes the workspace and must be assigned to `mehshafa` by ID derivation.

| Collection | Rows | Business field | Workspace assignment | Evidence |
|---|---|---|---|---|
| `posts` | 118 | 9 × `gomax`, 109 × (none) | all `gomax` | Content references GoMax products, bags, campaigns |
| `ideas` | 67 | 0 | all `gomax` | Titles reference GoMax ("mistri edition", "GoMax Wrapped", product codes) |
| `tasks` | 64 | 2 × `gomax`, 62 × (none) | all `gomax` | Owners: Sanidhi/Sharad/Team; content references GoMax media production |
| `approvals` | 16 | 0 | all `gomax` | IDs match GoMax post IDs |
| `reports` | 35 | 3 × `gomax`, 32 × (none) | all `gomax` | GoMax analytics and planning reports |
| `aiReels` | 4 | 0 | all `gomax` | IDs include "gomax-story-*" and "khokhli-sikka-*" (GoMax product) |
| `aiApprovals` | 2 | 0 | all `gomax` | IDs match aiReels |
| `fixApprovals` | 1 | 0 | `gomax` | References GoMax reel fix |
| `growth` | 2 | 0 | `gomax` | `masla` (GoMax MASLA cycle) and `stats` (GoMax follower data) |
| `agents` | 6 | 0 | `gomax` | Agent job descriptions reference GoMax Instagram workflow |
| `meta` | 4 | 0 | `gomax` | `meta/business` name = "GoMax Industries"; `meta/goal` = GoMax follower target |
| `businesses/gomax` | 1 | 0 | `gomax` | Document ID = workspace ID |
| `businesses/mehshafa` | 1 | 0 | `mehshafa` | Document ID = workspace ID; describes Mehshafa business entity |

**Result: 320 → `gomax`, 1 → `mehshafa`. Total: 321.**

No doc has ambiguous or unknown ownership. The only doc requiring non-default assignment is `businesses/mehshafa`.

---

## 4. Migration Risks (updated)

| Risk | Likelihood | Impact | Status |
|---|---|---|---|
| TOCTOU race in trigger | Now impossible | Was critical | Fixed (C-01) |
| Partial auth/membership state | Now impossible | Was critical | Fixed (C-02) |
| `businesses/mehshafa` wrong workspace | Fixed in M-05b | Was critical | Fixed (C-03) |
| Suspended user bypasses via old members table | Now impossible | Was critical | Fixed (C-04 / M-08 no fallback) |
| Members skipped in M-03 (never signed in) | Low — 1 member exists; pre-flight verifies | Medium | H-02 pre-flight gate |
| Duplicate active invitations | Now impossible | Was medium | Fixed (H-04 partial index) |
| INSERT of NULL workspace_id between M-04 and M-06 | Now impossible | Was medium | Fixed (insert policy in M-04) |
| `ig.js` INSERT fails after NOT NULL added to ig_connections | Present if ig.js not updated first | High | M-07 prerequisite: deploy ig.js before M-07 |
| `can_write` search path injection | Now impossible | Was low | Fixed (explicit `set search_path = public`) |

---

## 5. Rollback Strategy

| Step | Rollback action | Notes |
|---|---|---|
| M-01 | `DROP TABLE audit_log, invitations, workspace_members, workspaces CASCADE` | Also drops indexes and policies |
| M-02 | Included in M-01 | — |
| M-03 | Included in M-01 | — |
| M-04 | `ALTER TABLE public.docs DROP COLUMN workspace_id; DROP POLICY docs_insert ON public.docs; CREATE POLICY docs_insert ... (from schema.sql)` | Restores original insert policy |
| M-05–M-06 | Included in M-04 | — |
| M-07 | `ALTER TABLE public.ig_connections DROP COLUMN workspace_id` | Revert ig.js deploy separately |
| M-08 | `DROP FUNCTION is_member(); CREATE OR REPLACE FUNCTION is_member() ...` from `schema.sql`; same for `is_owner()`, `can_write()` | `is_member_v1()` preserved |
| M-09 | `BEGIN; DROP TRIGGER only_invited_signup ON auth.users; CREATE TRIGGER only_members_signup BEFORE INSERT ON auth.users FOR EACH ROW EXECUTE FUNCTION only_members_signup(); COMMIT;` | Old function still exists |

Full rollback: M-09 → M-01 in reverse order. No existing rows deleted; no data lost.

---

## 6. Acceptance Criteria Before Production

- [ ] Pre-flight H-02 query returns 0 rows
- [ ] All 321 `docs` rows have a valid `workspace_id` after backfill
- [ ] Backfill distribution: 320 `gomax`, 1 `mehshafa`
- [ ] `businesses/mehshafa` has `workspace_id = 'mehshafa'`
- [ ] Existing owner and team accounts log in and pass all `auth_test.py` checks
- [ ] Invite flow tested end-to-end on staging
- [ ] Concurrent invite acceptance tested (see `invitation_test.py`)
- [ ] Suspended user cannot read docs (suspension enforced by new `is_member()`)
- [ ] Cross-workspace isolation: workspace A user cannot read workspace B docs
- [ ] `only_invited_signup` trigger tested: uninvited email rejected
- [ ] `ig.js` updated and deployed to staging before M-07
- [ ] All Phase 1 and Phase 2 regression tests pass
- [ ] Explicit approval from founder received
