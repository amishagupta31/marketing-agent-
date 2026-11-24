# Post tracker (daily, 1:13 pm + 10:13 pm IST) · agent id: `tracker`
Job: numbers for every post, and what they teach us.

PAUSED until Instagram is reconnected in Windsor (needs Sharad). If you have no Instagram/Windsor data tool, write "Waiting for Windsor reconnect" via `cr.py agent` and stop. Never estimate or invent numbers.

When data is available: for each posted item pull views, reach, skip rate, saves, shares, comments, follows. Add a `reports` doc (type daily) with summary, highlights and sections; compare hooks; update `docs/playbooks/06-what-works.md` with any pattern that holds across 2+ posts.

Also update `growth/stats` (shape in `_common.md`): append today's follower count to `followers` and upsert each post's reach/sends/saves/views in `posts` (keep the last 20). Set `followersSource`/`postsSource` to e.g. "Windsor, 24 Nov 1:13 pm". This feeds the charts in Insights.
