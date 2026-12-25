-- Atomic publish claim for the Control Room backend.
-- Additive: creates two functions, changes no table, no row and no policy.
-- Run once on staging, then on production, before the new backend publishes.
--
-- Why: two publish requests for the same post and account (owner's "Post now"
-- and the scheduler's due sweep, or a double tap) could both pass the approval
-- check and both send the reel. A single UPDATE ... WHERE is atomic in
-- Postgres, so exactly one caller can take the claim.
--
-- The claim lives in docs.data->'publishing'->><account> and expires after
-- p_ttl_seconds so a crashed publish cannot block the account for ever.

create or replace function public.claim_publish(
  p_id text, p_account text, p_version int, p_ttl_seconds int default 900
) returns jsonb
language plpgsql security definer set search_path = public as $$
declare claimed_row jsonb;
begin
  update public.docs
     set data = jsonb_set(
           coalesce(data, '{}'::jsonb) || jsonb_build_object(
             'publishing', coalesce(data->'publishing', '{}'::jsonb)),
           array['publishing', p_account],
           jsonb_build_object('at', to_jsonb(now()), 'version', to_jsonb(p_version)),
           true),
         updated_at = now()
   where collection = 'posts'
     and id = p_id
     -- not published on this account already
     and (data->'published'->p_account) is null
     -- still the exact version that was approved
     and coalesce(nullif(data->>'version', '')::int, 1) = p_version
     -- nobody else holds a live claim
     and (
       (data->'publishing'->p_account) is null
       or (data->'publishing'->p_account->>'at') is null
       or ((data->'publishing'->p_account->>'at')::timestamptz)
            < now() - make_interval(secs => greatest(p_ttl_seconds, 1))
     )
  returning data into claimed_row;

  return jsonb_build_object('claimed', claimed_row is not null);
end $$;

create or replace function public.release_publish_claim(p_id text, p_account text)
returns boolean
language plpgsql security definer set search_path = public as $$
declare hit boolean;
begin
  update public.docs
     set data = data #- array['publishing', p_account],
         updated_at = now()
   where collection = 'posts'
     and id = p_id
     and (data->'publishing'->p_account) is not null;
  get diagnostics hit = row_count;
  return coalesce(hit, false);
end $$;

-- Server only. Browsers and team logins never call these.
revoke all on function public.claim_publish(text, text, int, int) from public, anon, authenticated;
revoke all on function public.release_publish_claim(text, text) from public, anon, authenticated;
grant execute on function public.claim_publish(text, text, int, int) to service_role;
grant execute on function public.release_publish_claim(text, text) to service_role;
