# UI Regression Risk Report

**Date:** 2026-12-17  
**Scope:** Risks of breaking existing Control Room functionality when adding admin dashboard features or multi-tenant UI.  
**Method:** Static analysis only. No staging, no production connections.

---

## Risk Rating Scale

| Rating | Meaning |
|---|---|
| **Critical** | Would break all users, entire tab, or core data flow |
| **High** | Would break a major feature for some or all users |
| **Medium** | Would degrade an existing feature for some users |
| **Low** | Minor visual or interaction degradation |
| **None** | Safe — no existing code path affected |

---

## 1. Global Risks

### R-01: CSS Custom Property Override — Critical

**Risk:** Any addition that redefines a CSS variable in `:root` or at a scope that matches `:root` will silently break the entire design system.

**Trigger scenario:** Adding `<style>:root { --bg: white; }</style>` in a new panel's CSS block changes the background of every panel, every modal, and every component in the app.

**Affected surface:** Every visible element in `index.html`.

**Mitigation:** Only add new CSS custom properties with unique names (`--admin-*` prefix). Never shadow existing properties. Code-review any style block before merging.

---

### R-02: `renderShell()` Modification — Critical

**Risk:** `renderShell()` renders the entire sidebar nav, mobile top bar, bottom tab bar, and workspace selector. Any edit to this function risks breaking navigation for all users on all devices.

**Trigger scenario:** Adding a nav item by editing the `TABS.map(...)` template literal string with an off-by-one character break causes blank sidebar on all desktops.

**Affected surface:** All navigation — 100% of users, 100% of sessions.

**Mitigation:** Do not modify `renderShell()`. Add new tabs by appending to `TABS` array only. Use guard expressions to conditionally hide entries.

---

### R-03: `cr-shim.js` Modification — Critical

**Risk:** `cr-shim.js` provides the entire data layer: auth, DB, Realtime, assets, dictation. Breaking any function in it makes the app unable to load data or authenticate.

**Trigger scenario:** An edit that shifts the closing `}` of the `use()` function by one line causes a syntax error — the entire shim fails to load, and the Control Room shows a blank page for all users.

**Affected surface:** Entire app.

**Mitigation:** Do not modify `cr-shim.js`. Add new data access via additional `<script>` blocks in `index.html` that call the existing `window.claude` API.

---

### R-04: Global Event Listener Conflict — High

**Risk:** The app has one global `click` event listener on `document`. It routes by `[data-a]`, `[data-tab]`, `[data-open]`, and `[data-t]`. Adding a new element with an already-used `data-a` value silently hijacks an existing action.

**Trigger scenario:** Adding `<button data-a="approve">` in an admin panel fires the existing inbox approval action instead of the intended admin action.

**Affected surface:** Any panel where the conflicting action is used (inbox, content, ideas).

**Mitigation:** Audit `ACT` map before adding any `data-a` values. Use unique namespaced action names: `data-a="admin-createWs"`, `data-a="admin-inviteUser"`.

---

### R-05: `state` Object Pollution — High

**Risk:** Adding keys to the `state` object with names that conflict with existing keys corrupts existing state.

**Trigger scenario:** Adding `state.accounts` for admin workspace accounts shadows the existing `state.accounts` (IG accounts list from `meta/accounts`), breaking the Instagram account selector.

**Affected surface:** Instagram insights panel, platform switch, IG action buttons.

**Mitigation:** Audit existing `state` keys before adding new ones. Use namespaced keys: `state.admin = {}` as a sub-object, or unique names like `state.wsAccounts`.

---

## 2. Panel-Specific Risks

### R-06: New Panel Visible to Non-Owners — Medium

**Risk:** A new admin panel added to `TABS` without an `isOwner` guard shows in the sidebar nav for non-owner users. They see a panel with admin-level data or broken render.

**Trigger scenario:** Adding `["admin","Admin","settings"]` to `TABS` unconditionally. A team member (non-owner) sees "Admin" in their nav and clicks it.

**Affected surface:** Navigation for all non-owner users.

**Mitigation:** Render admin tab entry conditionally: `TABS.filter(([t]) => t !== "admin" || state.isOwner)`. Guard `renderAdmin()` with `if (!state.isOwner) return`.

---

### R-07: `new.html` Drift — Medium

**Risk:** Changes made to `index.html` not mirrored to `new.html` cause the two files to diverge. Users on `/new` see the old UI while users on `/` see the new one. CLAUDE.md requires these files to be kept identical.

**Trigger scenario:** Adding admin panel to `index.html` only. The Control Room at `/new` has no admin tab.

**Affected surface:** All users accessing `/new`.

**Mitigation:** Every change to `index.html` must immediately be copied to `new.html`. Verify with `diff control-room/index.html control-room/new.html` after each edit.

---

### R-08: Realtime Channel Conflict — Medium

**Risk:** Opening a second `postgres_changes` subscription on `public.docs` with slightly different filter parameters can cause double-firing of existing listeners.

**Trigger scenario:** Adding a second `sb.channel("docs-live")` call in a new panel (using the same channel name) causes Supabase to merge the listeners, resulting in some callbacks firing twice. Inbox post counts double; approvals trigger twice.

**Affected surface:** Inbox, content panel, any panel with live counts.

**Mitigation:** Never reuse the channel name `docs-live`. For new tables, use a distinct channel name: `sb.channel("admin-live")`. For new collections on `public.docs`, use the existing channel — add a new listener via `channel.on(...)` before the channel is subscribed. Do not create a second subscription to `public.docs`.

---

### R-09: `goTab()` History State Conflict — Low

**Risk:** `goTab()` calls `history.replaceState(null,"","#"+t)`. If two panels use the same `data-panel` value or if hash navigation is added for sub-tabs, back-button behavior may break.

**Trigger scenario:** Adding a sub-panel with `[data-panel="admin"]` and also calling `goTab("admin")` causes the hash to show `#admin`, but the mobile back-button logic (which pops `state.mStack`) may not handle the new panel correctly.

**Affected surface:** Mobile back-navigation.

**Mitigation:** Use unique `data-panel` values. Do not call `goTab()` for sub-tabs inside a panel — handle sub-tab switching locally within the panel's render function.

---

### R-10: Mobile Layout Breakage — Low

**Risk:** New panels that add content outside `.main > [data-panel]` (e.g., a fixed overlay, a second sidebar) can break the mobile layout which assumes a single `.main` with panel sections.

**Trigger scenario:** Adding a fixed-position `<aside class="admin-sidebar">` for admin nav breaks the mobile layout where `.side` is hidden and replaced by `.mtop` + `.tabbar`.

**Affected surface:** All mobile users (< 860px viewport).

**Mitigation:** All new panels must be `<section data-panel="X" hidden>` inside `.main`. Never add fixed-position elements outside the existing layout structure without testing at < 860px.

---

## 3. Data and Security Risks

### R-11: Admin Data Visible via Browser DevTools — Medium

**Risk:** Any admin data loaded into `state` (workspace list, member list, invitation list) is visible in browser DevTools to any authenticated user, even non-owners.

**Trigger scenario:** `state.allWorkspaces` is populated for all authenticated users (not just owners). A team member opens DevTools and reads the list of all workspaces and their member counts.

**Affected surface:** Confidentiality of workspace metadata.

**Mitigation:** Load admin-only data inside the `if (state.isOwner)` guard. Do not attach admin data to global `state` for non-owners.

---

### R-12: Service-Role Key Exposure via New Client-Side Code — Critical

**Risk:** A new script block that constructs a Supabase client with the service-role key would expose it to all browser users.

**Trigger scenario:** Copy-pasting from a server-side script into a `<script>` block in `index.html` accidentally includes `SUPABASE_SERVICE_KEY`.

**Affected surface:** Full database access for any user who reads page source.

**Mitigation:** The service-role key must only appear in Vercel environment variables and in `scripts/cr.py`. Never in any file served to the browser. Code-review any new Supabase client initialization.

---

### R-13: RLS Bypass via Direct Table Access — High

**Risk:** New panels that query tables outside `public.docs` using the browser anon key may inadvertently access rows they should not see if RLS policies are absent or misconfigured on those tables.

**Trigger scenario:** A new admin panel queries `public.workspace_invitations` directly with the anon key. If the new table has no RLS policies, all invitation records across all workspaces are returned.

**Affected surface:** Invitation data confidentiality.

**Mitigation:** All new tables added in Phase 2 migration must have RLS policies set up before browser queries are added. Verify with the Phase 2 migration SQL (`scripts/migration/phase2_multi_tenant.sql`) policy definitions before writing new panel queries.

---

## 4. Risk Summary Table

| ID | Risk | Rating | Mitigation |
|---|---|---|---|
| R-01 | CSS custom property override | Critical | Never redefine existing `:root` variables |
| R-02 | `renderShell()` modification | Critical | Do not touch this function |
| R-03 | `cr-shim.js` modification | Critical | Do not touch this file |
| R-04 | Global click handler conflict | High | Use unique `data-a` names |
| R-05 | `state` key collision | High | Use namespaced keys or sub-objects |
| R-06 | Admin panel visible to non-owners | Medium | Guard with `state.isOwner` |
| R-07 | `new.html` drift | Medium | Mirror every change immediately |
| R-08 | Realtime channel conflict | Medium | Use unique channel name for new tables |
| R-09 | History state conflict | Low | Unique `data-panel` values only |
| R-10 | Mobile layout breakage | Low | All panels inside `.main > section` |
| R-11 | Admin data in state for non-owners | Medium | Load admin data only when `isOwner` |
| R-12 | Service-role key in browser | Critical | Never in browser code |
| R-13 | RLS bypass on new tables | High | Verify RLS policies before browser queries |

---

## 5. Pre-Merge Checklist

Before merging any UI changes:

- [ ] `diff control-room/index.html control-room/new.html` produces no output
- [ ] No existing CSS custom property is redefined
- [ ] No existing `data-a` value is reused
- [ ] No existing `state.*` key is overwritten
- [ ] Admin panel render is guarded by `state.isOwner`
- [ ] No new Supabase client is initialized with the service-role key in browser code
- [ ] Any new Supabase Realtime channel uses a unique channel name
- [ ] All new elements that accept user input are inside `.main > [data-panel]`
- [ ] New tables queried from the browser have RLS policies in place
- [ ] Visual smoke test at 860px viewport width (mobile breakpoint)
