# UI Extension Architecture

**Date:** 2026-12-17  
**Scope:** How to add new UI features (admin dashboards, multi-tenant screens, platform panels) to the existing Control Room without touching existing code.  
**Constraint:** Do not modify existing UI code, CSS, or plugins.

---

## 1. Extension Model

The Control Room is a single-file SPA. All HTML, CSS, and JS live in `control-room/index.html`. There is no bundler, no component registry, no plugin API.

**The only safe extension points are additive:**

| Extension point | How to add | Risk |
|---|---|---|
| New tab panel | Add `<section data-panel="X" hidden>` after the last panel; add entry to `TABS` array | Low — hidden by default |
| New sidebar nav button | Add entry to `TABS` array and corresponding `renderNv()` output | Low |
| New modal | Add `<div id="myModal" class="modal" hidden>` and open/close with existing `modal()` utility | Low |
| New settings card | Add markup inside `[data-panel="settings"]` | Low |
| New action | Add entry to `ACT` dispatch map | Low |
| New collection | Add key to `state.raw`, add filter in `applyBiz()`, add `db.collection()` call | Low |
| New API endpoint | Add `control-room/api/X.js` Vercel serverless function | Zero impact on UI |
| New CSS | Append new `.my-class` rules — do NOT redefine existing variables or classes | Low if additive |

---

## 2. Adding a New Tab Panel (Step-by-Step)

This is the pattern for adding a Platform Admin panel or Business Admin panel.

### Step A — Add panel HTML

Append inside `.main`, after `[data-panel="settings"]`:

```html
<section data-panel="admin" hidden>
  <div class="pagehead">
    <h1>Admin</h1>
  </div>
  <!-- panel content here -->
</section>
```

### Step B — Add tab to TABS array

```javascript
// Find the TABS constant; append entry:
const TABS = [
  ["inbox","Inbox","inbox"],
  ["calendar","Calendar","calendar"],
  ["content","Content","grid"],
  ["ideas","Ideas","bulb"],
  ["insights","Insights","chart"],
  ["admin","Admin","settings"]   // ← add here
]
```

### Step C — Guard with `state.isOwner`

The admin panel should only render for owners. The existing `state.isOwner` boolean is set in `cr-shim.js` after the team-list check. Use it:

```javascript
// In renderShell() or in your panel render function:
if (!state.isOwner) return ""
```

The tab nav entry can also be conditionally hidden:

```javascript
// In renderNv():
TABS.filter(([t]) => t !== "admin" || state.isOwner).map(...)
```

### Step D — Render the panel

Add a render function following the existing pattern:

```javascript
function renderAdmin() {
  if (!state.isOwner) return
  document.querySelector('[data-panel="admin"]').innerHTML = `
    <div class="pagehead"><h1>Admin</h1></div>
    <div class="kpis">
      ${kpiTile("Workspaces", state.businesses.length)}
      ${kpiTile("Members", state.members?.length || "—")}
    </div>
  `
}
```

Call `renderAdmin()` from `renderAll()` or from the `goTab("admin")` branch of `goTab()`.

---

## 3. Data Access Pattern for New Panels

### Reading new collections

```javascript
// In the data-loading block (after db is ready):
const businesses = await db.collection("businesses").get()
state.businesses = businesses.map(d => d.data)

// For live updates:
db.collection("businesses").onSnapshot(snap => {
  state.businesses = snap.map(d => d.data)
  renderAdmin()
})
```

### Writing from new panels

Use the existing `db.doc().update()` or `db.doc().set()` methods already in cr-shim.js. No new API surface needed for Supabase writes.

For admin-only writes (invitations, workspace creation), call a new Vercel API endpoint that uses the service-role key server-side — do not expose the service-role key in the browser.

### New Vercel API endpoints

Add `control-room/api/admin.js`. Pattern follows `api/ig.js`:

```javascript
export default async function handler(req, res) {
  const action = req.query.action
  const { createClient } = await import("@supabase/supabase-js")
  const sb = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_KEY)
  // ... action handlers
}
```

---

## 4. Adding a New Sub-Tab Within an Existing Panel

The existing `.seg` tab bar component is used in the content detail view. Reuse it for sub-navigation within a new panel:

```html
<div class="seg" role="tablist" aria-label="Admin sections">
  <button role="tab" aria-selected="true" data-t="workspaces">Workspaces</button>
  <button role="tab" aria-selected="false" data-t="members">Members</button>
  <button role="tab" aria-selected="false" data-t="billing">Billing</button>
</div>
<div class="tabc" data-tc="workspaces"><!-- content --></div>
<div class="tabc" data-tc="members" hidden><!-- content --></div>
<div class="tabc" data-tc="billing" hidden><!-- content --></div>
```

Wire the tab switching by adding to the `click` event listener's `[data-t]` branch (which already handles `.seg` tabs in the content panel).

---

## 5. Workspace Selector Extension

The existing `<select data-bizf>` workspace selector in the sidebar calls `applyBiz()` on change. For multi-tenant admin views, the same `state.biz` value is already available.

**For Platform Admin** (sees all workspaces): render tables unfiltered, iterating `state.businesses`.

**For Business Admin** (sees own workspace): filter by `state.biz` as the existing content panels do via `bizOf(d)`.

No changes to the selector logic are needed — just consume `state.biz` in new panel render functions.

---

## 6. Modal Pattern for Admin Actions

Reuse the existing modal infrastructure. The existing `modal(id, open)` function and `.modal` / `.box` CSS classes handle everything:

```javascript
// Open: modal("inviteModal", true)
// Close: modal("inviteModal", false)
```

Add a new modal to the bottom of `<body>`:

```html
<div id="inviteModal" class="modal" hidden>
  <div class="box">
    <div class="bhead">
      <strong>Invite Team Member</strong>
      <button class="btn icon" data-a="closeInvite">${ic("x",18)}</button>
    </div>
    <div class="bbody">
      <input type="email" id="inviteEmail" placeholder="Email address">
      <select id="inviteRole">
        <option value="viewer">Viewer</option>
        <option value="editor">Editor</option>
        <option value="admin">Admin</option>
      </select>
    </div>
    <div class="bfoot">
      <button class="btn" data-a="closeInvite">Cancel</button>
      <button class="btn pri" data-a="sendInvite">Send Invite</button>
    </div>
  </div>
</div>
```

Add `closeInvite` and `sendInvite` to the `ACT` map.

---

## 7. Toast / Error Feedback

Use the existing `toast(msg, type)` function — no new feedback mechanism needed:

```javascript
toast("Invitation sent")           // default (neutral)
toast("Permission denied", "bad")  // red
toast("Workspace created", "good") // green
```

---

## 8. File / Module Strategy

Since there is no bundler, additional JavaScript must either:

1. **Inline in `index.html`** — append a `<script>` block at the bottom of the file, after the main script closes. This keeps all code in one file (consistent with existing pattern).
2. **External `.js` file** — add `<script src="/admin.js"></script>` before `</body>`. Load order matters: it must load after `cr-shim.js` and after the main script. Requires a new file in the repo.

**Recommendation:** For small additions (< 200 lines), inline in `index.html`. For larger features (admin dashboard), use a separate `/admin.js` to keep `index.html` maintainable.

**Keep `new.html` in sync:** Every change to `index.html` must be mirrored to `new.html`. They are always identical.

---

## 9. What NOT to Do

| Prohibited action | Why |
|---|---|
| Redefine CSS custom properties in `:root` | Breaks the entire design system globally |
| Override existing CSS classes (`.btn`, `.card`, etc.) | Breaks all existing uses |
| Modify `renderShell()` logic | High regression risk — it drives all navigation |
| Modify `cr-shim.js` | Breaks the entire data layer |
| Remove or rename existing `[data-panel]` sections | Breaks existing tab navigation |
| Add a build step or bundler | Changes the deployment model |
| Import external UI libraries (React, Vue, etc.) | Conflicts with existing vanilla JS event model |
| Add a new CSS framework | CSS specificity conflicts with existing styles |
| Add a new router | Conflicts with `goTab()` / `history.replaceState` pattern |

---

## 10. Recommended Extension Sequence

For the Platform Admin dashboard:

1. Add `[data-panel="platform-admin"]` section (empty, hidden)
2. Add "Platform Admin" entry to TABS, guarded by `state.isOwner`
3. Add `renderPlatformAdmin()` function in a new `<script>` block
4. Add `api/admin.js` for server-side admin operations
5. Register new actions in `ACT` map
6. Mirror all changes to `new.html`

For the Business Admin dashboard:

1. Add a sub-tab to `[data-panel="settings"]` or add a new `[data-panel="biz-admin"]` panel
2. Guard with business-owner role check (extend `state.isOwner` or add `state.isBizAdmin`)
3. Add `renderBizAdmin()` function
4. Mirror to `new.html`
