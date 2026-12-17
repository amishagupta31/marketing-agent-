# Plugin and Integration Reuse Map

**Date:** 2026-12-17  
**Scope:** All third-party and first-party integrations present in the existing Control Room. Documents what is already wired up, what can be reused for new features, and what cannot be changed.

---

## 1. Supabase (Database + Auth + Realtime + Storage)

**Library:** `@supabase/supabase-js@2.45.4` via CDN  
**CDN URL:** `https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.45.4/dist/umd/supabase.min.js`  
**Configuration:** Loaded in `cr-shim.js` with publishable anon key

### Authentication
| Feature | Already wired | Reusable as-is |
|---|---|---|
| Email + password sign in | Yes | Yes |
| Email + password sign up | Yes | Yes |
| Password reset by email | Yes | Yes |
| `auth.onAuthStateChange` | Yes | Yes |
| Sign out | Yes | Yes |
| OAuth / magic link | No | Must add if needed |

### Database (via `window.claude.use("db")`)
| Operation | Available | Notes |
|---|---|---|
| `get()` on a collection | Yes | Loads whole collection into cache |
| `onSnapshot(cb)` | Yes | Live Postgres changes subscription |
| `update(patch)` | Yes | Calls `doc_merge` RPC (server-side merge) |
| `set(obj)` | Yes | Upsert |
| `add(obj)` | Yes | Insert with UUID |
| `delete()` | Yes | Hard delete |
| Cross-workspace queries | No | Filtered to `state.biz` by `applyBiz()` |
| Service-role operations | No (browser only) | Only in Vercel API functions |

**Reuse for admin panels:** All read operations work immediately. Writes are constrained by RLS to the user's workspace. For admin writes (create workspace, invite), call a Vercel API endpoint that uses the service-role key server-side.

### Realtime
One channel `docs-live` on `postgres_changes` for `public.docs`. 

**Reuse:** Cannot open a second channel on the same table safely (would double-fire listeners). New collections added to `public.docs` are automatically covered. For tables outside `public.docs` (e.g. `workspace_invitations`), a second channel can be opened without conflict:
```javascript
const adminChannel = sb.channel("admin-live")
  .on("postgres_changes", { event: "*", schema: "public", table: "workspace_invitations" }, cb)
  .subscribe()
```

### Storage (`window.claude.use("assets")`)
| Feature | Available |
|---|---|
| Upload file to `attachments` bucket | Yes |
| Get public URL | Yes |
| List files in folder | No (not wired in shim) |
| Delete file | No (not wired in shim) |

**Reuse:** Upload and URL work for any new panel. List/delete must be added to `cr-shim.js` if needed — but that file must not be modified per current constraints.

---

## 2. Anthropic / Claude AI

**Entry point:** `control-room/api/reply.js` (Vercel serverless)  
**Model:** Claude claude-sonnet-4-6 (as of audit date)  
**Integration pattern:** Browser POSTs to `/api/reply` with the current thread context; server calls Anthropic API and returns reply

### What is wired
| Feature | Available |
|---|---|
| AI reply to inbox threads | Yes (`threadPending = true` → auto-trigger) |
| Nudge agent via GitHub dispatch | Yes (`/api/nudge`) |
| System prompt customization | In `api/reply.js` only |
| Streaming response | No — sync response only |

### Reuse for admin panels
- `/api/reply` can be called from any new panel to get AI-generated summaries, suggestions, or analysis.
- For admin-specific AI features (e.g., workspace health summary), extend `api/reply.js` to handle a new `context` parameter, or add `api/admin-ai.js`.
- The browser-side auto-nudge pattern (`needsClaude()` → debounced `/api/nudge`) is reusable by adding new doc types to the `needsClaude()` check.

---

## 3. Meta / Instagram Graph API

**Entry point:** `control-room/api/ig.js`  
**API version:** Graph v23.0  
**Actions:** `upconnect`, `upcheck`, `start`, `publish`, `fetchaccounts`, `fetchinsights`

### What is wired
| Action | Purpose |
|---|---|
| `upconnect` | Returns Instagram OAuth URL |
| `upcheck` | Checks connection status |
| `start` | Processes OAuth callback, stores token |
| `publish` | Posts reel/image immediately |
| `fetchaccounts` | Gets connected IG accounts |
| `fetchinsights` | Gets reach, impressions, followers |

### Reuse for admin panels
- `fetchaccounts` and `fetchinsights` can be called from a Business Admin panel to show account health.
- Token refresh and account switching already handled in `ig.js`.
- For multi-workspace: `ig.js` now has `workspace_id` in the `ig_connections` table (B-04 fix applied). Each workspace has its own IG connection.

---

## 4. GitHub Actions

**Entry point:** `control-room/api/nudge.js` → `workflow_dispatch` on `agents.yml`  
**Workflow file:** `.github/workflows/agents.yml` (6 agents, scheduled + dispatch)

### What is wired
| Feature | Available |
|---|---|
| Wake agent via Control Room button | Yes |
| Scheduled agents (nightly, etc.) | Yes |
| `control-room-inbox.yml` (apply inbox changes) | Yes |

### Reuse for admin panels
- An admin "Run Agent Now" button can call `/api/nudge` with a specific agent name parameter.
- No new GitHub Actions integration needed for admin panels.
- **Keep GitHub Actions off in repo copies** (existing constraint — see CLAUDE.md).

---

## 5. Google Fonts

**Fonts loaded:**
```html
<link href="https://fonts.googleapis.com/css2?family=Figtree:ital,wght@0,300..900;1,300..900&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">
```

**Reuse:** Already global. All new panels automatically use Figtree and Instrument Serif. No additional loading needed.  
**Do not:** Load a different font family. This would break visual consistency.

---

## 6. Web Speech API (Voice Dictation)

**Entry point:** `window.claude.use("dictation")` in `cr-shim.js`  
**Languages:** English + Hindi (toggled by locale selector)

### What is wired
| Feature | Available |
|---|---|
| `start(cb)` | Begin recognition |
| `stop()` | End recognition |
| Language stored in `localStorage["cr_lang"]` | Yes |
| Transcript returned via callback | Yes |

**Reuse:** The `dictation` API can be called from any new panel that has a text input (e.g., admin notes field, workspace description). No changes needed.

---

## 7. `crypto.randomUUID()`

**Use:** ID generation for new documents  
**Availability:** Native browser API, no library needed  
**Reuse:** Already used in `cr-shim.js` for `db.collection().add()`. All new panel document creation goes through the same `add()` method.

---

## 8. `navigator.share` (Mobile Web Share API)

**Use:** Share files/links on mobile  
**Check:** `navigator.canShare(files)` before calling  
**Reuse:** Available from any panel. Use for sharing workspace invite links or export reports.

---

## 9. `localStorage`

| Key | Value | Owned by |
|---|---|---|
| `cr_biz` | Current workspace ID | cr-shim.js |
| `cr_acc` | Current account filter | cr-shim.js |
| `cr.plat` | Current platform (IG/YT/WA) | index.html |
| `cr_lang` | Dictation language | cr-shim.js |

**Reuse:** New panels can read and write `localStorage` freely. Avoid key collisions — use `cr_` prefix for new keys.

---

## 10. What Cannot Be Reused (Current Constraints)

| Item | Reason |
|---|---|
| `cr-shim.js` internals | File must not be modified |
| Service-role Supabase key | Never in browser — Vercel API only |
| Supabase `public.members` direct write | RLS restricts writes to owners |
| `ig_connections` direct browser write | Service-role needed for connection setup |
| New storage bucket creation | Requires Supabase admin |
| Adding new RLS policies | Requires migration (Phase 2) |

---

## 11. Summary: Integration Reuse Matrix

| Integration | Panel: Platform Admin | Panel: Business Admin | Panel: New Content Tab |
|---|---|---|---|
| Supabase DB (read) | Yes | Yes | Yes |
| Supabase DB (write, own workspace) | Yes | Yes | Yes |
| Supabase DB (write, all workspaces) | Via Vercel API | No | No |
| Supabase Realtime | Yes (new channel) | Yes | Yes |
| Supabase Auth | Already running | Already running | Already running |
| Anthropic AI | Via `/api/reply` | Via `/api/reply` | Via `/api/reply` |
| Instagram Graph | Via `/api/ig` | Via `/api/ig` | Via `/api/ig` |
| GitHub Actions | Via `/api/nudge` | Via `/api/nudge` | Via `/api/nudge` |
| Google Fonts | Automatic | Automatic | Automatic |
| Web Dictation | Yes | Yes | Yes |
| Web Share | Yes | Yes | Yes |
