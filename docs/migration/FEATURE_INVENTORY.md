# Feature inventory (Phase 0 audit)

Audited 17 Dec 2026 on `main` @ `6b22082`. Evidence labels: see CURRENT_ARCHITECTURE.md.
Status values: Working, Partially working, Broken, Experimental, Unknown. A status is only "Working" or "Broken" when there is evidence; otherwise it is "Unknown".

## Summary

| Status | Count |
|---|---|
| Working | 7 |
| Partially working | 3 |
| Broken | 5 |
| Experimental | 3 |
| Unknown | 24 |
| **Total** | **42** |

"Unknown" is high on purpose: most UI features were not exercised against production in this audit (no live login was used). PHASE 1 turns each into Working or Broken with a staging test.

## Inventory

Column key: **API** = API dependencies, **DB** = database dependencies, **Ext** = external integrations.

| # | Feature | File / module | API | DB | Ext | Status | Evidence | User-facing behaviour | Migration requirement | Regression test |
|---|---|---|---|---|---|---|---|---|---|---|
| F01 | Site and page delivery | `control-room/index.html`, `new.html`, `vercel.json` | none | none | Vercel | Working | [live] `/` and `/new` return 200 | Control Room loads | Keep serving until new UI reaches parity; keep `index.html` = `new.html` | HTTP 200 on `/`, `/new`; page script parses |
| F02 | Old design at `/old` | `old.html` (missing) | none | none | Vercel | Broken | [live] `/old` returns 404; file not in repo; CLAUDE.md says it exists | Old design not reachable | Decide: restore or retire (needs owner decision) | HTTP check |
| F03 | Media serving | `control-room/media/`, rewrite `/m/*` | none | `posts.media` paths | Vercel | Working | [live] `/m/logo.png` 200 | Thumbnails, videos, downloads | Map every `media/...` path before moving files to Storage | Every `posts.media.*` path resolves 200 |
| F04 | Email + password sign-in | `cr-shim.js` loginForm | Supabase Auth | `members` | Supabase | Unknown | [live] 1 confirmed auth user (owner); not exercised | Login gate, sign out | Preserve users; map `members.role` to workspace roles | Sign in, wrong password, non-member blocked |
| F05 | First-time password (sign-up) limited to team list | `cr-shim.js`, `supabase/signup_guard.sql` | Supabase Auth | `members`, trigger `only_members_signup` | Supabase | Unknown | [live] trigger deployed; behaviour not exercised | "Set your password" for listed emails | Replace with invitations; see SECURITY_AUDIT S02 | Non-member sign-up rejected; member sign-up allowed |
| F06 | Password reset | `cr-shim.js` forgotForm, newPassForm | Supabase Auth | none | Supabase email | Unknown | [code] redirect URL allow-list not visible | Reset email and new password | Add every new domain to Auth redirect URLs | Reset flow end to end on staging |
| F07 | Team roles: owner vs team | `schema.sql` `is_owner`, `can_write` | none | `members`, RLS | Supabase | Working | [live] policies and functions deployed as in repo | Only owner can approve, set goal | Map to Owner/Admin/Manager/Editor/Viewer | Team user cannot write approvals |
| F08 | Live updates across devices | `cr-shim.js` live() | Supabase Realtime | `docs` in `supabase_realtime` | Supabase | Unknown | [live] publication includes `public.docs`; not exercised | Changes appear without reload | Keep Realtime or replace with polling; scope per workspace | Two sessions see each other's change |
| F09 | Inbox (what needs you) | `index.html` needsYou, inboxTile | none | posts, approvals, tasks, ideas | none | Unknown | [code]; UI tested offline on fix branch only | Prioritised action cards | Rebuild per workspace | Card order for ready/changes/tasks |
| F10 | Calendar | `index.html` | none | posts | none | Unknown | [code] | Posts by date, mark posted | Port | Post appears on its date |
| F11 | Content list and post detail | `index.html` | none | posts, approvals | none | Unknown | [code]; offline test on fix branch | Groups by status, detail tabs (preview, chat, cover, history) | Port; keep status model | Each status renders in the right group |
| F12 | Approve exact version | `index.html` approve; RLS | none | approvals `{decision, version}` | none | Working | [live] RLS owner-only on approvals; 16 approval rows | Owner approves; new version needs new approval | Preserve history; version-bound approvals | Approval invalid after version bump |
| F13 | Request changes | `index.html` requestChanges | `/api/nudge` | posts.status=changes, changeNote | GitHub | Partially working | [live] 14 posts in `changes`; 13 stuck since 12 Dec (bug fixed on branch, not merged) | "Claude is fixing it" | Job queue with visible states incl. "needs input" | Change request creates a job and a visible state |
| F14 | Talk to Claude (post chat) | `index.html` threadSend, `cr-shim.js` nudge | `/api/reply`, `/api/nudge` | posts/ideas/aiReels.thread, threadPending | Anthropic, GitHub | Unknown | [unknown] `ANTHROPIC_API_KEY` on Vercel not visible | Instant reply, agent picks up media work | Provider abstraction; usage tracking | Reply written once; message sent mid-reply kept |
| F15 | Instant reply function | `api/reply.js` | Anthropic Messages | docs via user JWT | Anthropic | Unknown | [live] GET 405 (deployed); key presence unknown | Reply in seconds | Port to backend; per-workspace keys and limits | 401 without login; skipped when nothing new |
| F16 | Wake agent function | `api/nudge.js` | GitHub dispatch | none | GitHub | Unknown | [live] deployed (GET 405); token presence unknown | Agent starts within minutes | Replace with job queue | 401 without login; cooldown |
| F17 | Instant DB trigger | `supabase/instant_trigger.sql` | GitHub dispatch via pg_net | trigger `kick_watcher`, Vault | GitHub | Broken | [live] trigger deployed but Vault has no `github_dispatch_token`, so it exits early | none visible | Replace with queue insert | Change request enqueues a job |
| F18 | Scheduled agents (main, reviewer, watcher, scout, planner) | `agents.yml`, `agents/*.md` | GitHub, Claude Code | docs via `cr.py` (secret key) | Claude subscription | Partially working | [live] agent commits until 14 Dec; stuck-post deadlock (F13); Actions logs not accessible | Plans, posts, reviews, fixes | Move to workers with per-workspace scope | Each agent run against staging data |
| F19 | Post tracker agent | `agents/post-tracker.md` | Windsor | growth | Windsor | Experimental | [code] paused in `agents.yml` and agent file | Insights numbers | Replace with Instagram Insights API | n/a until enabled |
| F20 | Inbox file workflow | `control-room-inbox.yml`, `apply_inbox.py` | GitHub | docs (secret key) | GitHub | Working | [live] HEAD is "Control Room inbox applied" 15 Dec; 117 applied files | Changes from any Claude land in the DB | Keep until agents move; then retire | Sample inbox file applied on staging |
| F21 | `cr.py` CLI | `scripts/cr.py` | Supabase REST | docs | Supabase | Working | [code] compiles; used by agents and inbox (F20) | n/a (internal) | Keep as compatibility layer | Each command on staging |
| F22 | Live bridge (Mac) | `scripts/live-bridge.sh` | Supabase via cr.py | docs | Claude Code | Unknown | [doc] Mac-only (`shasum`) | Fast answers when Mac session open | Retire after workers exist | n/a |
| F23 | Ideas: add, make, schedule, later, restore | `index.html` | `/api/nudge` | ideas | GitHub | Unknown | [code] | Idea board, "Make it" | Port | Each idea action writes expected status |
| F24 | Tasks / to-dos | `index.html` | none | tasks | none | Unknown | [code] | Add, tick, delete | Port | Toggle done persists |
| F25 | Insights and goal | `index.html` | none | growth, meta/goal | none | Unknown | [code]; data source (F19) paused | Charts, follower goal | Port; real data source | Chart renders with stats |
| F26 | Covers (ask, approve, changes, download) | `index.html` | `/api/nudge` | posts.cover, approvals `<id>__cover` | none | Unknown | [code] | Cover review flow | Port | Cover approval stored separately |
| F27 | AI reels board | `index.html` | none | aiReels, aiApprovals | none | Unknown | [code] | AI reel projects and approvals | Port | Approve AI reel |
| F28 | YouTube / WhatsApp copy helpers | `index.html` copyYt, copyWa, ytUploaded, waSent | none | posts.youtube, posts.whatsapp | none (manual) | Unknown | [code] | Copy texts, mark uploaded or sent | Port; API publishing is new scope | Marks persist |
| F29 | Multi-business switcher | `index.html` saveBiz, `businesses` | none | businesses, posts.business, meta/accounts | none | Partially working | [live] 2 businesses; only 9/118 posts tagged | Switch GoMax / Mehshafa | Real workspaces; manual mapping of untagged rows | Each business shows only its items |
| F30 | Feedback attachments | `cr-shim.js` assets, `/_blob/*` | Supabase Storage | bucket `attachments` | Supabase | Unknown | [live] bucket exists, public, 0 objects | Attach photo or video to feedback | Private, workspace-scoped storage | Upload, then view via signed URL |
| F31 | Voice dictation | `cr-shim.js` dictation | Browser Speech API | none | none | Unknown | [code] | Mic button, Hindi default | Port | Manual on Chrome and iPhone |
| F32 | Instagram connect (Meta login) | `api/ig.js` start/callback | Meta Graph v23.0 | `ig_connections`, meta/accounts | Meta | Broken | [live] service_role has no SELECT/INSERT on `ig_connections` (error 42501); no account connected | Settings, Connect | Fix grants; per-workspace social accounts; encrypted tokens | Connect on staging Meta app |
| F33 | Instagram "Post now" | `api/ig.js` publish | Meta Graph | ig_connections, posts, approvals | Meta | Broken | [live] depends on F32 | Owner publishes approved post | Same as F32 | Publish to a test account |
| F34 | Instagram via Upload-Post | `api/ig.js` upconnect/upcheck/publish | Upload-Post API | meta/accounts.provider | Upload-Post | Experimental | [live] no account uses provider `uploadpost`; key presence unknown | Alternative connect | Decide keep or drop | n/a |
| F35 | Scheduled auto-publish (`due`) | `api/ig.js` due | Meta / Upload-Post | posts, approvals | Meta | Experimental | [code] no caller exists; rule 13 forbids auto-posting | none | Keep off unless the owner decides | Must not run without explicit enable |
| F36 | AI video and images | Mac: flow-mcp + Google Flow | Flow website | none | Google (personal account) | Unknown | [doc] not in repo; Mac only | Media in posts | Phase 5 provider (Veo API) | n/a |
| F37 | Voice-over | `scripts/voice/say.py` (Kokoro), ElevenLabs connector | ElevenLabs (via claude.ai) | none | ElevenLabs | Unknown | [code] Kokoro blocked on this audit PC by Smart App Control | Voice in reels | Phase 5 provider | Voice check (`scripts/qa/voice_check.py`) |
| F38 | Render scripts | `scripts/render/*`, `campaigns/*/scripts` | none | none | ffmpeg, Chromium | Unknown | [code] Python compiles not checked for all; 2 files hard-code `/Users/sanidhi` | Reels, carousels, covers | Containerise in worker | Golden-output render per template |
| F39 | Automated UI test | `scripts/test/ui-test.js` | none | `scripts/test/data.json` (missing) | jsdom | Broken | [code] hard-coded Mac path; data file not in repo | n/a | Replace with portable tests | n/a |
| F40 | Links page generator | `scripts/make-links-page.py` | none | none | none | Unknown | [code] writes to the Mac desktop | n/a | Keep local | n/a |
| F41 | Export import | `scripts/import_export.py` | Management API | docs | Supabase | Unknown | [code] | n/a | Reuse for staging seed | Round-trip on staging |
| F42 | Data export snapshot | `data/export/*.json` | none | mirror of docs | none | Working | [live] files present; counts close to live (posts 118 = 118) | n/a | Use as staging seed only; contains client data | n/a |

## Features that must stay unchanged during migration
F01, F03, F04, F07, F12, F13, F14, F18, F20, F21, F29: the team uses these daily. No new code may change their behaviour until the replacement passes the same regression test.

## Not verified and why
- Vercel environment variables (`ANTHROPIC_API_KEY`, `GITHUB_DISPATCH_TOKEN`, `META_APP_SECRET`, `UPLOAD_POST_API_KEY`, `CRON_SECRET`): no Vercel access. A harmless probe of the live API was not run.
- GitHub Actions run history and secrets: no access to the client repo's Actions.
- The Mac setup (flow-mcp, connectors, `gomax/` originals): not in the repo.
