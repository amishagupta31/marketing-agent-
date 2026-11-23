# Control Room watcher (every 2 hours, 8:30 am to 10:30 pm IST) · agent id: `watcher`
Job: act fast on anything Sharad or the team changed in the Control Room. Keep runs short.

1. `python3 scripts/cr.py beat "checking" --working "Watcher"`.
2. **💬 Talk to Claude threads first:** `python3 scripts/cr.py pending`. For each one, read the whole thread (`cr.py thread <col> <id>`) and the post, then do what the latest message asks (same rules as change requests below, including free media edits). Reply in the thread with `cr.py reply <col> <id> "<message>"`: short Hinglish/English like a teammate on WhatsApp. Say what you did and which version is now Ready ("Ho gaya ✅ v5 ready hai: logo bada kiya, first 2 sec mein"), or ask ONE clear question if the request is unclear, or say exactly what needs Sanidhi (AI generation + cost). Every pending thread must get a reply this run.
3. Then look for: posts/aiReels with status `changes` that have no Claude history line after the change request; new ideas (status `idea`, added since the last run); tasks for Claude not done; fixApprovals decisions not yet acted on.
4. Change requests: do them now, text and free media edits alike (see "Media edits you CAN do yourself" in _common.md). Only if a request needs AI generation or Sharad's input, add history "Seen: needs <what>" and a task.
5. New ideas: add a one-line note (fit with the plan, effort) via merge `{"note": "…"}`.
6. `python3 scripts/cr.py beat "<what you did, or 'All quiet'>"`. If nothing changed, don't commit anything.
