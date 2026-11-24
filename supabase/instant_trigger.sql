-- ⚡ Instant: when someone requests changes, messages Claude (posts, AI reels, ideas: Make it / Schedule / cover requests), adds an idea, or gives Claude a task in the Control Room,
-- start the GoMax watcher agent on GitHub right away (instead of waiting for its 2-hourly run).
-- Needs the Vault secret 'github_dispatch_token' (fine-grained GitHub token: this repo only, Actions read/write).
create extension if not exists pg_net;

create or replace function public.kick_watcher() returns trigger
language plpgsql security definer set search_path = public, extensions as $$
declare tok text; why text;
begin
  if new.collection in ('posts','aiReels') and new.data->>'status' = 'changes'
     and (tg_op = 'INSERT' or coalesce(old.data->>'status','') <> 'changes' or old.data->>'changeNote' is distinct from new.data->>'changeNote') then
    why := 'change request';
  elsif new.collection in ('posts','aiReels','ideas') and new.data->>'threadPending' = 'true'
     and (tg_op = 'INSERT' or coalesce(jsonb_array_length(old.data->'thread'),0) <> coalesce(jsonb_array_length(new.data->'thread'),0)) then
    why := 'message in Talk to Claude';
  elsif new.collection = 'ideas' and tg_op = 'INSERT' then
    why := 'new idea';
  elsif new.collection = 'tasks' and tg_op = 'INSERT' and new.data->>'owner' = 'Claude' then
    why := 'task for Claude';
  elsif new.collection = 'fixApprovals' then
    why := 'fix decision';
  else
    return new;
  end if;
  -- don't react to the agents' own writes (they use the secret key, which runs as service_role)
  if coalesce(auth.role(), '') = 'service_role' then return new; end if;
  select decrypted_secret into tok from vault.decrypted_secrets where name = 'github_dispatch_token' limit 1;
  if tok is null then return new; end if;
  perform net.http_post(
    url := 'https://api.github.com/repos/Sanidhiaitest/gomax_marketing_agent/actions/workflows/agents.yml/dispatches',
    headers := jsonb_build_object('Authorization','Bearer '||tok,'Accept','application/vnd.github+json',
                                  'X-GitHub-Api-Version','2022-11-28','User-Agent','gomax-control-room','Content-Type','application/json'),
    body := jsonb_build_object('ref','main','inputs',jsonb_build_object('agent','watcher')));
  insert into public.docs (collection,id,data) values ('meta','agent',jsonb_build_object('working',jsonb_build_array('Watcher: '||why),'lastNote','Claude is on it ('||why||')'))
    on conflict (collection,id) do update set data = public.docs.data || jsonb_build_object('working',jsonb_build_array('Watcher: '||why)), updated_at = now();
  return new;
exception when others then
  return new; -- never block a save because the kick failed
end $$;

drop trigger if exists kick_watcher on public.docs;
create trigger kick_watcher after insert or update on public.docs for each row
  when (new.collection in ('posts','aiReels','ideas','tasks','fixApprovals'))
  execute function public.kick_watcher();
