-- GoMax Control Room database (Supabase). Run once; safe to re-run.
-- One generic document table mirrors the old artifact's collections:
-- posts, approvals, tasks, ideas, fixApprovals, reports, aiReels, aiApprovals, growth, agents, meta.

create table if not exists public.docs (
  collection text not null,
  id text not null,
  data jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now(),
  primary key (collection, id)
);
alter table public.docs replica identity full;

-- Who can log in. role: 'owner' (can Approve) or 'team'.
create table if not exists public.members (
  email text primary key,
  role text not null default 'team' check (role in ('owner','team')),
  name text
);

create or replace function public.is_member() returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.members where lower(email) = lower(auth.jwt()->>'email'));
$$;
create or replace function public.is_owner() returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.members where lower(email) = lower(auth.jwt()->>'email') and role = 'owner');
$$;
-- Approvals and the follower goal can only be written by an owner login.
create or replace function public.can_write(c text, i text) returns boolean language sql stable as $$
  select public.is_member() and (
    public.is_owner() or (c not in ('approvals','aiApprovals','fixApprovals') and not (c = 'meta' and i = 'goal'))
  );
$$;

alter table public.docs enable row level security;
alter table public.members enable row level security;

drop policy if exists docs_read on public.docs;
drop policy if exists docs_insert on public.docs;
drop policy if exists docs_update on public.docs;
drop policy if exists docs_delete on public.docs;
create policy docs_read   on public.docs for select to authenticated using (public.is_member());
create policy docs_insert on public.docs for insert to authenticated with check (public.can_write(collection, id));
create policy docs_update on public.docs for update to authenticated using (public.can_write(collection, id)) with check (public.can_write(collection, id));
create policy docs_delete on public.docs for delete to authenticated using (public.can_write(collection, id));

drop policy if exists members_self on public.members;
create policy members_self on public.members for select to authenticated using (lower(email) = lower(auth.jwt()->>'email') or public.is_owner());

-- Shallow merge (like Firestore update), runs under the caller's permissions.
drop function if exists public.doc_merge(text,text,jsonb);
create or replace function public.doc_merge(c text, i text, patch jsonb) returns integer language sql security invoker as $$
  with u as (update public.docs set data = data || patch, updated_at = now() where collection = c and id = i returning 1)
  select count(*)::int from u;
$$;

-- Live updates
do $$ begin
  alter publication supabase_realtime add table public.docs;
exception when duplicate_object then null; end $$;

-- Feedback attachments (voice-note videos / photos)
insert into storage.buckets (id, name, public) values ('attachments','attachments', true) on conflict (id) do nothing;
drop policy if exists attachments_upload on storage.objects;
create policy attachments_upload on storage.objects for insert to authenticated with check (bucket_id = 'attachments' and public.is_member());

-- First login: the GoMax account is the owner (Approve).
insert into public.members (email, role, name) values ('gomaxindustries2272@gmail.com','owner','GoMax / Sharad') on conflict (email) do nothing;

-- Table access for logged-in users (row-level security above decides which rows). Nothing for anonymous visitors.
revoke all on public.docs, public.members from anon;
grant select, insert, update, delete on public.docs to authenticated;
grant select on public.members to authenticated;
grant execute on function public.is_member(), public.is_owner(), public.can_write(text,text), public.doc_merge(text,text,jsonb) to authenticated;
revoke execute on function public.doc_merge(text,text,jsonb) from anon;

grant all on public.docs, public.members to service_role;
grant execute on function public.doc_merge(text,text,jsonb) to service_role;
