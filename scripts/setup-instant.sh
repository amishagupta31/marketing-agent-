#!/bin/bash
# ⚡ Instant agents: store a GitHub token so the Control Room can start the watcher right away.
# Run in Terminal: cd ~/Desktop/"Gomax content and marketing" && bash scripts/setup-instant.sh
set -e
cd "$(dirname "$0")/.."
echo "Paste the GitHub token (starts github_pat_...), it stays hidden, then press Enter:"
IFS= read -r -s TOK; echo
TOK=$(printf '%s' "$TOK" | sed $'s/\x1b\\[20[01]~//g' | tr -cd 'A-Za-z0-9_')
CODE=$(curl -s -o /dev/null -w '%{http_code}' -H "Authorization: Bearer $TOK" -H "Accept: application/vnd.github+json" \
  https://api.github.com/repos/Sanidhiaitest/gomax_marketing_agent/actions/workflows/agents.yml)
if [ "$CODE" != "200" ]; then echo "GitHub didn't accept this token (HTTP $CODE). Check: repo access = gomax_marketing_agent, Actions = Read and write."; exit 1; fi
echo "GitHub accepts the token."
SQL="do \$\$ begin
  if exists (select 1 from vault.secrets where name='github_dispatch_token') then
    perform vault.update_secret((select id from vault.secrets where name='github_dispatch_token'), '$TOK');
  else perform vault.create_secret('$TOK','github_dispatch_token','Starts GoMax agents from the Control Room'); end if; end \$\$;
select count(*) as stored from vault.secrets where name='github_dispatch_token';"
printf '%s' "$SQL" | scripts/sb_query.sh
unset TOK SQL
echo "Done. ⚡ Instant is on."
