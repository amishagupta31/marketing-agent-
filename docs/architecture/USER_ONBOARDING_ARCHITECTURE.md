# User Onboarding Architecture

**Date:** 2026-12-17  
**Status:** Design only — no production changes made  
**Phase gate:** Requires Phase 1 completion and explicit approval before any implementation

---

## 1. What Already Exists

### Database (production — `dmpyizhgwuogusqoftxr`)

| Object | Purpose | Multi-tenant ready? |
|---|---|---|
| `public.members (email PK, role, name)` | Who may log in | No — no workspace column, email is the PK |
| `public.docs (collection, id, data jsonb)` | All content | No — no workspace column; 9/118 posts carry `business` in JSONB |
| `public.ig_connections` | Instagram tokens per account | No workspace column |
| `public.is_member()` | RLS helper: checks JWT email vs members | Single-tenant |
| `public.is_owner()` | RLS helper: checks role = 'owner' | Single-tenant |
| `public.can_write(c, i)` | Write gate: member + role check | Single-tenant |
| `public.doc_merge(c, i, patch)` | Atomic shallow merge | No workspace guard |
| `only_members_signup` trigger | Blocks auth.users INSERT if email not in members | Blocks all unknown emails |
| `kick_watcher` trigger | Fires GitHub Actions agent on doc changes | Hardcoded repo — single workspace |

### Auth

- `mailer_autoconfirm: true` — email confirmation OFF in production  
- Signups allowed: yes (blocked only by the `only_members_signup` trigger)  
- Allow-list: `https://gomax-control-room.vercel.app/**` and `http://localhost:3000/**`  
- One owner account: `gomaxindustries2272@gmail.com`

### Roles in use

Two roles: `owner` (can approve) and `team`. Stored in `members.role`. No platform-level admin concept exists.

### Business/workspace concept

A `business` field appears in JSONB on 9/118 posts (`gomax` / `mehshafa`). The frontend filters by `state.biz` (localStorage). No database enforcement, no workspace table, no cross-workspace isolation.

### No existing: invite flow, admin interface, workspace table, audit log, session revocation, role hierarchy.

---

## 2. What Is Missing

| Capability | Gap |
|---|---|
| Admin-only user creation | Anyone whose email is pre-inserted in `members` can sign up |
| Invite by email | No invite table or token flow |
| Workspace isolation | No workspace table; `business` is in JSONB only |
| Role hierarchy | Two roles (owner/team); no platform admin, workspace admin, client/viewer |
| Suspend / reactivate | No mechanism |
| Remove workspace membership | Deleting the members row works but RLS depends on email, not a session flag |
| Audit log | No table |
| Session revocation | No server-side mechanism beyond Supabase's default expiry |
| Multi-workspace data isolation | Docs table has no workspace FK; RLS has no workspace guard |

---

## 3. Proposed Onboarding Flow

### Admin-only invite flow (no self-registration)

```
Platform Admin
  → inserts row in public.invitations (email, workspace_id, role, token, expires_at)
  → Supabase Edge Function (or Vercel API route) sends email with link /accept?token=<uuid>
  → User clicks link → token verified → Supabase Admin API creates auth.users account with email_confirm=true
  → auth.users INSERT fires only_members_signup (or its replacement) → workspace_members row inserted
  → User sets password via /auth/v1/user PATCH with access_token from magic-link
```

### Why not Supabase's built-in invite

`supabase.auth.admin.inviteUserByEmail()` sends the invite email and creates an unconfirmed auth.users row. It works but locks the invite metadata (workspace, role) out of the flow. The proposed approach keeps invite metadata in a database table under full RLS control.

### Blocking self-registration

The existing `only_members_signup` trigger already blocks any email not in `members`. For the multi-tenant flow:
- Replace the trigger to check `invitations` instead of `members`.
- Insert into `workspace_members` from the trigger, not beforehand.
- Keep `disable_signup: false` in Supabase Auth (signups reach the trigger; the trigger enforces the gate).

---

## 4. API Endpoints Needed

All new endpoints live in Vercel `/api/admin/`. They require a valid JWT where the caller's `workspace_members.role` is `platform_admin` or `workspace_owner` (checked server-side, never client-side).

| Endpoint | Method | Action |
|---|---|---|
| `/api/admin/invite` | POST | Insert invitation row; send email |
| `/api/admin/invite/:token` | GET | Validate token; create auth account; return JWT |
| `/api/admin/users` | GET | List workspace members |
| `/api/admin/users/:id/suspend` | POST | Set `workspace_members.suspended_at = now()` |
| `/api/admin/users/:id/reactivate` | POST | Clear `suspended_at` |
| `/api/admin/users/:id/role` | PATCH | Change role (admin only; cannot self-promote) |
| `/api/admin/users/:id` | DELETE | Remove workspace membership |

**All endpoints use the service-role key server-side only. The key never reaches the browser.**

---

## 5. Existing Features at Risk

| Feature | Risk | Mitigation |
|---|---|---|
| `only_members_signup` trigger | Will be replaced | New trigger must be backward-compatible; existing member rows must be preserved |
| `is_member()` / `is_owner()` RLS functions | Will be extended | Add overloaded versions; keep existing signatures until all policies migrated |
| `kick_watcher` trigger | Hardcoded GitHub repo | No change needed now; workspace-aware dispatch is Phase 3+ |
| Agent workflows (GitHub Actions) | Use `SUPABASE_SECRET_KEY` directly | No change to service-role key flows |
| Instagram OAuth callback | URL allow-list is production-only | New workspace domains must be added to Auth allow-list |
| `doc_merge` RPC | No workspace guard | Add workspace check in Phase 2 migration |
| `meta/goal` write protection | Checks `is_owner()` via `can_write` | Preserved; workspace owner maps to current owner role |

---

## 6. What Must Wait for Staging

- All database migrations (new tables, trigger replacement, RLS policy changes)
- Auth config changes (`disable_signup`, allow-list updates)
- Invite email sending (needs Edge Function or Vercel env vars)
- End-to-end invite flow test
- Suspension / revocation test

---

## 7. Recommended Implementation Sequence

1. **Phase 1 (blocked):** Complete staging environment.
2. **Phase 2 — Schema migration (staging first):**  
   Add `workspaces`, `workspace_members`, `invitations`, `audit_log` tables.  
   Backfill existing members into workspace `gomax`.  
   Replace `only_members_signup` trigger.  
   Extend `is_member()` / `is_owner()` to be workspace-scoped.
3. **Phase 3 — API layer:**  
   Build `/api/admin/*` endpoints on Vercel.  
   Wire invite email (Resend or Supabase's SMTP).
4. **Phase 4 — Frontend:**  
   Add admin panel (invite, suspend, role management) under a gate that checks `platform_admin` role.
5. **Phase 5 — Multi-workspace data isolation:**  
   Add `workspace_id` column to `docs` and `ig_connections`.  
   Update all RLS policies to include workspace guard.  
   Migrate existing data to workspace `gomax`.
