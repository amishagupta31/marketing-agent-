-- Window A rollback — reverses M-07 back to M-01, the exact opposite order of the migration.
-- Window A is additive, so this is a complete reversal: no document, member, approval or token is read or
-- changed by it. The only data it destroys is what Window A itself created (the four new tables and the
-- two new columns). Run it whole, or stop after the step that matches how far the migration got.

begin;

-- Undo M-07 ---------------------------------------------------------------------------------------
-- ig_connections has 0 rows, so nothing is lost. If it ever has rows, the tokens survive: only the
-- workspace label goes.
alter table public.ig_connections drop column if exists workspace_id;

-- Undo M-06, M-05, M-04 ---------------------------------------------------------------------------
-- ORDER MATTERS. The docs_insert policy M-04 created references workspace_id, so Postgres refuses to
-- drop the column while it exists: "cannot drop column workspace_id of table docs because other
-- objects depend on it". Drop the policy first, then the column, then put the original policy back.
drop policy if exists docs_insert on public.docs;

-- Dropping the column drops the NOT NULL, the default and the backfilled values in one step.
-- data, collection, id and updated_at are untouched.
alter table public.docs drop column if exists workspace_id;

-- Restore the original insert policy, exactly as supabase/schema.sql defines it.
create policy docs_insert on public.docs for insert to authenticated
  with check (public.can_write(collection, id));

-- Undo M-03, M-02, M-01 ---------------------------------------------------------------------------
-- public.members is NOT touched: it is the live membership table and Window A only read from it.
--
-- ORDER MATTERS AGAIN. Two of M-01's policies read workspace_members from a different table
-- (workspaces_member_read and audit_log_owner_read), so dropping that table first fails with
-- "cannot drop table workspace_members because other objects depend on it". Drop the five policies
-- by name first. CASCADE would also work, but it hides what it takes with it; this does not.
drop policy if exists workspaces_member_read        on public.workspaces;
drop policy if exists workspace_members_self_read   on public.workspace_members;
drop policy if exists workspace_members_owner_read  on public.workspace_members;
drop policy if exists invitations_self_read         on public.invitations;
drop policy if exists audit_log_owner_read          on public.audit_log;

drop table if exists public.audit_log;
drop table if exists public.invitations;
drop table if exists public.workspace_members;
drop table if exists public.workspaces;

commit;

-- Verify the rollback ------------------------------------------------------------------------------
select 'columns gone' as check,
       case when count(*) = 0 then 'PASS' else 'STOP' end as result, count(*)::text as detail
from information_schema.columns
where table_schema='public' and column_name='workspace_id' and table_name in ('docs','ig_connections');

select 'tables gone' as check,
       case when count(*) = 0 then 'PASS' else 'STOP' end as result,
       coalesce(string_agg(tablename, ', '), '(none)') as detail
from pg_tables where schemaname='public'
  and tablename in ('workspaces','workspace_members','invitations','audit_log');

select 'docs_insert back to the original rule' as check,
       case when coalesce(with_check,'') not like '%workspace_id%' then 'PASS' else 'STOP' end as result,
       with_check as detail
from pg_policies where tablename='docs' and policyname='docs_insert';

select 'nothing was lost' as check, 'COMPARE with preflight' as result,
       (select count(*) from public.docs)::text || ' docs, ' ||
       (select count(*) from public.members)::text || ' members, ' ||
       (select count(*) from public.ig_connections)::text || ' ig_connections, ' ||
       (select count(*) from auth.users)::text || ' auth users' as detail;
