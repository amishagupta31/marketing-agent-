-- GoMax Phase 2: Multi-Tenant Migration
-- Generated: 2026-12-17
-- Status: READY FOR STAGING — do not run on production until approved
--
-- Run order: execute each window sequentially; stop at any error.
-- Windows A and C are zero-downtime (additive DDL).
-- Window B requires a brief maintenance window (trigger replacement).
--
-- Prerequisites:
--   1. A fresh, verified backup: scripts/backup/backup_supabase.py, then
--      tests/restore/run_restore_test.py on its folder (must print "all counts and checksums match")
--   2. scripts/migration/window_a_preflight.sql returns PASS on every row
--   3. Window A rehearsed on that backup: tests/migration/run_m07_test.py (29/29)
--   4. Explicit approval received -- see docs/auth/CUTOVER_PREFLIGHT.md for the open gates
--
-- NOTE on ig.js: do NOT deploy an ig.js that sends workspace_id before this migration.
-- api/ig.js:205 already does, which is why Instagram connect is broken in production today
-- (PGRST204, the column does not exist). M-07 comes first; no application deploy is required
-- by this migration at all, because workspace_id carries `default 'gomax'`.
--
-- Rollback: scripts/migration/window_a_rollback.sql, or reverse order one window at a time
-- Verify afterwards: scripts/migration/window_a_postflight.sql

-- =============================================================================
-- PRE-FLIGHT: Run this first. STOP if any rows are returned.
-- =============================================================================
select m.email, m.role, 'has_no_auth_account' as issue
from public.members m
left join auth.users u on lower(u.email) = lower(m.email)
where u.id is null;
-- Expected: 0 rows

-- =============================================================================
-- WINDOW A: Additive schema (zero-downtime)
-- =============================================================================

-- M-01: New tables -----------------------------------------------------------

create table if not exists public.workspaces (
  id         text primary key,
  name       text not null,
  created_at timestamptz not null default now()
);
alter table public.workspaces enable row level security;

create table if not exists public.workspace_members (
  id           uuid primary key default gen_random_uuid(),
  workspace_id text not null references public.workspaces(id) on delete cascade,
  user_id      uuid not null references auth.users(id) on delete cascade,
  role         text not null check (role in (
                 'platform_owner','platform_admin',
                 'workspace_owner','workspace_admin',
                 'team_member','client')),
  suspended_at timestamptz,
  created_at   timestamptz not null default now(),
  unique (workspace_id, user_id)
);
alter table public.workspace_members enable row level security;

create table if not exists public.invitations (
  id           uuid primary key default gen_random_uuid(),
  workspace_id text not null references public.workspaces(id) on delete cascade,
  email        text not null,
  role         text not null check (role in (
                 'workspace_owner','workspace_admin','team_member','client')),
  token        uuid not null unique default gen_random_uuid(),
  invited_by   uuid references auth.users(id) on delete set null,
  accepted_at  timestamptz,
  expires_at   timestamptz not null default (now() + interval '7 days'),
  created_at   timestamptz not null default now()
);
alter table public.invitations enable row level security;

-- H-04: Prevent duplicate active invitations for same workspace+email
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

-- H-01: RLS policies for new tables -----------------------------------------

-- workspaces: authenticated users read workspaces they actively belong to
create policy workspaces_member_read on public.workspaces
  for select to authenticated
  using (exists (
    select 1 from public.workspace_members wm
    where wm.workspace_id = workspaces.id
      and wm.user_id = auth.uid()
      and wm.suspended_at is null
  ));

-- workspace_members: users read their own row
create policy workspace_members_self_read on public.workspace_members
  for select to authenticated
  using (user_id = auth.uid());

-- workspace_members: owners read all rows in their workspace
create policy workspace_members_owner_read on public.workspace_members
  for select to authenticated
  using (exists (
    select 1 from public.workspace_members caller
    where caller.workspace_id = workspace_members.workspace_id
      and caller.user_id = auth.uid()
      and caller.role in ('platform_owner','platform_admin','workspace_owner')
      and caller.suspended_at is null
  ));

-- invitations: invited user reads their own pending invitation
create policy invitations_self_read on public.invitations
  for select to authenticated
  using (lower(email) = lower(auth.jwt()->>'email') and accepted_at is null);

-- audit_log: workspace owners and platform admins read their workspace's log
create policy audit_log_owner_read on public.audit_log
  for select to authenticated
  using (exists (
    select 1 from public.workspace_members wm
    where wm.workspace_id = audit_log.workspace_id
      and wm.user_id = auth.uid()
      and wm.role in ('platform_owner','platform_admin','workspace_owner')
      and wm.suspended_at is null
  ));

-- Grants: all writes to these tables go through service-role only (server-side API)
grant all on public.workspaces, public.workspace_members,
             public.invitations, public.audit_log to service_role;
grant select on public.workspaces, public.workspace_members,
                public.invitations to authenticated;
grant usage on sequence public.audit_log_id_seq to service_role;

-- M-02: Seed workspaces ------------------------------------------------------

insert into public.workspaces (id, name) values
  ('gomax',    'GoMax Industries'),
  ('mehshafa', 'Mehshafa')
on conflict (id) do nothing;

-- M-03: Migrate existing members to workspace_members -------------------------
-- Prerequisite: pre-flight query above must return 0 rows before this step.

insert into public.workspace_members (workspace_id, user_id, role)
select
  'gomax',
  u.id,
  case when m.role = 'owner' then 'workspace_owner' else 'team_member' end
from public.members m
join auth.users u on lower(u.email) = lower(m.email)
on conflict (workspace_id, user_id) do nothing;

-- Verify M-03
select m.email, m.role,
       (u.id is not null)  as has_auth_account,
       (wm.id is not null) as migrated_to_workspace_members
from public.members m
left join auth.users u on lower(u.email) = lower(m.email)
left join public.workspace_members wm on wm.user_id = u.id and wm.workspace_id = 'gomax';
-- All rows must have has_auth_account = true and migrated_to_workspace_members = true

-- M-04: Add workspace_id to docs (defaulted) + update insert policy ----------
-- The DEFAULT is what makes this window safe. Five writers create documents and none of them
-- sends workspace_id: cr-shim.js:181 (.set(), the Approve button), scripts/cr.py setdoc,
-- api/ig.js mergeDoc, backend/routers/data.py:88 and backend/services/supabase_service.py:47.
-- PostgREST turns `Prefer: resolution=merge-duplicates` into INSERT ... ON CONFLICT DO UPDATE,
-- and NOT NULL is checked on the proposed row before the conflict is detected, so without the
-- default every one of them fails -- even when the document already exists. See
-- docs/auth/REMEDIATION_PLAN.md R5 and tests/migration/run_m07_test.py.
--
-- CONTRACT: the default is correct only while GoMax is single-tenant. Before a second workspace
-- writes documents, update those five writers to send workspace_id explicitly and then
--   alter table public.docs alter column workspace_id drop default;
-- Until then a writer that forgets workspace_id lands in gomax, which is where it belongs today.

alter table public.docs add column if not exists workspace_id text
  default 'gomax' references public.workspaces(id);

-- Require workspace_id on new inserts immediately (prevents NULL rows during backfill window).
-- The default satisfies this for every existing writer; the policy still blocks an explicit NULL.
drop policy if exists docs_insert on public.docs;
create policy docs_insert on public.docs for insert to authenticated
  with check (public.can_write(collection, id) and workspace_id is not null);

-- M-05: Backfill docs.workspace_id (C-03 corrected) --------------------------

-- M-05a: Default all rows to gomax
update public.docs
set workspace_id = 'gomax'
where workspace_id is null;

-- M-05b: Correct businesses/* by document ID
-- (businesses/gomax → gomax, businesses/mehshafa → mehshafa)
update public.docs
set workspace_id = id
where collection = 'businesses'
  and id in (select id from public.workspaces);

-- M-05c: Honour any explicitly tagged docs (future-proofing)
update public.docs
set workspace_id = data->>'business'
where data->>'business' in (select id from public.workspaces)
  and workspace_id != data->>'business';

-- Verify M-05
select count(*) as null_count from public.docs where workspace_id is null;
-- Expected: 0

select workspace_id, count(*) as n from public.docs group by workspace_id order by workspace_id;
-- Expected: every document in gomax except businesses/mehshafa, which is 1.
-- (Do not hard-code the gomax count: it grows every day. It was 320 on 17 Dec, 324 on 21 Dec.)

select collection, id, workspace_id from public.docs where collection = 'businesses';
-- Expected: businesses/gomax → gomax, businesses/mehshafa → mehshafa

select d.workspace_id from public.docs d
left join public.workspaces w on w.id = d.workspace_id
where w.id is null;
-- Expected: 0 rows

-- M-06: Enforce NOT NULL on docs.workspace_id --------------------------------

alter table public.docs alter column workspace_id set not null;

-- M-07: Add workspace_id to ig_connections ------------------------------------
-- ORDER: this step comes BEFORE any ig.js deploy, not after. api/ig.js:205 already sends
-- workspace_id to a column that does not exist, so PostgREST rejects the row (PGRST204) and
-- Instagram connect is broken in production today. Adding the column fixes it; the default
-- also keeps the older ig.js, which does not send workspace_id, working during the rollout.
-- ig_connections has 0 rows in production — no backfill required.
--
-- DO NOT RUN THIS STEP WITHOUT M-01 AND M-02. The table is empty, so there is nothing for the
-- foreign key to validate and both statements below succeed even when public.workspaces does not
-- yet contain 'gomax'. It looks finished. The failure simply moves to the first Instagram connect,
-- which inserts workspace_id = 'gomax' and is rejected by the foreign key. M-04 fails loudly in the
-- same situation because docs has rows; this one does not.
--
-- OPEN: account_id is still the whole primary key, so a connection is globally keyed, not keyed
-- per workspace. Two workspaces cannot both connect an account id of 'main' — the second
-- overwrites the first one's token through resolution=merge-duplicates. Before a second
-- workspace connects Instagram, either make the key (workspace_id, account_id) or document
-- account ids as globally unique. See docs/auth/REMEDIATION_PLAN.md section 4.

alter table public.ig_connections add column if not exists workspace_id text
  default 'gomax' references public.workspaces(id);
alter table public.ig_connections alter column workspace_id set not null;

-- =============================================================================
-- WINDOW B: Trigger replacement (brief maintenance window)
-- =============================================================================

begin;

  -- M-09: Replace only_members_signup with only_invited_signup ---------------
  -- C-01: atomic UPDATE RETURNING (no TOCTOU race)
  -- C-02: workspace_members INSERT inside same transaction

  create or replace function public.only_invited_signup()
  returns trigger language plpgsql security definer set search_path = public as $$
  declare
    v_invite_id  uuid;
    v_workspace  text;
    v_role       text;
  begin
    -- Atomic consume: UPDATE RETURNING gets exclusive row lock.
    -- Concurrent signup blocks until this transaction commits;
    -- it then finds accepted_at set and raises the exception.
    update public.invitations
    set accepted_at = now()
    where lower(email) = lower(new.email)
      and accepted_at is null
      and expires_at > now()
    returning id, workspace_id, role into v_invite_id, v_workspace, v_role;

    if v_invite_id is null then
      raise exception 'No valid invitation found for this email address';
    end if;

    -- Create workspace membership in the same transaction (C-02).
    -- If this INSERT fails, the whole auth.users INSERT rolls back.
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

-- =============================================================================
-- WINDOW C: RLS function replacement (zero-downtime)
-- =============================================================================

-- M-08: Save old functions, deploy new workspace-aware versions ---------------

-- Preserve for rollback
create or replace function public.is_member_v1() returns boolean
  language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.members where lower(email) = lower(auth.jwt()->>'email')
  );
$$;

-- New is_member: workspace_members only, no fallback (C-04)
-- Safe: M-03 pre-flight verified all members are in auth.users;
-- M-03 migrated them to workspace_members before this step runs.
create or replace function public.is_member() returns boolean
  language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.workspace_members
    where user_id = auth.uid()
      and suspended_at is null
  );
$$;

-- New is_owner: checks workspace_members roles
create or replace function public.is_owner() returns boolean
  language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.workspace_members
    where user_id = auth.uid()
      and suspended_at is null
      and role in ('platform_owner','platform_admin','workspace_owner')
  );
$$;

-- can_write: explicitly SECURITY INVOKER with search_path (L-04)
create or replace function public.can_write(c text, i text) returns boolean
  language sql stable security invoker set search_path = public as $$
  select public.is_member() and (
    public.is_owner() or (
      c not in ('approvals','aiApprovals','fixApprovals')
      and not (c = 'meta' and i = 'goal')
    )
  );
$$;

-- Auth: set mailer_autoconfirm = false
-- (Cannot be done in SQL — use Supabase Management API or Dashboard:
--  PATCH /v1/projects/{ref}/config/auth  { "mailer_autoconfirm": false })

-- =============================================================================
-- POST-MIGRATION VERIFICATION
-- =============================================================================

-- 1. All docs have a valid workspace_id
select count(*) from public.docs where workspace_id is null;                -- expect 0
select workspace_id, count(*) from public.docs group by workspace_id;       -- expect gomax 320, mehshafa 1

-- 2. All members migrated
select count(*) from public.workspace_members;                              -- expect >= 1

-- 3. ig_connections column present
select column_name, is_nullable from information_schema.columns
where table_schema='public' and table_name='ig_connections' and column_name='workspace_id';
-- expect: workspace_id, NO

-- 4. New trigger active
select tgname, tgenabled from pg_trigger where tgname in ('only_invited_signup','only_members_signup');
-- expect: only_invited_signup O, only_members_signup absent

-- 5. New is_member function has no fallback to members table
select md5(pg_get_functiondef(oid)) from pg_proc where proname = 'is_member' and pronamespace='public'::regnamespace;

-- =============================================================================
-- ROLLBACK SQL (run in reverse window order: C → B → A)
-- =============================================================================

-- Window C rollback:
-- drop function public.is_member();
-- create or replace function public.is_member() returns boolean language sql stable security definer set search_path = public as $$ select exists (select 1 from public.members where lower(email) = lower(auth.jwt()->>'email')); $$;
-- drop function public.is_owner();
-- create or replace function public.is_owner() returns boolean language sql stable security definer set search_path = public as $$ select exists (select 1 from public.members where lower(email) = lower(auth.jwt()->>'email') and role = 'owner'); $$;

-- Window B rollback:
-- begin;
--   drop trigger if exists only_invited_signup on auth.users;
--   create trigger only_members_signup before insert on auth.users for each row execute function public.only_members_signup();
-- commit;

-- Window A rollback:
-- alter table public.ig_connections drop column if exists workspace_id;
-- alter table public.docs drop column if exists workspace_id;
-- drop policy if exists docs_insert on public.docs;
-- create policy docs_insert on public.docs for insert to authenticated with check (public.can_write(collection, id));
-- drop table if exists public.audit_log;
-- drop table if exists public.invitations;
-- drop table if exists public.workspace_members;
-- drop table if exists public.workspaces cascade;
