#!/bin/bash
# Run SQL on the GoMax Supabase project. Usage: scripts/sb_query.sh file.sql   (or pipe SQL on stdin)
# Needs SUPABASE_ACCESS_TOKEN in .env.local (git-ignored).
cd "$(dirname "$0")/.." && set -a && . ./.env.local && set +a
SQL=$( [ -n "$1" ] && cat "$1" || cat )
python3 -c 'import json,sys;print(json.dumps({"query":sys.stdin.read()}))' <<<"$SQL" | \
curl -s -X POST "https://api.supabase.com/v1/projects/dmpyizhgwuogusqoftxr/database/query" \
  -H "Authorization: Bearer $SUPABASE_ACCESS_TOKEN" -H "Content-Type: application/json" --data @-
echo
