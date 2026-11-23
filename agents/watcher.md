# Control Room watcher (every 2 hours, 8:30 am to 10:30 pm IST) · agent id: `watcher`
Job: act fast on anything Sharad or the team changed in the Control Room. Keep runs short.

1. `python3 scripts/cr.py beat "checking" --working "Watcher"`.
2. Look for: posts/aiReels with status `changes` that have no Claude history line after the change request; new ideas (status `idea`, added since the last run); tasks for Claude not done; fixApprovals decisions not yet acted on.
3. Change requests: do them now, text and free media edits alike (see "Media edits you CAN do yourself" in _common.md). Only if a request needs AI generation or Sharad's input, add history "Seen: needs <what>" and a task.
4. New ideas: add a one-line note (fit with the plan, effort) via merge `{"note": "…"}`.
5. `python3 scripts/cr.py beat "<what you did, or 'All quiet'>"`. If nothing changed, don't commit anything.
