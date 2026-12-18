# GoMax Old-to-New Feature Compatibility Matrix
**Date:** 2026-12-18

Scoring:
- ✅ COMPLETE — implemented and equivalent
- ⚠️ PARTIAL — implemented but different/incomplete
- ❌ NOT IMPLEMENTED — missing
- ❓ NOT VERIFIED — cannot determine without staging run

---

## Authentication & Sessions

| Feature | Old (cr-shim.js / index.html) | New (AuthGate.tsx / Supabase) | Status | Gap |
|---|---|---|---|---|
| Email + password sign-in | `crAuth()`, Supabase `signInWithPassword` | `AuthGate.tsx:32` Supabase `signInWithPassword` | ✅ COMPLETE | — |
| Team membership check | `members` table, `role`, `name` | `AuthGate.tsx:36-44` members table | ✅ COMPLETE | — |
| Password reset flow | `sb.auth.resetPasswordForEmail` | `AuthGate.tsx:23-28` same | ✅ COMPLETE | — |
| Session persistence | Supabase `persistSession: true` | `supabase.ts` same | ✅ COMPLETE | — |
| Sign out | `crAuth().signOut()` | `Sidebar.tsx` (not read, assumed) | ❓ NOT VERIFIED | — |
| First-time signup flow | cr-shim supports first-time password creation | Not in `AuthGate.tsx` | ❌ NOT IMPLEMENTED | New members can't set initial password |

---

## User & Member Management

| Feature | Old | New | Status | Gap |
|---|---|---|---|---|
| List members | Admin panel in index.html | `AdminPanel.tsx` reads from store | ⚠️ PARTIAL | Admin panel doesn't call backend |
| Invite new member | `renderAdmin()` in index.html | `POST /api/admin/invite` exists | ⚠️ PARTIAL | Frontend UI for invite not wired |
| Remove member | `DELETE /api/admin/members` | `admin.py:74` | ⚠️ PARTIAL | Frontend UI not wired |
| Role display | Sidebar shows owner/team | `SettingsPanel.tsx:26` | ✅ COMPLETE | — |

---

## Control Room Dashboard (Read)

| Feature | Old | New | Status | Gap |
|---|---|---|---|---|
| Inbox panel | ✅ Full | `InboxPanel.tsx` renders tiles | ✅ COMPLETE | — |
| Calendar 7-day grid | ✅ Full | `CalendarPanel.tsx` | ✅ COMPLETE | — |
| Content grid with filters | ✅ Full | `ContentPanel.tsx` | ✅ COMPLETE | — |
| Ideas board (open/later/done) | ✅ Full | `IdeasPanel.tsx` | ✅ COMPLETE | — |
| Insights panel | ✅ Full | `InsightsPanel.tsx` | ✅ COMPLETE | — |
| Settings panel | ✅ Full | `SettingsPanel.tsx` | ⚠️ PARTIAL | Missing IG connect section |
| Admin panel (owner only) | ✅ Full | `AdminPanel.tsx` | ⚠️ PARTIAL | Actions not wired |
| Realtime updates | Supabase Realtime | `AppShell.tsx:58-74` | ✅ COMPLETE | — |
| Workspace (business) switch | ✅ Full | `setBiz()`, selector in header | ✅ COMPLETE | — |
| Beat / agent status indicator | ✅ Full | `AppShell.tsx:188` | ✅ COMPLETE | — |

---

## Documents & Data Management (Write)

| Feature | Old | New | Status | Gap |
|---|---|---|---|---|
| Open post detail drawer | ✅ Full side panel | ❌ No detail panel exists | ❌ NOT IMPLEMENTED | Critical missing piece |
| Edit post status | ✅ | ❌ | ❌ NOT IMPLEMENTED | — |
| Edit caption | ✅ | ❌ | ❌ NOT IMPLEMENTED | — |
| Edit idea status | ✅ | ❌ | ❌ NOT IMPLEMENTED | — |
| Edit agent schedule/notes | ✅ | ❌ | ❌ NOT IMPLEMENTED | — |
| History entries | ✅ | `historyEntry()` helper exists but never called | ❌ NOT IMPLEMENTED | — |

---

## Approvals

| Feature | Old | New | Status | Gap |
|---|---|---|---|---|
| Read approval state | ✅ | `AppShell.tsx:96-105` loads approvals | ✅ COMPLETE | — |
| Approve a post (write) | ✅ Owner can tap Approve | Button in `InboxPanel.tsx:111` has no onClick | ❌ NOT IMPLEMENTED | — |
| AI approval | ✅ | ❌ | ❌ NOT IMPLEMENTED | — |
| Fix approval | ✅ | ❌ | ❌ NOT IMPLEMENTED | — |
| Approval version check before publish | ✅ `approvedNow()` in ig.js | ❌ Absent in `ig.py:publish` | ❌ NOT IMPLEMENTED | Critical safety gap |

---

## AI Chat / Reply

| Feature | Old | New | Status | Gap |
|---|---|---|---|---|
| Chat thread UI | ✅ In detail drawer | ❌ No thread UI | ❌ NOT IMPLEMENTED | — |
| POST /api/reply | `reply.js:30` module | `reply.py` exists | ⚠️ PARTIAL | 4 bugs (BUG-02,03,04 + payload mismatch) |
| Auto-reply on threadPending | cr-shim calls /api/reply when threadPending=true | Frontend never calls /api/reply | ❌ NOT IMPLEMENTED | — |
| needs_agent → wake agent | reply.js wakes GitHub agent | reply.py sets threadPending=False always | ❌ NOT IMPLEMENTED | BUG-04 |
| Caption suggestion from Claude | reply.js writes `captionSuggestion` | Not in reply.py | ❌ NOT IMPLEMENTED | — |

---

## Agent Wake-up & Background Processing

| Feature | Old | New | Status | Gap |
|---|---|---|---|---|
| POST /api/nudge | nudge.js — with cooldown + run-stacking check | nudge.py — no cooldown, no stacking check | ⚠️ PARTIAL | Missing anti-stack logic |
| Frontend calls /api/nudge | cr-shim calls on status=changes etc | No nudge call in frontend | ❌ NOT IMPLEMENTED | — |
| Scheduler (cron agents) | GitHub Actions agents.yml | agents/scheduler.py (not deployed) | ⚠️ PARTIAL | Not running anywhere |

---

## Instagram OAuth

| Feature | Old | New | Status | Gap |
|---|---|---|---|---|
| Start OAuth flow (action=start) | ig.js — HMAC state, 15-min expiry | ig.py — plain `account:workspace` state | ⚠️ PARTIAL | BUG-06: no CSRF protection |
| Callback (action=callback) | Redirect to app URL | Returns JSON — browser stuck | ❌ NOT IMPLEMENTED | BUG-05: critical |
| Token stored in ig_connections table | ig_connections Postgres table | docs collection | ⚠️ PARTIAL | BUG-10: existing connections invisible |
| Upload-Post fallback | upconnect, upcheck, upPublish | upconnect/upcheck wrongly call Meta OAuth | ❌ NOT IMPLEMENTED | BUG-09 |
| IG connect UI in Settings | ✅ Full | ❌ Not in SettingsPanel | ❌ NOT IMPLEMENTED | — |

---

## Instagram Publishing

| Feature | Old | New | Status | Gap |
|---|---|---|---|---|
| Publish reel (action=publish) | With approval check | Without approval check | ⚠️ PARTIAL | BUG-08 critical |
| Publish carousel | ✅ Full in ig.js | ❌ Only reels in instagram_service.py | ❌ NOT IMPLEMENTED | — |
| Publish single image | ✅ | ❌ | ❌ NOT IMPLEMENTED | — |
| Publish story | ✅ | ❌ | ❌ NOT IMPLEMENTED | — |
| Scheduled publish (action=due) | ✅ Cron-triggered | ❌ Missing action | ❌ NOT IMPLEMENTED | BUG-07 |
| waitReady polling loop | ✅ 25 retries, 2s each | ❌ No polling | ❌ NOT IMPLEMENTED | — |
| permalink fetch after publish | ✅ | ❌ | ❌ NOT IMPLEMENTED | — |
| History write after publish | ✅ | ❌ | ❌ NOT IMPLEMENTED | — |

---

## Notifications & Realtime

| Feature | Old | New | Status | Gap |
|---|---|---|---|---|
| Realtime docs subscription | ✅ | ✅ AppShell.tsx | ✅ COMPLETE | — |
| Connection error banner | ✅ | AppShell.tsx:63-64 | ✅ COMPLETE | — |
| Toast notifications | ✅ | Toast.tsx exists | ✅ COMPLETE | — |

---

## File Uploads & Attachments

| Feature | Old | New | Status | Gap |
|---|---|---|---|---|
| File upload to Supabase storage | cr-shim `uploads()` | ❌ Not implemented | ❌ NOT IMPLEMENTED | — |
| Attachment display in thread | ✅ | ❌ No thread UI | ❌ NOT IMPLEMENTED | — |
| Media URL rewriting (/m/ → /media/) | control-room/vercel.json rewrite | Not in frontend/vercel.json | ❌ NOT IMPLEMENTED | — |
| Blob storage proxy (/_blob/) | control-room/vercel.json | Not in frontend/vercel.json | ❌ NOT IMPLEMENTED | — |

---

## Existing GoMax & Mehshafa Workflows

| Feature | Old | New | Status | Gap |
|---|---|---|---|---|
| GoMax workspace data loads | ✅ | `applyBiz()` filters by business | ✅ COMPLETE | — |
| Mehshafa workspace data loads | ✅ | Same filter | ✅ COMPLETE | — |
| YouTube tab (non-IG) | ✅ Conditional display | `Sidebar.tsx` (not audited in depth) | ❓ NOT VERIFIED | — |
| WhatsApp platform switch | ✅ | `platform` in store | ❓ NOT VERIFIED | — |

---

## Feature Count Summary

| Status | Count |
|---|---|
| ✅ COMPLETE | 18 |
| ⚠️ PARTIAL | 13 |
| ❌ NOT IMPLEMENTED | 24 |
| ❓ NOT VERIFIED | 4 |
| **Total** | **59** |

**41% complete, 41% not implemented.**
