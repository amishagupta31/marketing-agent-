-- Window A postflight. READ ONLY. Run straight after the migration, before telling anyone it is done.
-- Compare the RECORD rows against the preflight output: they must be identical except where noted.

-- 1. Nothing was lost ---------------------------------------------------------------------------
select 'counts after migration' as check, 'COMPARE with preflight' as result,
       (select count(*) from public.docs)::text || ' docs, ' ||
       (select count(*) from public.members)::text || ' members, ' ||
       (select count(*) from public.ig_connections)::text || ' ig_connections, ' ||
       (select count(*) from auth.users)::text || ' auth users' as detail;

select 'per collection after migration' as check, 'COMPARE with preflight' as result,
       string_agg(collection || '=' || n::text, ', ' order by collection) as detail
from (select collection, count(*) n from public.docs group by collection) c;

select 'no document lost its payload' as check,
       case when count(*) = 0 then 'PASS' else 'STOP — ROLL BACK' end as result, count(*)::text as detail
from public.docs where data is null or data = '{}'::jsonb;

-- 2. M-05 landed correctly ----------------------------------------------------------------------
select 'no document left without a workspace' as check,
       case when count(*) = 0 then 'PASS' else 'STOP — ROLL BACK' end as result, count(*)::text as detail
from public.docs where workspace_id is null;

select 'every document is in gomax except businesses/mehshafa' as check,
       case when count(*) = 0 then 'PASS' else 'STOP — check M-05b/M-05c' end as result,
       coalesce(string_agg(collection || '/' || id || ' -> ' || workspace_id, ', '), '(none)') as detail
from public.docs
where workspace_id is distinct from
      case when collection = 'businesses' and id in (select id from public.workspaces) then id else 'gomax' end;

select 'every workspace_id points at a real workspace' as check,
       case when count(*) = 0 then 'PASS' else 'STOP — ROLL BACK' end as result, count(*)::text as detail
from public.docs d left join public.workspaces w on w.id = d.workspace_id where w.id is null;

-- 3. M-03 copied the membership forward ---------------------------------------------------------
select 'every member reached workspace_members' as check,
       case when (select count(*) from public.members) = (select count(*) from public.workspace_members)
            then 'PASS' else 'STOP — a member was skipped' end as result,
       (select count(*) from public.members)::text || ' members, ' ||
       (select count(*) from public.workspace_members)::text || ' workspace_members' as detail;

select 'roles mapped correctly' as check,
       case when count(*) = 0 then 'PASS' else 'STOP — role mismatch' end as result,
       coalesce(string_agg(m.email || ': ' || m.role || ' -> ' || coalesce(wm.role,'(none)'), ', '), '(none)') as detail
from public.members m
join auth.users u on lower(u.email) = lower(m.email)
left join public.workspace_members wm on wm.user_id = u.id and wm.workspace_id = 'gomax'
where wm.role is distinct from case when m.role = 'owner' then 'workspace_owner' else 'team_member' end;

-- 4. M-04 / M-06 / M-07 shape --------------------------------------------------------------------
select 'workspace_id columns are NOT NULL and default to gomax' as check,
       case when count(*) = 2 then 'PASS' else 'STOP — check M-06 and M-07' end as result,
       string_agg(table_name || '.' || column_name || ' null=' || is_nullable ||
                  ' default=' || coalesce(column_default,'(none)'), ' | ') as detail
from information_schema.columns
where table_schema = 'public' and column_name = 'workspace_id'
  and table_name in ('docs','ig_connections')
  and is_nullable = 'NO' and column_default like '%gomax%';

select 'ig_connections keeps its original 7 columns' as check,
       case when count(*) = 7 then 'PASS' else 'STOP' end as result, count(*)::text as detail
from information_schema.columns
where table_schema='public' and table_name='ig_connections'
  and column_name in ('account_id','ig_user_id','username','account_type','token','created_at','refreshed_at');

select 'instagram tokens are still unreadable by logins' as check,
       case when bool_and(c.relrowsecurity) and count(p.policyname) = 0 then 'PASS' else 'STOP' end as result,
       'rls=' || bool_and(c.relrowsecurity)::text || ' policies=' || count(p.policyname)::text as detail
from pg_class c left join pg_policies p on p.tablename = 'ig_connections'
where c.relname = 'ig_connections';

-- 5. The authorisation rules did not move --------------------------------------------------------
select 'docs_insert still refuses an explicit NULL workspace' as check,
       case when qual_text like '%workspace_id IS NOT NULL%' then 'PASS' else 'STOP' end as result, qual_text as detail
from (select coalesce(with_check,'') as qual_text from pg_policies
      where tablename='docs' and policyname='docs_insert') p;

select 'the three authorisation functions are untouched by Window A' as check,
       case when count(*) = 3 then 'PASS' else 'STOP' end as result,
       string_agg(proname, ', ' order by proname) as detail
from pg_proc where pronamespace = 'public'::regnamespace
  and proname in ('is_member','is_owner','can_write');

-- 6. A real write still works --------------------------------------------------------------------
-- Run this one by hand and ROLL IT BACK. It is the Approve button's path: an upsert with no workspace_id.
-- begin;
--   insert into public.docs (collection, id, data) values ('tasks','__postflight','{"probe":true}')
--     on conflict (collection, id) do update set data = excluded.data;
--   select workspace_id from public.docs where collection='tasks' and id='__postflight';  -- expect gomax
-- rollback;
