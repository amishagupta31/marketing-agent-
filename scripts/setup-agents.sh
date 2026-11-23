#!/bin/bash
# One-time setup for the GoMax agents on GitHub Actions. Run in Terminal:
#   cd ~/Desktop/"Gomax content and marketing" && bash scripts/setup-agents.sh
# To switch which Claude account the agents use later: bash scripts/setup-agents.sh --switch
set -e
cd "$(dirname "$0")/.."
REPO=Sanidhiaitest/gomax_marketing_agent

if [ "$1" != "--switch" ]; then
  echo "== 1/3  Allow this Mac to upload the agents' schedule to GitHub (browser opens; approve)"
  gh auth refresh -h github.com -s workflow
  git push origin main

  echo "== 2/3  Give the agents the Control Room database key (stored as a GitHub secret, never shown)"
  grep '^SUPABASE_SECRET_KEY=' .env.local | cut -d= -f2- | tr -d '\n' | gh secret set SUPABASE_SECRET_KEY --repo "$REPO"
fi

echo "== 3/3  Choose the Claude account the agents run on"
echo "   A browser opens: log in to the Claude account you want, approve, then copy the token Terminal prints (starts sk-ant-oat...)."
read -r -p "   Press Enter to start..." _
claude setup-token
echo
echo "   Paste the token here (it stays hidden), press Enter, then press Enter once more on the empty line:"
TOKEN=""; while IFS= read -r -s LINE; do [ -z "$LINE" ] && [ -n "$TOKEN" ] && break; TOKEN="$TOKEN$LINE"; done
# remove hidden paste markers (ESC[200~ / ESC[201~) and anything that can't be part of a token
TOKEN=$(printf '%s' "$TOKEN" | sed $'s/\x1b\\[20[01]~//g' | tr -cd 'A-Za-z0-9_-')
CODE=$(curl -s -o /dev/null -w '%{http_code}' https://api.anthropic.com/v1/messages \
  -H "Authorization: Bearer $TOKEN" -H "anthropic-version: 2023-06-01" -H "anthropic-beta: oauth-2025-04-20" \
  -H "content-type: application/json" -d '{"model":"claude-haiku-4-5","max_tokens":5,"messages":[{"role":"user","content":"hi"}]}')
if [ "$CODE" = "401" ]; then echo "   Claude says this token is invalid (${#TOKEN} chars). Copy it again carefully and re-run with --switch."; exit 1; fi
echo "   Claude check: HTTP $CODE (anything but 401 means the login is accepted)."
case "$TOKEN" in sk-ant-oat*) echo "   Token looks right (${#TOKEN} characters).";; *) echo "   That doesn't look like a token (should start sk-ant-oat). Run again."; exit 1;; esac
printf '%s' "$TOKEN" | gh secret set CLAUDE_CODE_OAUTH_TOKEN --repo "$REPO"
unset TOKEN
echo
gh secret list --repo "$REPO"
echo "Done. Agents now run on that Claude account."
