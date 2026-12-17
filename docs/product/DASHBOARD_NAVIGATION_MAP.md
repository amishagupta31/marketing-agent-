# Dashboard Navigation Map

**Date:** 2026-12-17  
**Status:** Design — not implemented

---

## Navigation Principles

1. **Two completely separate navigation trees** — platform admin and business admin never share a nav item.
2. **Role-aware visibility** — nav items are hidden (not disabled) when the current user lacks permission. No "you don't have access" dead-end pages.
3. **Workspace context always visible** — the business admin nav always shows the current workspace name and the user's role.
4. **Badge counts** — real-time badges from Supabase Realtime subscriptions: pending approvals, failed jobs.
5. **Deep links work** — every screen has a stable URL. Browser back/forward works correctly.

---

## Platform Admin Navigation

**Access:** `/platform/*`  
**Who sees it:** `platform_owner`, `platform_admin` only  
**Hidden from:** all workspace-level users

```
Platform Admin
├── Overview                         /platform
├── Businesses                       /platform/businesses
│   ├── All Businesses               /platform/businesses
│   ├── Create Business              /platform/businesses/new
│   └── Business Detail              /platform/businesses/:workspace_id
│       ├── Overview tab
│       ├── Members tab
│       ├── Usage tab
│       ├── Activity tab
│       └── Integrations tab
├── Users                            /platform/users
│   ├── All Users                    /platform/users
│   └── User Detail                  /platform/users/:user_id
├── Invitations                      /platform/invitations
│   ├── All Invitations              /platform/invitations
│   └── New Invitation               /platform/invitations/new
├── Subscriptions                    /platform/subscriptions
│   ├── Plans                        /platform/subscriptions/plans
│   ├── Workspace Usage              /platform/subscriptions/usage
│   └── Usage History                /platform/subscriptions/history
├── Usage & Analytics                /platform/analytics
│   ├── Cross-workspace usage
│   ├── Provider costs
│   └── Publishing trends
├── System Monitoring                /platform/monitoring
│   ├── Jobs                         /platform/monitoring/jobs  (default tab)
│   ├── Publishing                   /platform/monitoring/publishing
│   ├── Errors                       /platform/monitoring/errors
│   ├── Worker Health                /platform/monitoring/workers
│   └── Provider Status              /platform/monitoring/providers
├── Integrations                     /platform/integrations
├── Audit Logs                       /platform/audit
└── Platform Settings                /platform/settings
    ├── Provider Configuration       /platform/settings/providers
    ├── Feature Flags                /platform/settings/flags
    ├── Security Settings            /platform/settings/security
    └── Maintenance Mode             /platform/settings/maintenance
```

**Nav item badges:**
- System Monitoring: red dot if any worker is `down` or any job is in `failed` state
- Businesses: amber dot if any business has an expiring IG token (< 7 days)
- Invitations: count of pending invitations

---

## Business Admin Navigation

**Access:** `/dashboard/*`  
**Who sees it:** All active workspace members  
**Workspace context bar:** Always shows workspace name, user's role, usage bar (% of plan limit)

```
Business Admin
├── Overview                         /dashboard
├── AI Marketing Agent               /dashboard/agent
│   ├── Inbox (threads)              /dashboard/agent/inbox        (default tab)
│   ├── Ideas                        /dashboard/agent/ideas
│   ├── Agent Jobs                   /dashboard/agent/jobs
│   └── Reports                      /dashboard/agent/reports
├── Content Studio                   /dashboard/content
│   ├── All Content                  /dashboard/content            (default)
│   ├── Post Detail                  /dashboard/content/:doc_id
│   └── New Post                     /dashboard/content/new
├── Media Library                    /dashboard/media
│   ├── Assets                       /dashboard/media              (default)
│   └── Render Jobs                  /dashboard/media/jobs
├── Content Calendar                 /dashboard/calendar
├── Approvals                        /dashboard/approvals          ← badge: pending count
├── Social Accounts                  /dashboard/social
│   ├── Connected Accounts           /dashboard/social             (default)
│   └── Publishing Schedule          /dashboard/social/schedule
├── Team Management                  /dashboard/team               ← Workspace Owner / Admin only
│   ├── Members                      /dashboard/team               (default)
│   ├── Invite Member                /dashboard/team/invite
│   └── Pending Invitations          /dashboard/team/invitations
├── Brand Settings                   /dashboard/brand              ← Workspace Owner / Admin only
└── Usage                            /dashboard/usage              ← Workspace Owner / Admin only
```

**Nav item badges:**
- Approvals: live count of `status = 'ready'` posts (Supabase Realtime)
- AI Marketing Agent: red dot if last agent run failed
- Social Accounts: amber dot if IG token expiring in < 7 days

**Role-based nav visibility:**

| Nav item | Platform Owner | Platform Admin | Workspace Owner | Workspace Admin | Team Member | Client/Viewer |
|---|---|---|---|---|---|---|
| Overview | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| AI Marketing Agent | ✓ | ✓ | ✓ | ✓ | ✓ | read-only |
| Content Studio | ✓ | ✓ | ✓ | ✓ | ✓ | read-only |
| Media Library | ✓ | ✓ | ✓ | ✓ | ✓ | read-only |
| Content Calendar | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Approvals | ✓ | ✓ | ✓ | ✓ | hidden | hidden |
| Social Accounts | ✓ | ✓ | ✓ | ✓ | read-only | hidden |
| Team Management | ✓ | ✓ | ✓ | ✓ | hidden | hidden |
| Brand Settings | ✓ | ✓ | ✓ | ✓ | hidden | hidden |
| Usage | ✓ | ✓ | ✓ | ✓ | hidden | hidden |

---

## URL Routing Rules

| Pattern | Handler | Notes |
|---|---|---|
| `/` | Redirect to `/dashboard` if logged in; `/login` if not | |
| `/login` | Supabase Auth login page | |
| `/invite/:token` | Invitation acceptance page | Public — no auth required |
| `/platform/*` | Platform admin shell | 403 if not platform role |
| `/dashboard/*` | Business admin shell | 401 if not logged in; 403 if suspended |
| `/dashboard` on platform role | Redirect to `/platform` | |

---

## Cross-Dashboard Navigation (Platform Admin acting on a workspace)

A platform admin viewing `/platform/businesses/gomax` can click **"Open Business Dashboard"** to open `/dashboard` as a read-only observer for that workspace. This uses an impersonation-safe path:

- Platform admin's own auth session is not changed
- A workspace context header `X-Workspace-Id: gomax` is passed
- The platform admin sees the business dashboard as if they were a workspace member
- Their platform role is preserved — they still have platform-level read access
- All actions they take are logged with their actual user_id, not a workspace member's

This is view-only during the design phase. Write actions in the business dashboard while impersonating a workspace context require an explicit platform role check in FastAPI.

---

## Navigation State Management

| State | Behaviour |
|---|---|
| User is logged out | All routes redirect to `/login` |
| User's session expires mid-session | Supabase Realtime connection drops; next API call returns 401; app shows "Session expired — log in again" banner |
| Workspace suspended | `/dashboard` shows suspension notice, all nav items hidden |
| Platform in maintenance mode | All routes show maintenance page except `/platform` with bypass token |
| User suspended from workspace | Same as workspace suspended — suspension notice, no nav |
| User has no workspace | `/dashboard` shows "You have no active workspace. Contact your administrator." |
