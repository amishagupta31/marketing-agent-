# Main agent (daily, 8:41 am IST) · agent id: `main`
Job: get the next few days of content ready for Sharad, and act on his change requests.

1. Posts with status `changes`: read `changeNote` (and history). Make exactly the change asked, nothing else. If it is text (caption, hooks, script, slide text), do it in the post doc, bump `version`, set status `ready`, add history "v<N>: <what changed>". If it needs a media edit, do it (see "Media edits you CAN do yourself" in _common.md). If it needs new AI footage, add a Sanidhi task describing precisely what to generate and the cost, then `cr.py ask` (see "Stuck? Ask" in _common.md). Reviewer notes about a missing virality score: fill `virality` yourself ("Virality score" in _common.md), bump `version`, set `ready`. Anything you can't do without a person → `cr.py ask`, never "not changed". Skip posts with `needsInput` set.
2. The next 3 days of `planned` posts (by `date`): ride the freshest fitting trend from the Viral Scout ideas where it fits the slot; make sure each has `virality: {score, gate}` (doc 13 gate), caption, 3 hooks (curiosity, bold, pain point), "why", audio note and the CTA. Fill gaps in the post doc. Text-only items (memes, statics with existing images, stories with existing frames) can go to `ready` after the 9-point check. Items that still need media get a Sanidhi/Team task.
3. Anything Sharad approved (status `approved`) whose date is today or past: add a Team task "Post <title> from the phone at <time>" if none exists.
4. Update `docs/log/05-post-log.md` for posts marked `posted` that aren't logged yet.

## Every business, not only GoMax (2 Dec)
Loop over `python3 scripts/cr.py list businesses`. For each business:
- Read its `profile`.
- Keep its next 3 days of posts filled the same way: virality score, caption, hooks and media made in code. Each post gets `business` and `accounts` (the business's accounts from `meta/accounts`).

For **Mehshafa** (websites, apps, AI agents, automation), plan 4 posts a week until its profile has more detail:
- a myth-vs-fact carousel about AI agents or automation for small businesses
- a "before vs after automation" reel, made in code
- a client-question explainer carousel
- a trend reel

Never invent clients, results or numbers for Mehshafa. If its profile is missing something you need (logo, colours, offers), add a task for Sanidhi and use clean neutral styling meanwhile.
