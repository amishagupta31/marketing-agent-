-- Window A preflight. READ ONLY — every statement is a SELECT. Run it immediately before the migration.
-- STOP unless every row says PASS. Record the output: window_a_postflight.sql compares against it.

-- 1. Nothing from this migration is already present -------------------------------------------------
select 'tables not already created' as check,
       case when count(*) = 0 then 'PASS' else 'STOP — rerun? drop them or skip M-01' end as result,
       coalesce(string_agg(tablename, ', '), '(none)') as detail
from pg_tables where schemaname = 'public'
  and tablename in ('workspaces','workspace_members','invitations','audit_log');

select 'docs.workspace_id not already present' as check,
       case when count(*) = 0 then 'PASS' else 'STOP — M-04 already ran' end as result, count(*)::text as detail
from information_schema.columns
where table_schema='public' and table_name='docs' and column_name='workspace_id';

select 'ig_connections.workspace_id not already present' as check,
       case when count(*) = 0 then 'PASS' else 'STOP — M-07 already ran' end as result, count(*)::text as detail
from information_schema.columns
where table_schema='public' and table_name='ig_connections' and column_name='workspace_id';

-- 2. M-03 prerequisite: every member has an auth account ---------------------------------------------
select 'every member has an auth account' as check,
       case when count(*) = 0 then 'PASS' else 'STOP — M-03 would silently skip these' end as result,
       coalesce(string_agg(m.email, ', '), '(none missing)') as detail
from public.members m left join auth.users u on lower(u.email) = lower(m.email)
where u.id is null;

-- 3. M-02 prerequisite: the workspace ids M-05b relies on --------------------------------------------
select 'businesses documents match the workspaces to be seeded' as check,
       case when count(*) filter (where id not in ('gomax','mehshafa')) = 0
            then 'PASS' else 'CHECK — a business has no workspace; M-05b will leave it in gomax' end as result,
       string_agg(id, ', ') as detail
from public.docs where collection = 'businesses';

-- 4. M-05c prerequisite: no document points at a workspace that will not exist -----------------------
select 'tagged documents point at a real workspace' as check,
       case when count(*) = 0 then 'PASS' else 'CHECK — these keep gomax' end as result,
       coalesce(string_agg(distinct data->>'business', ', '), '(none)') as detail
from public.docs
where data->>'business' is not null and data->>'business' not in ('gomax','mehshafa');

-- 5. The authorisation surface the migration copies forward ------------------------------------------
select 'roles are exactly the two known roles' as check,
       case when count(*) filter (where role not in ('owner','team')) = 0 then 'PASS' else 'STOP' end as result,
       string_agg(role || ' x' || n::text, ', ') as detail
from (select role, count(*) n from public.members group by role) r;

-- M-03 copies these roles into workspace_members. Read this row out loud before approving:
-- every 'owner' here becomes a 'workspace_owner'.
select 'members and roles, for sign-off' as check, 'REVIEW' as result,
       string_agg(email || ' = ' || role, ' | ' order by role, email) as detail
from public.members;

-- 6. Baseline counts — postflight must match these ---------------------------------------------------
select 'baseline counts' as check, 'RECORD' as result,
       (select count(*) from public.docs)::text || ' docs, ' ||
       (select count(*) from public.members)::text || ' members, ' ||
       (select count(*) from public.ig_connections)::text || ' ig_connections, ' ||
       (select count(*) from auth.users)::text || ' auth users' as detail;

select 'baseline per collection' as check, 'RECORD' as result,
       string_agg(collection || '=' || n::text, ', ' order by collection) as detail
from (select collection, count(*) n from public.docs group by collection) c;

-- 7. The policy M-04 replaces --------------------------------------------------------------------
select 'docs_insert policy exists and will be replaced' as check,
       case when count(*) = 1 then 'PASS' else 'STOP — unexpected policy set' end as result,
       coalesce(string_agg(policyname, ', '), '(none)') as detail
from pg_policies where tablename = 'docs' and policyname = 'docs_insert';
