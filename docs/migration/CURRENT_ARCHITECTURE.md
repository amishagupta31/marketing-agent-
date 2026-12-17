# Current architecture (Phase 0 audit)

Audited: 17 Dec 2026, branch `main` at commit `6b22082` (15 Dec 2026), plus read-only checks of the live site and the live Supabase project.
The fix on branch `fix/needs-input-status` is not part of production and is not described here.

Evidence labels used in all audit files:
- **[live]** checked against production today (HTTP status, or a read-only database query).
- **[code]** read in the repository; behaviour not exercised.
- **[doc]** stated in repository docs only; not verified.
- **[unknown]** could not be checked (no access).

## 1. System at a glance

```
                        Team / owner (browser, phone)
                                   |
                                   v
   +---------------------- Vercel: gomax-control-room.vercel.app ----------------------+
   |  Static page  control-room/index.html (= new.html), ~1,280 lines, vanilla JS      |
   |  Data layer   control-room/cr-shim.js (Firestore-style API over Supabase)          |
   |  Rewrites     /m/* -> /media/*   /_blob/* -> Supabase Storage attachments          |
   |  Functions    /api/reply   /api/nudge   /api/ig        (Node, 60 s max)           |
   |  Media        control-room/media/  (~2.5 GB, committed to git)                     |
   +--------------------------+--------------------------------+-----------------------+
                              |                                |
              publishable key + user JWT            secret key (server only)
                              v                                v
   +---------------- Supabase project dmpyizhgwuogusqoftxr ----------------------------+
   |  public.docs (collection, id, data jsonb)   321 rows [live]                        |
   |  public.members (email, role owner|team)    1 row: 1 owner [live]                  |
   |  public.ig_connections (IG tokens)          not readable by service_role [live]    |
   |  RLS: docs read = member; write = can_write(); approvals owner-only [live]         |
   |  Triggers: only_members_signup (auth.users), kick_watcher (docs) [live]            |
   |  Realtime: publication includes public.docs [live]                                 |
   |  Storage: bucket attachments (public, 0 objects) [live]                            |
   |  Vault: empty (no github_dispatch_token) [live]                                    |
   +------------------------------------------+-----------------------------------------+
                                              ^
                                secret key (GitHub secret)
                                              |
   +---------- GitHub: Sanidhiaitest/gomax_marketing_agent (private) ------------------+
   |  agents.yml   claude-code-action@v1, CLAUDE_CODE_OAUTH_TOKEN, 6 agents on cron     |
   |  control-room-inbox.yml  applies data/inbox/*.json via scripts/apply_inbox.py      |
   |  Every push to main -> Vercel redeploy (Git integration) [doc]                     |
   +------------------------------------------+-----------------------------------------+
                                              ^
                                   git push (media, docs, posts)
                                              |
   +---------- Sanidhi's Mac (local only) ---------------------------------------------+
   |  Claude Code in VS Code + live-bridge.sh (answers Control Room chat)               |
   |  flow-mcp (~/flow-mcp) driving Google Flow website: Veo video, Nano Banana images  |
   |  ElevenLabs via claude.ai connector; Kokoro local TTS; ffmpeg; Playwright/Chrome   |
   |  scripts/render/* (80+ Python render scripts), gomax/ originals (git-ignored)      |
   +------------------------------------------------------------------------------------+

   External: Anthropic API (/api/reply), GitHub API (/api/nudge, DB trigger),
             Meta Graph API v23.0 + Upload-Post (/api/ig)
```

## 2. Components

| Component | Location | Runtime | Notes |
|---|---|---|---|
| Control Room page | `control-room/index.html`, identical copy `new.html` | Browser | Single file: HTML, CSS, JS. Tabs: Inbox, Calendar, Content, Ideas, Insights, Settings. Built originally as a claude.ai artifact; calls `window.claude.use(...)`. |
| Data/auth shim | `control-room/cr-shim.js` | Browser | Supabase JS client, email + password login, Firestore-like `db`, Realtime, Storage upload, speech dictation. Publishable key hard-coded (by design). |
| Vercel config | `control-room/vercel.json` | Vercel | `cleanUrls`, rewrites, function `maxDuration` 60 s. No cron. |
| `/api/reply` | `control-room/api/reply.js` | Vercel Node | Instant chat reply via Anthropic Messages API. Uses the caller's JWT (RLS applies). Model `ANTHROPIC_MODEL` or `claude-sonnet-5-5`. |
| `/api/nudge` | `control-room/api/nudge.js` | Vercel Node | Validates the user, then dispatches `agents.yml` (watcher) on GitHub. 45 s per-instance cooldown. |
| `/api/ig` | `control-room/api/ig.js` | Vercel Node | Actions `start`, `callback`, `publish`, `due`, `upconnect`, `upcheck`. Uses the Supabase secret key. |
| Database | `supabase/*.sql` | Supabase Postgres | One generic JSON document table plus members and Instagram tokens. |
| Agents | `.github/workflows/agents.yml`, `agents/*.md` | GitHub Actions | Claude Code with Bash/Read/Write/Edit/WebSearch/WebFetch, writes through `scripts/cr.py` with the secret key, commits to the repo. |
| Inbox | `.github/workflows/control-room-inbox.yml`, `scripts/apply_inbox.py` | GitHub Actions | Lets any Claude without the key change data by pushing a JSON file. |
| CLI | `scripts/cr.py` | Python 3 (any machine) | list, dump, get, merge, add, set, history, thread, reply, pending, waiting, agent, beat. Refuses approvals and `meta/goal` (client-side guard only). |
| SQL helper | `scripts/sb_query.sh` | bash + Management API | Runs arbitrary SQL with `SUPABASE_ACCESS_TOKEN`. |
| Live bridge | `scripts/live-bridge.sh` | Mac (bash, `shasum`) | Polls `cr.py pending`, prints new requests for the open Claude session. |
| Media pipeline | `scripts/render/`, `scripts/voice/say.py`, `scripts/qa/voice_check.py`, `campaigns/*/scripts` | Mac | ffmpeg, Playwright/Chromium, numpy, Pillow, librosa, OpenCV, kokoro-onnx. |
| Skills | `.claude/skills/gomax-*` | Claude Code | Instructions for creating, planning, engaging, Higgsfield video. |

## 3. Data model (as deployed)

Everything except logins and Instagram tokens is a JSON document in `public.docs`, keyed by `(collection, id)`.

| Collection | Rows [live] | Purpose |
|---|---|---|
| posts | 118 | Content items: status, version, media, caption, thread, history, business, accounts, published |
| ideas | 67 | Idea backlog and Viral Scout trends |
| tasks | 64 | To-dos for owner, team and Claude |
| reports | 35 | Agent reports |
| approvals | 16 | `{decision, version}` per post; owner-only write |
| agents | 6 | Agent status cards |
| aiReels | 4 | AI reel projects |
| meta | 4 | `accounts`, `agent`, `business`, `goal` (goal owner-only) |
| aiApprovals | 2 | Approvals for AI reels; owner-only |
| businesses | 2 | `gomax`, `mehshafa` profiles |
| growth | 2 | Follower and post stats |
| fixApprovals | 1 | Owner decisions on fixes; owner-only |

Multi-business today: a `business` field exists, but only 9 of 118 posts carry it (`gomax`); 109 have none [live]. Instagram accounts in `meta/accounts`: `main` (GoMax, team posts), `new` (GoMax, "claude posts"), `mehshafa` (Mehshafa, "claude posts"); none connected [live].

## 4. Where things actually execute

| Capability | Executes on | Portable today? |
|---|---|---|
| Page, login, data | Browser + Supabase | Yes |
| Instant chat reply | Vercel + Anthropic API | Yes, if key set [unknown] |
| Agent work (planning, captions, fixes, reviews) | GitHub Actions runner, Claude subscription token | Yes, tied to one subscription |
| AI video and images | Google Flow website, driven from the Mac | No: personal account + local browser |
| Voice | ElevenLabs via claude.ai connector, or Kokoro on the Mac | No: connector session / local |
| Editing and rendering | ffmpeg + Playwright on the Mac | Partly: scripts are portable, 2 hard-code `/Users/sanidhi/...` |
| Media hosting | Git repo -> Vercel static files | Yes, but 2.5 GB in git |
| Instagram publishing | Vercel `/api/ig` -> Meta / Upload-Post | Not working (see FEATURE_INVENTORY) |
