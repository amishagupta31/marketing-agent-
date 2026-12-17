# Current data flow (Phase 0 audit)

Audited 17 Dec 2026 on `main` @ `6b22082`. Evidence labels: see CURRENT_ARCHITECTURE.md.

## 1. Read path (page load)

1. Browser loads `index.html`, the Supabase JS library and `cr-shim.js` from Vercel.
2. `cr-shim.js` restores the Supabase session or shows the login gate.
3. After login it reads `members` for the user's own row. No row: the page stays locked.
4. The page calls `db.collection(c).onSnapshot(...)`. The shim loads all rows of that collection (`select id,data from docs where collection = c`, limit 5000) and caches them.
5. It subscribes to Realtime `postgres_changes` on `public.docs` (all rows, all collections) and updates the cache.
6. When the tab becomes visible again it reloads every cached collection.
7. Media paths `media/...` in documents are rewritten to `m/...` and served by Vercel from the repo.

RLS decides what is returned: any member reads every row of `docs` [live].

## 2. Write paths

| Path | Who | Mechanism | Credential | Guard |
|---|---|---|---|---|
| Page edits | Owner, team | `docs` upsert or `doc_merge` RPC (shallow merge), delete | User JWT | RLS `can_write`: approvals, aiApprovals, fixApprovals, meta/goal owner-only |
| Instant reply | `/api/reply` | REST read + `doc_merge` | Caller's JWT | RLS (same as user) |
| Instagram | `/api/ig` | REST upsert with read-modify-write | Secret key | Code checks owner via `members`; RLS bypassed |
| Agents | GitHub Actions | `scripts/cr.py` merge/set/add/history/reply | Secret key | `cr.py` refuses protected collections (client-side only) |
| Inbox | GitHub Actions | `apply_inbox.py` -> `cr.py` | Secret key | Same `cr.py` guard |
| Mac session | Claude Code | `cr.py`, `sb_query.sh` (any SQL) | Secret key, access token | None beyond the person |
| DB trigger | Postgres | `kick_watcher` upserts `meta/agent` | Definer | Skips service_role writes |

## 3. Post lifecycle

```
 planned --(agent makes it)--> making --> ready --(owner)--> approved --(team posts / Post now)--> posted
                                            |                                                 \
                                            +--(owner: Request changes)--> changes --(agent)--> ready
                                                                                 \
                                                                                  (stuck: agent writes
                                                                                   "not changed")  <- bug F13
 any --> archived | paused
```

- `approvals/<postId>` = `{decision: "yes", version: N}`. A post is publishable only when `version` equals the post's current version (`api/ig.js approvedNow`).
- Live counts by status [live]: posted 31, archived 44, ready 19, changes 14, planned 7, paused 2, approved 1.

## 4. Chat and change request flow

1. The user sends a message (or a change request) from the page.
2. The shim writes the document with `threadPending: true` or `status: "changes"`.
3. Three wake-up paths, all best effort:
   - `/api/reply` (only for `threadPending`): Claude API answers in the thread; if media work is needed it sets `needs_agent` and dispatches the watcher. Depends on `ANTHROPIC_API_KEY` [unknown].
   - `/api/nudge` after 1.5 s: dispatches the watcher on GitHub. Depends on `GITHUB_DISPATCH_TOKEN` [unknown].
   - DB trigger `kick_watcher`: dispatches the watcher. **Inactive**: Vault holds no token [live].
4. Backstop: the hourly watcher cron runs `cr.py waiting`; when items wait it starts Claude Code, which reads the item, does the work, writes a new version and history, and commits media to git.
5. Vercel redeploys on push, so new media appears on the site.

## 5. Media flow

1. Claude on the Mac generates clips and images in Google Flow (browser automation) and voice in ElevenLabs or Kokoro.
2. ffmpeg and Playwright render the final reel or carousel (`scripts/render/*`).
3. Web copy goes to `control-room/media/` (under 20 MB), download copy to `control-room/media/full/`, poster as `_poster.jpg`.
4. `git push` to `main`, then the Vercel redeploy publishes the files.
5. The post document points at `media/<file>`.

Result: the repo pack is 2.46 GiB [live: `git count-objects`], and every media change is a full redeploy.

## 6. Instagram flow (as coded)

1. Owner taps Connect: `POST /api/ig?action=start` returns a Facebook OAuth URL with a signed `state` (HMAC with `META_APP_SECRET`, 15 min).
2. Meta redirects to `/api/ig?action=callback`; the function exchanges the code, finds the Instagram account and upserts `ig_connections`. **Fails today**: service_role has no privileges on that table [live].
3. "Post now": `POST /api/ig?action=publish` checks owner and exact-version approval, creates a media container, polls until FINISHED, publishes, writes `published` and history on the post.
4. `due` would publish all approved, due posts for accounts with `postedBy: "claude"`. Nothing calls it; repo rule 13 forbids auto-posting.

## 7. Data that leaves the system

| Destination | What | When |
|---|---|---|
| Anthropic API | Post context (title, caption, script, last 6 history lines) and the last 16 chat messages | Each chat message |
| GitHub | Workflow dispatch (no content) | Chat, change request |
| Meta / Upload-Post | Media URLs, caption | Publish |
| Google Flow, ElevenLabs | Prompts, scripts | Media generation on the Mac |
| Git repo | All media, all docs, `data/export` and `data/inbox` (client data) | Every commit |
