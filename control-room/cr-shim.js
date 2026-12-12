/* GoMax Control Room: connector layer.
   The page was built as a claude.ai artifact and calls window.claude.use("db" | "user" | "downloads" | "assets" | "dictation").
   This file provides the same calls backed by Supabase (database, login, file storage) and the browser (downloads, dictation),
   so the page works on any host and any Claude (VS Code, cloud agents) can update the same data. */
(function () {
  const SB_URL = "https://dmpyizhgwuogusqoftxr.supabase.co";
  const SB_KEY = "sb_publishable_kR31LcsysarL7ShO21_eLw_GenC6jNx"; // publishable: safe in the browser, access is enforced by row-level security
  let RECOVERY = /type=recovery/.test(location.hash) || new URLSearchParams(location.search).has("reset");
  const sb = window.supabase.createClient(SB_URL, SB_KEY, { auth: { persistSession: true, detectSessionInUrl: true, flowType: "implicit" } });
  window.__sb = sb;

  const err = (code, message) => Object.assign(new Error(message || code), { code });
  const denied = e => (e && (e.code === "42501" || /row-level security|permission/i.test(e.message || ""))) ? err("invalid_argument", "permission") : (e || err("failed"));

  /* ---------- login gate ---------- */
  function gate(html) {
    let g = document.getElementById("crGate");
    if (!g) {
      g = document.createElement("div"); g.id = "crGate";
      g.style.cssText = "position:fixed;inset:0;z-index:9999;display:grid;place-items:center;background:var(--bg,#f5f2ec);padding:16px";
      document.body.appendChild(g);
    }
    g.innerHTML = `<div style="max-width:360px;width:100%;background:var(--card,#fff);border:1px solid var(--line,#e6dfd3);border-radius:16px;padding:24px;font-family:var(--body,system-ui)">
      <img src="media/logo.png" alt="GoMax" style="height:36px;margin-bottom:12px">
      <div style="font-family:var(--serif,Georgia);font-size:26px;color:var(--ink,#141a26);margin-bottom:6px">Control Room</div>${html}</div>`;
    return g;
  }
  const inp = 'style="width:100%;box-sizing:border-box;padding:12px;border-radius:10px;border:1px solid var(--line,#e6dfd3);font-size:16px;background:var(--paper,#faf7f1);color:var(--ink,#141a26);margin-top:8px"';
  function loginForm(msg, first) {
    const g = gate(`<div style="color:var(--ink2,#4a5263);font-size:14px;margin-bottom:6px">${msg || (first ? "First time: choose a password (6+ characters)." : "Sign in with your email and password.")}</div>
      <form id="crLogin"><input id="crEmail" type="email" required autocomplete="email" placeholder="Email" ${inp}>
      <input id="crPass" type="password" required minlength="6" autocomplete="${first ? "new-password" : "current-password"}" placeholder="${first ? "Choose a password" : "Password"}" ${inp}>
      <button style="margin-top:12px;width:100%;padding:12px;border:0;border-radius:10px;background:#1B3352;color:#fff;font-weight:600;font-size:15px">${first ? "Create my login" : "Sign in"}</button></form>
      <button id="crSwap" style="margin-top:12px;width:100%;padding:8px;border:0;background:none;color:var(--coral-ink,#b5573b);font-size:14px">${first ? "Already have a password? Sign in" : "First time here? Set your password"}</button>
      ${first ? "" : `<button id="crForgot" style="width:100%;padding:8px;border:0;background:none;color:var(--ink2,#4a5263);font-size:14px;text-decoration:underline">Forgot password?</button>`}`);
    g.querySelector("#crSwap").onclick = () => loginForm("", !first);
    const fg = g.querySelector("#crForgot"); if (fg) fg.onclick = () => forgotForm(g.querySelector("#crEmail").value.trim());
    g.querySelector("#crLogin").onsubmit = async e => {
      e.preventDefault();
      const email = g.querySelector("#crEmail").value.trim().toLowerCase(), password = g.querySelector("#crPass").value;
      const btn = g.querySelector("#crLogin button"); btn.disabled = true; btn.textContent = "One moment…";
      const { data, error } = first ? await sb.auth.signUp({ email, password }) : await sb.auth.signInWithPassword({ email, password });
      if (error) {
        const m = /team list|Database error/i.test(error.message) ? "This email isn't on the GoMax team list. Ask Sanidhi to add it."
          : /already registered|already exists/i.test(error.message) ? "This email already has a password. Sign in instead."
          : /Invalid login/i.test(error.message) ? "Wrong email or password. First time? Tap “Set your password” below."
          : /confirm/i.test(error.message) ? "Your login needs one-time activation. Tell Sanidhi."
          : error.message;
        loginForm(`<span style="color:#b42318">${m}</span>`, first && !/already/i.test(error.message));
      } else if (first && !data.session) {
        loginForm(`<span style="color:#b42318">Login created but needs one-time activation. Tell Sanidhi.</span>`, false);
      }
    };
  }

  function forgotForm(prefill, msg) {
    const g = gate(`<div style="color:var(--ink2,#4a5263);font-size:14px;margin-bottom:6px">${msg || "Enter your email. We'll send you a link to set a new password."}</div>
      <form id="crForgotF"><input id="crFEmail" type="email" required autocomplete="email" placeholder="Email" value="${(prefill || "").replace(/"/g, "")}" ${inp}>
      <button style="margin-top:12px;width:100%;padding:12px;border:0;border-radius:10px;background:#1B3352;color:#fff;font-weight:600;font-size:15px">Send reset link</button></form>
      <button id="crBack" style="margin-top:12px;width:100%;padding:8px;border:0;background:none;color:var(--coral-ink,#b5573b);font-size:14px">Back to sign in</button>`);
    g.querySelector("#crBack").onclick = () => loginForm();
    g.querySelector("#crForgotF").onsubmit = async e => {
      e.preventDefault();
      const email = g.querySelector("#crFEmail").value.trim().toLowerCase();
      const btn = g.querySelector("#crForgotF button"); btn.disabled = true; btn.textContent = "Sending…";
      const { error } = await sb.auth.resetPasswordForEmail(email, { redirectTo: location.origin + location.pathname + "?reset=1" });
      if (error) forgotForm(email, `<span style="color:#b42318">${/rate|seconds|limit/i.test(error.message) ? "Too many tries. Wait a few minutes and try again." : error.message}</span>`);
      else gate(`<div style="color:var(--ink,#141a26);font-size:15px;line-height:1.5">Check <b>${email}</b> (and Spam). Open the email and tap the link. It brings you back here to choose a new password.</div>
        <button id="crBack2" style="margin-top:14px;width:100%;padding:8px;border:0;background:none;color:var(--coral-ink,#b5573b);font-size:14px">Back to sign in</button>`).querySelector("#crBack2").onclick = () => loginForm();
    };
  }
  function newPassForm(msg) {
    return new Promise(done => {
      const g = gate(`<div style="color:var(--ink2,#4a5263);font-size:14px;margin-bottom:6px">${msg || "Choose a new password (6+ characters)."}</div>
        <form id="crNewP"><input id="crP1" type="password" required minlength="6" autocomplete="new-password" placeholder="New password" ${inp}>
        <input id="crP2" type="password" required minlength="6" autocomplete="new-password" placeholder="Type it again" ${inp}>
        <button style="margin-top:12px;width:100%;padding:12px;border:0;border-radius:10px;background:#1B3352;color:#fff;font-weight:600;font-size:15px">Save new password</button></form>`);
      g.querySelector("#crNewP").onsubmit = async e => {
        e.preventDefault();
        const a = g.querySelector("#crP1").value, b = g.querySelector("#crP2").value;
        if (a !== b) return done(newPassForm(`<span style="color:#b42318">The two passwords don't match.</span>`));
        const btn = g.querySelector("#crNewP button"); btn.disabled = true; btn.textContent = "Saving…";
        const { error } = await sb.auth.updateUser({ password: a });
        if (error) return done(newPassForm(`<span style="color:#b42318">${error.message}</span>`));
        history.replaceState(null, "", location.pathname);
        g.remove(); done();
      };
    });
  }
  sb.auth.onAuthStateChange(ev => { if (ev === "PASSWORD_RECOVERY") RECOVERY = true; });

  let me = null; // {id,email,isOwner}
  const ready = (async () => {
    let { data: { session } } = await sb.auth.getSession();
    if (!session) {
      session = await new Promise(res => {
        loginForm();
        sb.auth.onAuthStateChange((_e, s) => { if (s) res(s); });
      });
    }
    if (RECOVERY) { await newPassForm(); RECOVERY = false; }
    const email = session.user.email;
    const { data: row } = await sb.from("members").select("role,name").eq("email", email.toLowerCase()).maybeSingle();
    if (!row) {
      gate(`<div style="color:var(--ink2,#4a5263);font-size:14px"><b>${email}</b> isn't on the team list yet. Ask Sanidhi to add you.</div>
        <button id="crOut" style="margin-top:12px;padding:10px 14px;border-radius:10px;border:1px solid #ccc;background:none">Use another email</button>`)
        .querySelector("#crOut").onclick = async () => { await sb.auth.signOut(); location.reload(); };
      return new Promise(() => {}); // stay locked
    }
    me = { id: row.name || email, email, isOwner: row.role === "owner" };
    const g = document.getElementById("crGate"); if (g) g.remove();
    addSignOut();
    return me;
  })();

  function addSignOut() {
    const slot = document.getElementById("signOutBtn");
    if (slot) { slot.hidden = false; slot.onclick = async () => { await sb.auth.signOut(); location.reload(); }; return; }
    const b = document.createElement("button");
    b.textContent = "Sign out"; b.title = me.email;
    b.style.cssText = "position:fixed;right:10px;bottom:10px;z-index:50;font:12px var(--mono,monospace);padding:6px 10px;border-radius:999px;border:1px solid var(--line,#e6dfd3);background:var(--card,#fff);color:var(--ink3,#8b93a3);opacity:.8";
    b.onclick = async () => { await sb.auth.signOut(); location.reload(); };
    document.body.appendChild(b);
  }

  /* ---------- db: Firestore-style API over public.docs ---------- */
  const cache = {};       // collection -> Map(id -> data)
  const listeners = {};   // collection -> Set(fn)
  let channel = null;
  const snapOf = c => {
    const docs = [...(cache[c] || new Map()).entries()].map(([id, data]) => ({ id, exists: true, data: () => data }));
    return { docs, size: docs.length, empty: !docs.length, metadata: { fromCache: false } };
  };
  const notify = c => (listeners[c] || new Set()).forEach(fn => { try { fn(); } catch (e) { console.error(e); } });
  document.addEventListener("visibilitychange", async () => {
    if (document.visibilityState !== "visible") return;
    for (const c of Object.keys(cache)) {
      const { data, error } = await sb.from("docs").select("id,data").eq("collection", c).limit(5000);
      if (!error && data) { cache[c] = new Map(data.map(r => [r.id, fresh(r.data || {})])); notify(c); }
    }
  });
  function live() {
    if (channel) return;
    channel = sb.channel("docs-live").on("postgres_changes", { event: "*", schema: "public", table: "docs" }, p => {
      const r = p.eventType === "DELETE" ? p.old : p.new; if (!r || !r.collection) return;
      const m = cache[r.collection]; if (!m) return;
      if (p.eventType === "DELETE") m.delete(r.id); else m.set(r.id, fresh(r.data || {}));
      notify(r.collection);
    }).subscribe();
  }
  async function load(c) {
    if (cache[c]) return;
    const { data, error } = await sb.from("docs").select("id,data").eq("collection", c).limit(5000);
    if (error) throw error;
    cache[c] = new Map(data.map(r => [r.id, fresh(r.data || {})]));
  }
  const clean = o => JSON.parse(JSON.stringify(o)); // Dates -> ISO strings
  // Serve media via /m/ (same files as /media/) so browsers that remembered old "missing" answers fetch fresh.
  const fresh = v => typeof v === "string" ? v.replace(/^media\//, "m/") : Array.isArray(v) ? v.map(fresh) : v && typeof v === "object" ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, fresh(x)])) : v;

  /* ---------- wake Claude right away when something needs it (see api/nudge.js) ---------- */
  let nudgeT = null;
  const needsClaude = o => o && (o.threadPending === true || o.status === "changes" || o.status === "making" || (o.cover && o.cover.status === "changes") || o.request);
  function nudge(c, id, obj) {
    if (obj && obj.threadPending === true && c && id) {
      (async () => { try { const { data } = await sb.auth.getSession(); const t = data && data.session && data.session.access_token;
        if (t) fetch("/api/reply", { method: "POST", headers: { Authorization: "Bearer " + t, "Content-Type": "application/json" }, body: JSON.stringify({ col: c, id }) }).catch(() => {}); } catch (e) {} })();
    }
    clearTimeout(nudgeT);
    nudgeT = setTimeout(async () => {
      try { const { data } = await sb.auth.getSession(); const t = data && data.session && data.session.access_token;
        if (t) fetch("/api/nudge", { method: "POST", headers: { Authorization: "Bearer " + t } }).catch(() => {}); } catch (e) {}
    }, 1500);
  }
  function docRef(path) {
    const [c, ...rest] = path.split("/"); const id = rest.join("/");
    return {
      id,
      async get() { await load(c); const d = cache[c].get(id); return { id, exists: !!d, data: () => d }; },
      async set(obj) {
        const { error } = await sb.from("docs").upsert({ collection: c, id, data: clean(obj), updated_at: new Date().toISOString() });
        if (error) throw denied(error);
        if (cache[c]) { cache[c].set(id, fresh(clean(obj))); notify(c); }
        if (needsClaude(obj)) nudge(c, id, obj);
      },
      async update(patch) {
        const { data, error } = await sb.rpc("doc_merge", { c, i: id, patch: clean(patch) });
        if (error) throw denied(error);
        if (!data) throw err("invalid_argument", "not allowed or not found");
        if (cache[c] && cache[c].has(id)) { cache[c].set(id, { ...cache[c].get(id), ...fresh(clean(patch)) }); notify(c); }
        if (needsClaude(patch)) nudge(c, id, patch);
      },
      async delete() {
        const { error } = await sb.from("docs").delete().eq("collection", c).eq("id", id);
        if (error) throw denied(error);
        if (cache[c]) { cache[c].delete(id); notify(c); }
      },
      onSnapshot(cb, onErr) {
        const fire = () => { const d = cache[c] && cache[c].get(id); cb({ id, exists: !!d, data: () => d }); };
        (listeners[c] = listeners[c] || new Set()).add(fire);
        load(c).then(() => { live(); fire(); }).catch(e => onErr && onErr(e));
        return () => listeners[c].delete(fire);
      }
    };
  }
  function colRef(c) {
    return {
      doc: id => docRef(c + "/" + id),
      async get() { await load(c); return snapOf(c); },
      async add(obj) { const id = (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random().toString(36).slice(2)).replace(/-/g, "").slice(0, 20); await docRef(c + "/" + id).set(obj); return { id }; },
      onSnapshot(cb, onErr) {
        const fire = () => cb(snapOf(c));
        (listeners[c] = listeners[c] || new Set()).add(fire);
        load(c).then(() => { live(); fire(); }).catch(e => onErr && onErr(e));
        return () => listeners[c].delete(fire);
      }
    };
  }
  const db = { collection: colRef, doc: docRef };

  /* ---------- downloads ---------- */
  const downloads = {
    async save({ filename, data }) {
      const url = URL.createObjectURL(data instanceof Blob ? data : new Blob([data]));
      const a = document.createElement("a"); a.href = url; a.download = filename || "download";
      document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 30000);
    }
  };

  /* ---------- assets: feedback attachments in Supabase Storage (served at /_blob/<id>) ---------- */
  const assets = {
    async upload(file, opts) {
      if (file.size > 20 * 1024 * 1024) throw err("too_large");
      const type = (opts && opts.type) || file.type || "";
      if (!/^(video\/(mp4|webm|quicktime)|image\/)/.test(type)) throw err("unsupported_type");
      const ext = (file.name.split(".").pop() || "bin").toLowerCase().replace(/[^a-z0-9]/g, "");
      const id = (crypto.randomUUID ? crypto.randomUUID() : String(Date.now())) + "." + ext;
      const { error } = await sb.storage.from("attachments").upload(id, file, { contentType: type, upsert: false });
      if (error) throw err("failed", error.message);
      return { id, url: sb.storage.from("attachments").getPublicUrl(id).data.publicUrl };
    }
  };

  /* ---------- dictation: browser speech recognition (Chrome, Safari incl. iPhone) ---------- */
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  const dictation = SR ? (() => {
    let rec = null, on = false; const hp = new Set(), hf = new Set(), hs = new Set();
    const state = (s, reason) => hs.forEach(f => f({ state: s, reason }));
    return {
      active: () => on,
      onPartial: f => hp.add(f), onFinal: f => hf.add(f), onState: f => hs.add(f),
      start({ language } = {}) {
        return new Promise((res, rej) => {
          rec = new SR(); rec.lang = language || "hi-IN"; rec.interimResults = true; rec.continuous = true;
          rec.onstart = () => { on = true; state("listening"); res(); };
          rec.onresult = ev => {
            let interim = "";
            for (let i = ev.resultIndex; i < ev.results.length; i++) {
              const t = ev.results[i][0].transcript;
              if (ev.results[i].isFinal) hf.forEach(f => f({ text: " " + t.trim() })); else interim += t;
            }
            hp.forEach(f => f({ text: interim }));
          };
          rec.onerror = e => { on = false; const code = e.error === "not-allowed" ? "not_granted" : e.error === "language-not-supported" ? "unavailable" : e.error === "aborted" ? "stopped" : "failed"; state("idle", code); rej(err(code)); };
          rec.onend = () => { on = false; hp.forEach(f => f({ text: "" })); state("idle"); };
          state("starting");
          try { rec.start(); } catch (e) { on = false; state("idle"); rej(err("failed")); }
        });
      },
      async stop() { if (rec) rec.stop(); }
    };
  })() : null;

  /* No built-in speech recognition (e.g. Chrome on iPhone, WhatsApp/Gmail in-app browser) or it failed:
     fall back to the phone keyboard's own mic, which works everywhere and understands Hindi. */
  const keyboardDictation = {
    active: () => false, onPartial() {}, onFinal() {}, onState() {}, async stop() {},
    start() { return Promise.reject(err("keyboard")); }
  };
  document.addEventListener("click", e => {
    const m = e.target.closest && e.target.closest('[data-mic],[data-a="mic"],#ideaMic'); if (!m) return;
    if (dictation && !micBroken) return;
    const ta = m.id === "ideaMic" ? document.getElementById("ideaTxt") : (m.closest(".fb") || document).querySelector("textarea");
    if (ta) ta.focus(); // inside the tap, so the phone keyboard opens
  }, true);
  let micBroken = false;
  if (dictation) { const st = dictation.start; dictation.start = o => st(o).catch(e => { if (["failed", "not_granted", "unavailable"].includes(e.code) && o && o.language === "en-IN") micBroken = true; throw e; }); }

  const user = { me: async () => ({ id: me.id, email: me.email, isOwner: me.isOwner }) };

  window.claude = {
    async use(name) {
      if (name === "downloads") return downloads;
      if (name === "dictation") return dictation || keyboardDictation;
      await ready;
      if (name === "db") return db;
      if (name === "user") return user;
      if (name === "assets") return assets;
      throw err("unavailable");
    }
  };
})();
