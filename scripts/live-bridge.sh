#!/bin/bash
# Live bridge: while a Claude session is open on the Mac (VS Code), print one line for every new Control Room
# chat message / Make it / Schedule / cover request, so that Claude answers it right away with all its tools.
# Start it from Claude Code with the Monitor tool:  bash scripts/live-bridge.sh
cd "$(dirname "$0")/.."
seen=""
python3 scripts/cr.py beat "Claude is live on the Mac (VS Code): replies within a minute" >/dev/null 2>&1 || true
while true; do
  out=$(python3 scripts/cr.py pending 2>/dev/null || true)
  while IFS= read -r line; do
    [ -z "$line" ] && continue
    key=$(printf '%s' "$line" | shasum | cut -c1-12)
    case " $seen " in *" $key "*) ;; *) echo "PENDING $line"; seen="$seen $key";; esac
  done <<< "$out"
  sleep 15
done
