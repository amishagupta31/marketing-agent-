# Multi-Tenant Access Model

**Date:** 2026-12-17  
**Status:** Design — not implemented

---

## 1. Tenancy Model

**Chosen model: workspace-per-business, shared Supabase project.**

Each workspace is a row in `public.workspaces`. A user may belong to multiple workspaces with different roles. All workspaces share the same Postgres instance and the same `docs` / `ig_connections` tables. Isolation is enforced by RLS using a `workspace_id` column, not by separate projects.

This matches the current state: `gomax` and `mehshafa` already coexist in one Supabase project. It avoids cross-project token management and keeps operational complexity low.

---

## 2. Proposed Schema

### New tables

```sql
-- Workspace (a business / client account)
create table public.workspaces (
  id          text primary key,            -- e.g. "gomax", "mehshafa"
  name        text not null,
  created_at  timestamptz not null default now()
);

-- Who belongs to which workspace and with what role
create table public.workspace_members (
  id           uuid primary key default gen_random_uuid(),
  workspace_id text not null references public.workspaces(id) on delete cascade,
  user_id      uuid not null references auth.users(id) on delete cascade,
  role         text not null check (role in ('platform_owner','platform_admin','workspace_owner','workspace_admin','team_member','client')),
  suspended_at timestamptz,
  created_at   timestamptz not null default now(),
  unique (workspace_id, user_id)
);

-- Pending invitations
create table public.invitations (
  id           uuid primary key default gen_random_uuid(),
  workspace_id text not null references public.workspaces(id) on delete cascade,
  email        text not null,
  role         text not null check (role in ('workspace_owner','workspace_admin','team_member','client')),
  token        uuid not null unique default gen_random_uuid(),
  invited_by   uuid references auth.users(id),
  accepted_at  timestamptz,
  expires_at   timestamptz not null default now() + interval '7 days',
  created_at   timestamptz not null default now()
);

-- Audit log
create table public.audit_log (
  id           bigserial primary key,
  workspace_id text references public.workspaces(id),
  actor_id     uuid references auth.users(id),
  action       text not null,     -- e.g. 'invite.sent', 'member.suspended', 'post.approved'
  target_id    text,              -- doc id, member id, etc.
  detail       jsonb,
  created_at   timestamptz not null default now()
);
```

### Columns added to existing tables

```sql
alter table public.docs         add column workspace_id text references public.workspaces(id);
alter table public.ig_connections add column workspace_id text references public.workspaces(id);
```

Existing rows are backfilled: `UPDATE public.docs SET workspace_id = 'gomax'` etc.

---

## 3. Data Isolation — RLS

Replace the single-tenant `is_member()` with a workspace-scoped helper:

```sql
-- Returns the workspace_id if the caller is an active member of it, else null
create or replace function public.my_workspace(ws text) returns boolean
language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.workspace_members
    where workspace_id = ws
      and user_id = auth.uid()
      and suspended_at is null
  );
$$;
```

Updated `docs` read policy:
```sql
create policy docs_read on public.docs for select to authenticated
  using (public.my_workspace(workspace_id));
```

Updated `docs` write policy:
```sql
create policy docs_insert on public.docs for insert to authenticated
  with check (public.can_write(workspace_id, collection, id));
```

The `can_write` function is extended to accept `workspace_id` and check the caller's role in that workspace.

**Cross-workspace isolation guarantee:** a user can never read or write a row whose `workspace_id` they do not belong to, regardless of what workspace ID they supply in a REST request, because the `workspace_id` check runs in the database under the caller's JWT, not from the request body.

---

## 4. Existing Data — Backfill Plan

| Table | Current state | Backfill |
|---|---|---|
| `docs` | No `workspace_id` column; `business` field in JSONB on 9 rows | Add column; set `gomax` for all rows; then update from `data->>'business'` where present |
| `members` | 1 row (`gomaxindustries2272@gmail.com`) | Insert into `workspace_members` with `workspace_id='gomax'`, `role='workspace_owner'` |
| `ig_connections` | 0 rows | Add column; default `gomax` |
| Businesses in JSONB | 2 businesses (gomax, mehshafa) | Insert as rows in `workspaces` |

---

## 5. Frontend Changes Required

| Area | Change |
|---|---|
| `state.biz` (localStorage) | Replace with `state.workspaceId` from workspace_members JWT claim or REST lookup |
| `bizList()` / `accList()` | Filter by workspace from database, not localStorage default |
| `is_member()` / `is_owner()` checks | Extend to pass workspace context |
| Auth allow-list | Add new workspace domains when created |

---

## 6. Isolation Gaps in Current Design (to be closed)

| Gap | Risk | Fix |
|---|---|---|
| `business` stored in JSONB, not FK | Docs cross-workspace filtering is unenforced at DB level | Add `workspace_id` FK column |
| `state.biz` from localStorage | User can switch workspace ID client-side | Move workspace selection server-side; RLS enforces the actual boundary |
| `doc_merge` is `SECURITY INVOKER` | **No gap:** `doc_merge` runs under the caller's JWT and is subject to workspace-scoped RLS on the UPDATE path. A caller can only update rows their RLS policy allows. No extra guard needed. | Verified — no code change required |
| `ig_connections` has no workspace column | Tokens are protected by RLS (no policies = no access), but the workspace context is missing | Add `workspace_id` column |
| `only_members_signup` trigger | Checks `members` table, not workspace_members | Replace after workspace_members table is created |

---

## 7. What Does Not Change

- Supabase project remains single (no new projects).
- `ig_connections` RLS remains "no policies" — service-role-only access is preserved.
- `kick_watcher` is workspace-unaware for now; each workspace will need its own GitHub repo dispatch in a later phase.
- Agent workflows (`agents.yml`) continue to use `SUPABASE_SECRET_KEY` directly; no change until Phase 5.
- Media in `attachments` bucket remains public; workspace-scoped paths can be added later via path prefixes.
