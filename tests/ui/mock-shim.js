/* OFFLINE TEST MODE for the Control Room. TEST USE ONLY: never deploy this file.
   Replaces cr-shim.js when tests/ui/serve_mock.py serves the page.
   Data comes from data/export/*.json; every change stays in this browser tab (sessionStorage).
   Nothing reaches Supabase, no agents start, /api/* calls are faked.
   URL options: ?team=1 -> log in as a team member (can't approve). ?reset=1 -> reload export data.
   Console helpers: mock.get("posts","<id>"), mock.list("posts"), mock.stuck(), mock.reset() */
(function () {
  const COLS = ["posts", "aiReels", "ideas", "tasks", "reports", "growth", "agents", "approvals", "aiApprovals", "fixApprovals", "meta", "businesses"];
  const KEY = "cr_mock_db";
  const q = new URLSearchParams(location.search);
  const isOwner = !q.has("team");
  const err = (code, message) => Object.assign(new Error(message || code), { code });
  const fresh = v => typeof v === "string" ? v.replace(/^media\//, "m/") : Array.isArray(v) ? v.map(fresh) : v && typeof v === "object" ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, fresh(x)])) : v;
  const clean = o => JSON.parse(JSON.stringify(o));
  const OWNER_ONLY = c => ["approvals", "aiApprovals", "fixApprovals"].includes(c);

  let store = {};
  const save = () => { try { sessionStorage.setItem(KEY, JSON.stringify(store)); } catch (e) { console.warn("mock: too big to keep across reloads", e); } };
  const ready = (async () => {
    if (q.has("reset")) sessionStorage.removeItem(KEY);
    const kept = sessionStorage.getItem(KEY);
    if (kept) store = JSON.parse(kept);
    else {
      for (const c of COLS) {
        const r = await fetch(`/__export/${c}.json`).catch(() => null);
        store[c] = r && r.ok ? await r.json() : {};
      }
      save();
    }
    const bar = document.createElement("div");
    bar.textContent = `OFFLINE TEST MODE · data from export · ${isOwner ? "owner" : "team"} login · changes stay in this tab`;
    bar.style.cssText = "position:fixed;left:50%;top:0;transform:translateX(-50%);z-index:99999;background:#c2410c;color:#fff;font:600 12px system-ui;padding:4px 12px;border-radius:0 0 8px 8px;pointer-events:none";
    document.body.appendChild(bar);
    console.log("%cControl Room OFFLINE TEST MODE", "color:#c2410c;font-weight:bold", "\nHelpers: mock.get(col, id) · mock.list(col) · mock.stuck() · mock.reset()");
  })();

  const listeners = {};
  const notify = c => setTimeout(() => (listeners[c] || new Set()).forEach(fn => { try { fn(); } catch (e) { console.error(e); } }), 0);
  const col = c => (store[c] = store[c] || {});
  const snapOf = c => { const docs = Object.entries(col(c)).map(([id, d]) => ({ id, exists: true, data: () => fresh(d) })); return { docs, size: docs.length, empty: !docs.length, metadata: { fromCache: false } }; };
  const canWrite = (c, id) => isOwner || !(OWNER_ONLY(c) || (c === "meta" && id === "goal"));
  const log = (op, c, id, x) => console.log(`%cmock ${op}`, "color:#2563eb", `${c}/${id}`, x || "");

  function docRef(path) {
    const [c, ...rest] = path.split("/"); const id = rest.join("/");
    return {
      id,
      async get() { await ready; const d = col(c)[id]; return { id, exists: !!d, data: () => d && fresh(d) }; },
      async set(obj) { await ready; if (!canWrite(c, id)) throw err("invalid_argument", "permission"); col(c)[id] = clean(obj); save(); log("set", c, id, obj); notify(c); },
      async update(patch) {
        await ready; if (!canWrite(c, id)) throw err("invalid_argument", "permission");
        if (!col(c)[id]) throw err("invalid_argument", "not allowed or not found");
        col(c)[id] = { ...col(c)[id], ...clean(patch) }; save(); log("update", c, id, patch); notify(c);
      },
      async delete() { await ready; if (!canWrite(c, id)) throw err("invalid_argument", "permission"); delete col(c)[id]; save(); log("delete", c, id); notify(c); },
      onSnapshot(cb) {
        const fire = () => { const d = col(c)[id]; cb({ id, exists: !!d, data: () => d && fresh(d) }); };
        (listeners[c] = listeners[c] || new Set()).add(fire); ready.then(fire);
        return () => listeners[c].delete(fire);
      }
    };
  }
  const db = {
    doc: docRef,
    collection: c => ({
      doc: id => docRef(c + "/" + id),
      async get() { await ready; return snapOf(c); },
      async add(obj) { const id = Math.random().toString(36).slice(2, 12); await docRef(c + "/" + id).set(obj); return { id }; },
      onSnapshot(cb) { const fire = () => cb(snapOf(c)); (listeners[c] = listeners[c] || new Set()).add(fire); ready.then(fire); return () => listeners[c].delete(fire); }
    })
  };

  /* fake /api/* so nothing reaches Vercel, GitHub or Anthropic */
  const realFetch = window.fetch.bind(window);
  window.fetch = (u, o) => {
    if (String(u).includes("/api/")) { console.log("%cmock api (not sent)", "color:#9333ea", u, o && o.body || ""); return Promise.resolve(new Response(JSON.stringify({ ok: true, mock: true }), { headers: { "Content-Type": "application/json" } })); }
    return realFetch(u, o);
  };

  const downloads = { async save({ filename, data }) { const a = document.createElement("a"); a.href = URL.createObjectURL(data instanceof Blob ? data : new Blob([data])); a.download = filename || "download"; a.click(); } };
  const assets = { async upload(file) { return { id: "mock-" + file.name, url: URL.createObjectURL(file) }; } };
  const dictation = { active: () => false, onPartial() {}, onFinal() {}, onState() {}, async stop() {}, start() { return Promise.reject(err("keyboard")); } };
  const user = { me: async () => ({ id: isOwner ? "GoMax / Sharad (test)" : "Team (test)", email: isOwner ? "owner@test.local" : "team@test.local", isOwner }) };

  window.claude = {
    async use(name) {
      if (name === "downloads") return downloads;
      if (name === "dictation") return dictation;
      await ready;
      if (name === "db") return db;
      if (name === "user") return user;
      if (name === "assets") return assets;
      throw err("unavailable");
    }
  };

  /* helpers for tests and manual checks */
  window.mock = {
    ready,
    get: (c, id) => col(c)[id],
    list: c => Object.entries(col(c)).map(([id, d]) => ({ id, ...d })),
    stuck: () => Object.entries(col("posts")).filter(([, p]) => p.status === "changes").map(([id, p]) => ({ id, note: String(p.changeNote || "").slice(0, 70) })),
    reset() { sessionStorage.removeItem(KEY); location.reload(); }
  };
})();
