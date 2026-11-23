-- Only emails on the team list (public.members) can create a login.
create or replace function public.only_members_signup() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from public.members where lower(email) = lower(new.email)) then
    raise exception 'This email is not on the GoMax team list';
  end if;
  return new;
end $$;
drop trigger if exists only_members_signup on auth.users;
create trigger only_members_signup before insert on auth.users for each row execute function public.only_members_signup();
