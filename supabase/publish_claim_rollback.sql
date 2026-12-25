-- rollback
-- Undo supabase/publish_claim.sql. Safe: removes only the two functions it added.
-- Any publish claim left in docs.data->'publishing' is inert data; this also clears it.
drop function if exists public.claim_publish(text, text, int, int);
drop function if exists public.release_publish_claim(text, text);
update public.docs set data = data - 'publishing'
 where collection = 'posts' and data ? 'publishing';
