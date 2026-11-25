# Control Room test report (25 Nov 2026)

## How it was tested
- **APIs:** 19 scenarios run against `api/reply.js` and `api/nudge.js` with fake Supabase, Claude and GitHub. All pass.
  - No key, not signed in, wrong method, blocked collection, missing post, already answered.
  - Claude down, Claude not answering in JSON, caption rewrite, 30+ message chats, no GitHub token.
  - A second message sent while Claude is still thinking.
- **Live site:** both functions are deployed. GET → 405; POST without login → 401 for both.
- **Screens:** every tab at phone size (390 px) and desktop (1366 px), plus dark mode and a brand-new client with no data. Nothing runs off the screen.
- **Actions:** open a post, Cover tab download, send a chat, Approve, Make it, add and tick a to-do, "Make one like this", and a failed save (shows "You don't have permission to change this").
- **Config:** workflow YAML checked. Security rules read: only the owner login can write approvals; team logins can edit posts.

## Bugs found and fixed today
1. Phone: cards ran off the right edge (grid sizing). Fixed.
2. A chat message sent while Claude was replying could be lost (both wrote the whole chat). Reply now re-reads the chat before saving.
3. Posts with a single image (e.g. the Tau look) showed "No preview". Fixed.
4. Covers could only be downloaded after approval. Download is now there before approval too.
5. Vercel's default 10 s limit could cut off a Claude reply. Functions now get 60 s.
6. "Make one like this": the instant reply can't watch videos, so it now hands these to the agent.
7. The 15-minute GitHub check would have used up the free GitHub Actions minutes (private repo, about 2,000 a month). With instant replies it is now an hourly backup.
8. Items another session is already making (Pankha v8, Tau clips) would have been picked up again every hour. Now marked `claimedBy` and skipped.
9. Promises made in posts (e.g. "Kal answer pin karenge") had no to-do. There is now a follow-up rule in every agent.

## Where it can still fall apart (known risks)
| Risk | When it bites | Fix |
|---|---|---|
| Media lives in the git repo (≈570 MB now, growing ~100 MB a week) | In a few weeks: slow deploys, GitHub size warnings | Move media to Supabase Storage or Cloudflare R2 (developer task, ~1 day) |
| Agents run on GitHub Actions + one Claude subscription | More clients = more runs; weekly Claude limit already hit once | Proper job service (queue, retries, per-client keys) when 3–5 clients pay |
| Google Flow runs in the browser on Sanidhi's Mac | Mac asleep = no AI images/video | Use APIs (Veo via Google, Runway, Higgsfield) on each client's own account |
| One brand per Control Room (GoMax names, logo, rules and the 20K goal are built into the page) | Second client | Multi-client build (`clients` table, client switcher, per-client rules folder) |
| Team logins can edit or delete any post | A mistake by a team member | Tighten security rules: team = comment/chat only |
| No automatic Instagram posting or numbers | Every post is posted by hand; Insights empty until Windsor is connected | Windsor now; Meta app review later for direct posting |
| Instant replies cost money per message | Spam or very long chats | About ₹1–2 a reply at Sonnet 5.5 prices; add a daily cap per client |

## Still to test end to end (needs Sharad's login and keys)
- Send a chat on the live site → Claude's reply appears within seconds (needs `ANTHROPIC_API_KEY` in Vercel).
- Ask for a media change → the agent run starts within a minute (needs `GITHUB_DISPATCH_TOKEN` in Vercel).
