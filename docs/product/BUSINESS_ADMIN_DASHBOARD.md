# Business Admin Dashboard

**Date:** 2026-12-17  
**Status:** Design — not implemented  
**Audience:** Workspace Owner, Workspace Admin, Team Member, Client/Viewer  
**Isolation:** Every screen is workspace-scoped. No cross-workspace data is ever returned.

---

## Overview

The Business Admin Dashboard is the day-to-day working interface for each client business (e.g. GoMax Industries, Meh Shafa). It replaces and extends the existing Control Room (`gomax-control-room.vercel.app`).

**Transition rule:** The existing Control Room remains live until this dashboard reaches feature parity. The existing Control Room and new Business Admin Dashboard share the same Supabase data — they read and write the same `docs` table. No data migration is needed for GoMax or Mehshafa during the transition.

---

## 1. Overview Screen

**Route:** `/dashboard` (default after login)  
**Permission:** All active workspace members

**Purpose:** Business health at a glance. What needs attention today.

**Sections:**

| Section | Contents | Role visibility |
|---|---|---|
| Pending approvals | Count of posts awaiting approval, oldest first | All |
| Scheduled today | Posts scheduled to publish in the next 24 h | All |
| AI Agent status | Last run time, next scheduled run, current status | All |
| Team | Active members, any suspended | Workspace Owner, Workspace Admin |
| Usage this month | AI tokens, posts published, storage, vs plan limits | Workspace Owner, Workspace Admin |
| Recent activity | Last 10 audit_log entries for this workspace | All |

**Empty state:** New workspace welcome card — "Set up your brand, connect Instagram, and invite your team."  
**Loading state:** Skeleton tiles; each section loads independently.  
**Error state:** Failed section shows "Could not load. Retry." without hiding the rest.

**Acceptance criteria:**
- Workspace members see only their own workspace
- Suspended users get a suspension notice screen, not the dashboard
- Platform users who navigate to `/dashboard` are redirected to `/platform`

---

## 2. AI Marketing Agent Module

**Route:** `/dashboard/agent`  
**Permission:** All active workspace members (read). Team Member and above to trigger.

**Purpose:** View and interact with the AI agents running for this workspace. This is the primary replacement for the existing Control Room chat/inbox.

### 2a. Inbox (Thread View)

Displays all active docs with `type = 'inbox'` or docs where the agent has written a reply.

Each thread card shows: post ID, status, last message, timestamp, unread indicator.

Clicking opens a thread panel:
- Full message history (data.history array)
- Reply input box
- "Nudge agent" button (calls `POST /agents/jobs`)

**Permission:** Any member can read threads. Only Team Member+ can send replies.

---

### 2b. Agent Jobs

Table of recent agent runs for this workspace.

Columns: Agent name, Trigger (scheduled / dispatch), Status, Started, Finished, Output summary

Filter: Agent name, Status, Date range

**Actions:** Re-run (Workspace Owner / Workspace Admin only, re-enqueues the job)

---

### 2c. Ideas

Docs with `collection = 'ideas'`.

Card view: Idea title, virality score, format, estimated cost, status (waiting / approved / dismissed).

**Actions:**
- Approve idea → creates planned post
- Dismiss idea
- Comment on idea

**Permission:** All members can read. Workspace Admin+ to approve/dismiss.

---

## 3. Content Studio Module

**Route:** `/dashboard/content`  
**Permission:** All active workspace members

**Purpose:** Create, edit, review, and approve all content. Central content management.

### 3a. Content List

Docs with `collection = 'posts'`.

**Views:** Grid (cover image + title) or Table (title, status, format, scheduled date, assigned to)

**Columns in table view:** Title, Format (reel / carousel / static / story), Status, Scheduled, Platform, Actions

**Status values and their meaning:**

| Status | Meaning | Who can advance |
|---|---|---|
| `planned` | In AI pipeline | Agent / Team Member |
| `draft` | Work in progress | Team Member+ |
| `ready` | Waiting for approval | Workspace Owner / Workspace Admin |
| `approved` | Approved by owner | Auto-advances on approval action |
| `published` | Posted to Instagram | System (ig-publish-worker) |
| `changes` | Sent back for revision | Agent / Team Member |
| `archived` | No longer active | Workspace Admin+ |

**Filters:** Status, Format, Date range, Platform  
**Search:** Title, caption text  
**Pagination:** 50 per page

---

### 3b. Post Detail

**Route:** `/dashboard/content/:doc_id`

**Left panel:** Post metadata — status, format, scheduled date, virality score, assigned agent

**Center panel:** Content preview

- Reel: video player with poster frame
- Carousel: swipeable slides
- Static: image viewer

Caption, hashtags, CTA displayed below preview.

**Version history:** Collapsible list of `data.history` entries — who changed what, when.

**Right panel:** Approval panel

For Workspace Owner / Workspace Admin:
- Approve button → sets `status: approved`, writes history entry
- Request Changes button → opens text box → sets `status: changes`, writes reason to history
- Comment box (non-blocking — doesn't change status)

For Team Member / Client:
- Read-only view of approval state
- Can add comments

**AI output section:** If the post was AI-generated, shows the agent's reasoning note and cost.

**Empty states:**
- No cover image: placeholder with format icon
- No caption: "Caption not yet generated"
- No history: "No history yet"

**Error states:**
- Post not found: 404 with link back to content list
- Publish failed: red banner with error message and retry button

---

### 3c. New Post (manual)

**Route:** `/dashboard/content/new`  
**Permission:** Team Member+

A simple form to create a new post doc directly (bypassing the AI pipeline).

Fields: Title, Format, Caption, Scheduled date, Platform, Notes for agent

On submit: Creates doc with `status: draft`, writes creation to history.

---

## 4. Media Library Module

**Route:** `/dashboard/media`  
**Permission:** All active workspace members

**Purpose:** Browse, preview, and manage all media assets for this workspace.

### 4a. Asset Grid

Displays files in `control-room/media/` (and later Supabase Storage bucket).

**Views:** Grid (thumbnail) or List (name, type, size, created date, used in)

**Types:** Video, Image, Audio, Voice-over

**Filters:** Type, Date range, Used / Unused

**Actions per asset:**
- Preview (lightbox)
- Download
- Copy URL
- Delete (Workspace Admin+, only if not used in any active post)

**Upload button** (Team Member+): Uploads to Supabase Storage bucket (target state) or commits to repo (current state).

---

### 4b. Render Jobs

Table of `worker_jobs WHERE job_type IN ('media_render', 'voice_synth')` for this workspace.

Columns: Type, Post ID, Status, Started, Finished, Output file, Error

**Actions:** Re-run failed render (Team Member+)

---

## 5. Content Calendar Module

**Route:** `/dashboard/calendar`  
**Permission:** All active workspace members

**Purpose:** Visual timeline of scheduled content across all platforms.

**Views:** Month / Week / Day

Each cell shows: Post thumbnail, status pill, platform icon (Instagram / YouTube / WhatsApp)

Clicking a cell opens the Post Detail panel (slide-over).

**Drag to reschedule:** Workspace Admin+ can drag a post to a new date. Updates `data.scheduled_for` in Supabase.

**Empty state:** "No posts scheduled. Go to Content Studio to plan content."

---

## 6. Approvals Module

**Route:** `/dashboard/approvals`  
**Permission:** Workspace Owner, Workspace Admin

**Purpose:** Dedicated approval queue. All posts with `status = 'ready'` grouped and sorted by scheduled date (soonest first).

**Post card shows:** Cover preview, caption excerpt, format, scheduled date, virality score, days until scheduled.

**Bulk actions:** Approve all, Request changes on selected (requires a shared note).

**Single post actions:** Approve, Request Changes (opens note dialog), View full post.

**Badge on nav item:** Count of pending approvals — updates in real time via Supabase Realtime.

**Empty state:** "No posts waiting for approval."

---

## 7. Social Accounts Module

**Route:** `/dashboard/social`  
**Permission:** Workspace Owner, Workspace Admin (read). Team Member: read-only.

### 7a. Connected Accounts

One card per connected platform.

**Instagram card:**
- Account name (e.g. `@gomaxindustries`)
- Account type (BUSINESS / CREATOR)
- Token expires in N days
- Last publish: date + post name
- Status: `connected` / `expiring_soon` / `expired` / `auth_error`

**Actions:**
- Reconnect (re-initiates OAuth)
- Disconnect (Workspace Owner only)

**YouTube card:** Shows YouTube handle, last upload date, switch to upload mode (manual — Claude generates the metadata but the team uploads via browser)

**WhatsApp card:** Shows community name, last message sent, instructions for manual posting

---

### 7b. Publishing Schedule

Table showing all upcoming scheduled posts and their target platform, sorted by scheduled date.

Columns: Post, Platform, Scheduled, Account, Status

**Actions:** Skip (removes from schedule, keeps post as approved), Reschedule (opens date picker)

---

## 8. Team Management Module

**Route:** `/dashboard/team`  
**Permission:** Workspace Owner, Workspace Admin (full). Team Member: read-only.

### 8a. Member List

Columns: Name, Email, Role, Joined, Last login, Status, Actions

**Actions (Workspace Owner / Workspace Admin):**
- Change role (cannot assign a role equal to or higher than own role)
- Suspend member
- Reinstate member
- Remove from workspace

**Self-service:** Members can view their own profile but cannot change their own role.

---

### 8b. Invite Member

**Route:** `/dashboard/team/invite`  
**Permission:** Workspace Owner, Workspace Admin

**Subject to platform policy:** If `platform_settings.invite_only_signup = true`, invites require platform admin confirmation (default: auto-approve for workspace admins).

**Form:**
| Field | Note |
|---|---|
| Email | Required |
| Role | Select: Workspace Admin, Team Member, Client — cannot invite platform roles |
| Expires in | 7 days default |

---

### 8c. Pending Invitations

Table of invitations for this workspace: Email, Role, Status, Sent, Expires, Actions (Resend, Revoke).

---

## 9. Brand Settings Module

**Route:** `/dashboard/brand`  
**Permission:** Workspace Owner, Workspace Admin

**Sections:**

### Business Identity
- Business name
- Primary industry
- Key products / services (comma-separated tags)
- Geographic focus

### Voice & Tone
- Brand voice (Formal / Conversational / Playful / Technical — multi-select)
- Languages
- Phrases to use
- Phrases to avoid

### Visual Identity
- Primary colour (hex)
- Secondary colour (hex)
- Logo URL
- Font preference

### Content Rules
- Posting frequency preference
- Preferred formats (Reel / Carousel / Static / Story — multi-select)
- Topics to cover
- Topics to avoid
- Competitor handles (never mention them)

All stored in `docs` with `collection = 'brand'` and `id = 'brand-settings'` for the workspace. Existing GoMax brand data in `docs/rules/` files remains authoritative until migrated here.

---

## 10. Usage Module

**Route:** `/dashboard/usage`  
**Permission:** Workspace Owner, Workspace Admin

**Sections:**
- AI tokens used this month vs limit (bar + number)
- Posts published this month vs limit
- Media renders this month vs limit
- Storage used vs limit
- Monthly usage history (last 6 months, bar chart per metric)

**Empty state:** "Usage data will appear after your first AI run."

---

## 11. Existing Control Room Features — Migration Map

| Existing feature | Location in existing Control Room | New location |
|---|---|---|
| Chat / inbox threads | Main panel | AI Marketing Agent → Inbox |
| Post list with status | Content tab | Content Studio → Content List |
| Approve / request changes | Approve button on post | Approvals module + Post Detail |
| Ideas / viral ideas | Ideas section | AI Marketing Agent → Ideas |
| Calendar | Calendar tab | Content Calendar |
| Instagram connect | Settings | Social Accounts |
| Team list | Settings | Team Management |
| Reports (data.type = 'report') | Insights tab | AI Marketing Agent → Reports (to be added) |
| Tasks | Tasks tab | AI Marketing Agent → Tasks (to be added) |
| Media preview | Media section | Media Library |
| Make it / Schedule buttons | Post actions | Post Detail actions |

**GoMax and Mehshafa compatibility:**  
Both workspaces share the same Supabase `docs` table. During transition, both use the existing Control Room. When the new dashboard is ready, both workspaces can be migrated independently. No data changes are required — the new dashboard reads the same records.
