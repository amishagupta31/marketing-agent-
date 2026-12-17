# Existing Component Reuse Map

**Date:** 2026-12-17  
**Purpose:** For each component in the existing Control Room, describes how it can be reused in new panels (admin dashboard, business dashboard, multi-tenant screens) without modification.

---

## 1. Layout Components

### `.app` / `.side` / `.main`

**Reuse:** Already the global shell. New panels automatically inherit this layout.  
**How:** Add a `<section data-panel="X" hidden>` inside `.main`. Nothing else needed.

### `.split` / `.lpane` / `.dpane`

**Reuse:** Master-detail layout. Any new panel that lists items on the left and shows detail on the right can use this.  
**How:** Copy the pattern from `[data-panel="content"]`:
```html
<div class="split">
  <div class="lpane" id="adminList"><!-- list of workspaces/users --></div>
  <div class="dpane" id="adminDetail"><!-- selected item detail --></div>
</div>
```
No CSS changes needed.

### `.pagehead` + `h1#ptitle` + `.hstat`

**Reuse:** Standard page header with title and status row.  
**How:** Render at top of any new panel:
```html
<div class="pagehead">
  <h1>Platform Admin</h1>
  <div class="hstat">
    <span class="pill t-info">2 workspaces</span>
  </div>
</div>
```

---

## 2. Data Display Components

### `.kpi` / `.kpis`

**Reuse:** Stat tiles. Ideal for admin dashboard summary numbers.  
**How:**
```javascript
function kpiTile(label, value, sub) {
  return `<div class="kpi"><div class="kl">${label}</div><div class="kv">${value}</div><div class="ks">${sub||""}</div></div>`
}
// Render:
`<div class="kpis">${kpiTile("Workspaces","2","active")}${kpiTile("Users","4","team")}</div>`
```

### `.card`

**Reuse:** Standard white surface container. Use for any grouping in a new panel.  
**How:**
```html
<div class="card">
  <div class="sech">Workspace Settings</div>
  <!-- content -->
</div>
```

### `.row` + `.thumb` + `.tx` + `.ra`

**Reuse:** List rows. Use for workspace list, user list, invitation list.  
**How:**
```javascript
`<div class="row" data-open="ws-${ws.id}">
  <div class="thumb">${ic("building",20)}</div>
  <div class="tx">
    <div class="tt">${ws.name}</div>
    <div class="ts">${ws.members} members</div>
  </div>
  <div class="ra">${pill(ws.status)}</div>
</div>`
```

### `.pill` + `.t-*`

**Reuse:** Status badges. Covers all status needs: active, suspended, pending, error.  
**How:**
```javascript
function pill(status) {
  const map = {active:"t-good",suspended:"t-bad",pending:"t-warn",invited:"t-info"}
  return `<span class="pill ${map[status]||"t-neutral"}">${status}</span>`
}
```

### `.kv`

**Reuse:** Key-value field display. Use in workspace detail or user profile.  
**How:**
```html
<div class="kv"><span class="kl">Owner</span><span class="kval">gomaxindustries@gmail.com</span></div>
```

### `.state` + `.t-*`

**Reuse:** Contextual status box with icon and message. Use for empty states or access-denied messages.  
**How:**
```html
<div class="state t-warn">${ic("lock",18)} You need owner access to view this.</div>
```

---

## 3. Navigation Components

### `.seg` (tab bar within panel)

**Reuse:** Sub-tabs within any panel. Use for admin sections (Workspaces / Members / Settings / Billing).  
**How:**
```html
<div class="seg" role="tablist">
  <button role="tab" aria-selected="true" data-t="workspaces">Workspaces</button>
  <button role="tab" aria-selected="false" data-t="members">Members</button>
</div>
```
The existing `click → [data-t]` handler on `.seg` elements already handles tab switching in content panel; replicate the same switch logic for new `.seg` elements in new panels.

### `.chip` / `.chips`

**Reuse:** Filter chips. Use for workspace filter (all / active / suspended) or role filter (all / owner / editor / viewer).  
**How:**
```html
<div class="chips">
  <button class="chip" aria-pressed="true" data-filter="all">All</button>
  <button class="chip" aria-pressed="false" data-filter="active">Active</button>
  <button class="chip" aria-pressed="false" data-filter="suspended">Suspended</button>
</div>
```

---

## 4. Action Components

### `.btn` / `.btn.pri` / `.btn.quiet` / `.btn.danger` / `.btn.sm` / `.btn.icon`

**Reuse:** All button variants. Use as-is for every admin action.

| Variant | Use in admin |
|---|---|
| `.btn.pri` | Primary action: Create Workspace, Send Invitation |
| `.btn.quiet` | Secondary: Edit, View Details |
| `.btn.danger` | Destructive: Suspend, Remove |
| `.btn.sm` | Compact rows: table actions |
| `.btn.icon` | Icon-only: close modal, copy link |

### `.abar`

**Reuse:** Sticky action bar at bottom of detail pane. Use in workspace editor or user editor.  
**How:**
```html
<div class="abar">
  <button class="btn quiet" data-a="cancelEdit">Cancel</button>
  <button class="btn pri" data-a="saveWorkspace">Save Changes</button>
</div>
```

---

## 5. Overlay Components

### `.modal` / `.box` + `.bhead` / `.bbody` / `.bfoot`

**Reuse:** Any confirmation dialog or data-entry form. Use for invite modal, delete confirmation, workspace creation.  
**How:**
```html
<div id="createWsModal" class="modal" hidden>
  <div class="box">
    <div class="bhead">
      <strong>Create Workspace</strong>
      <button class="btn icon" data-a="closeCreateWs">${ic("x",18)}</button>
    </div>
    <div class="bbody">
      <label>Workspace ID <input id="wsId" type="text" placeholder="e.g. mehshafa"></label>
      <label>Display Name <input id="wsName" type="text" placeholder="e.g. Mehnaz Shafa"></label>
    </div>
    <div class="bfoot">
      <button class="btn" data-a="closeCreateWs">Cancel</button>
      <button class="btn pri" data-a="doCreateWs">Create</button>
    </div>
  </div>
</div>
```

### `.menu`

**Reuse:** Context menus. Use for row-level actions (Edit / Suspend / Remove).  
**How:** Follow existing pattern — render `.menu` absolutely positioned relative to click target.

---

## 6. Feedback Components

### `toast(msg, type)`

**Reuse:** Already global. Call `toast("Invitation sent", "good")` from any panel. No duplication needed.

### `.banner`

**Reuse:** Already global. Call `banner("Staging mode active")` from any panel. No duplication needed.

---

## 7. Icon System: `ic(name, size)`

**Reuse:** 32 icons already inline. Use for any new panel UI.

| Icon name | Use in admin |
|---|---|
| `settings` | Admin nav, workspace settings |
| `user` | Member rows |
| `plus` | Create workspace, invite member |
| `lock` | Permissions, restricted access |
| `trash` | Remove, delete actions |
| `check` | Active / success states |
| `x` | Close, cancel, error |
| `eye` | View, preview |
| `edit` | Edit actions |
| `mail` | Invitation, email |
| `link` | Copy link, external link |
| `shield` | Security, permissions |
| `chart` | Analytics, insights |
| `grid` | Workspace grid view |
| `inbox` | Notifications |

---

## 8. Form Patterns

The existing UI uses plain `<input>`, `<select>`, `<textarea>` elements with utility classes. Reuse:

| Element | CSS | Use for |
|---|---|---|
| `<input type="text">` | `.fi` or inline | Workspace name, member email |
| `<select>` | `.fi` or inline | Role selector, status filter |
| `<textarea>` | `.fb textarea` | Description, notes |
| `<label>` with `.kl` | `.kl` | Form labels |

---

## 9. Settings Grid: `.sgrid`

**Reuse:** Card-based settings layout. Already used in `[data-panel="settings"]`. Use for any grid of workspace or agent config cards.  
**How:**
```html
<div class="sgrid">
  <div class="card">
    <div class="sech">Instagram</div>
    <!-- settings content -->
  </div>
  <div class="card">
    <div class="sech">Notifications</div>
  </div>
</div>
```

---

## 10. Component Usage Summary

| Component | Available | Needed in Platform Admin | Needed in Business Admin |
|---|---|---|---|
| `.kpis` / `.kpi` | Yes | Workspace count, user count | Post count, approval rate |
| `.split` / `.lpane` / `.dpane` | Yes | Workspace list + detail | — |
| `.row` | Yes | Workspace rows, member rows | Member list |
| `.pill` | Yes | Workspace status | Member role |
| `.seg` | Yes | Admin sub-tabs | Settings sub-tabs |
| `.chip` | Yes | Status filter | Role filter |
| `.btn.*` | Yes | All CTA buttons | All CTA buttons |
| `.modal` | Yes | Create workspace, invite | Invite member |
| `.abar` | Yes | Save changes | Save settings |
| `toast()` | Yes | All feedback | All feedback |
| `.sgrid` | Yes | Integration settings | Account settings |
| `ic()` | Yes | All icons | All icons |
| `.state` | Yes | Empty / access-denied | Empty / permission denied |
| `.kv` | Yes | Workspace metadata | Account metadata |
