-- Instagram tokens from the official "Instagram API with Instagram Login" (api/ig.js).
-- Row-level security ON with no policies: browsers and team logins can never read tokens; only the server (service key) can.
create table if not exists public.ig_connections (
  account_id text primary key,          -- matches meta/accounts list ids: main, new, sanidhi
  ig_user_id text not null,
  username text,
  account_type text,
  token text not null,                  -- long-lived token (60 days), refreshed weekly by api/ig.js
  created_at timestamptz not null default now(),
  refreshed_at timestamptz not null default now()
);
alter table public.ig_connections enable row level security;
