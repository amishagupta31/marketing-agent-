// Instagram, the official way (the same way Scalio does it). New Meta apps (from late Oct 2026) use "Instagram API with
// Unified login" = Facebook Login for Business with a configuration (config_id) that grants an Instagram account as a
// business asset and returns a system-user token that never expires. Publishing goes through graph.facebook.com.
// No passwords, no app automation: the account owner signs in on instagram.com and grants permissions;
// we get a token and publish through Meta's Content Publishing API. That is why the account is not at risk.
//
// Vercel env vars (Settings → Environment Variables):
//   META_APP_SECRET                developers.facebook.com → app "Marketing control room" → App settings → Basic → App secret
//   META_APP_ID (optional, default 2848547265546140), META_CONFIG_ID (optional, default 1463737938650106)
//   SUPABASE_SECRET_KEY            service key of the GoMax Supabase project (stores tokens in public.ig_connections)
//   CRON_SECRET                    any long random string; the scheduler sends it to publish due posts
//   IG_API_VERSION (optional, default v23.0)
//
// Actions (all on /api/ig):
//   POST ?action=start    {account}   owner only → returns the instagram.com sign-in URL
//   GET  ?action=callback             instagram.com sends the owner back here → token saved → back to Settings
//   POST ?action=publish  {postId, account}  owner "Post now", or the scheduler with header x-cron-secret
//   POST ?action=due                  scheduler: publish every approved, due post for accounts set to "Claude posts"
const crypto = require("crypto");
const SB_URL = "https://dmpyizhgwuogusqoftxr.supabase.co";
const SB_PUB = "sb_publishable_kR31LcsysarL7ShO21_eLw_GenC6jNx";
const SITE = process.env.SITE_URL || "https://gomax-control-room.vercel.app";
const V = process.env.IG_API_VERSION || "v23.0";
const G = `https://graph.facebook.com/${V}`;
const APP_ID = process.env.META_APP_ID || "2848547265546140";
const CONFIG_ID = process.env.META_CONFIG_ID || "1463737938650106";
const REDIRECT = `${SITE}/api/ig?action=callback`;

const env = k => process.env[k] || "";
const svc = () => ({ apikey: env("SUPABASE_SECRET_KEY"), Authorization: "Bearer " + env("SUPABASE_SECRET_KEY"), "Content-Type": "application/json" });
const sign = s => crypto.createHmac("sha256", env("META_APP_SECRET")).update(s).digest("hex").slice(0, 32);
// Constant-time comparison for anything secret (OAuth state signature, cron secret).
const sameSecret = (a, b) => {
  const x = Buffer.from(String(a == null ? "" : a), "utf8"), y = Buffer.from(String(b == null ? "" : b), "utf8");
  return x.length > 0 && x.length === y.length && crypto.timingSafeEqual(x, y);
};
const now = () => new Date().toLocaleString("en-IN", { timeZone: "Asia/Kolkata", day: "numeric", month: "short", hour: "numeric", minute: "2-digit" });
const abs = u => !u ? "" : /^https?:/.test(u) ? u : `${SITE}/${String(u).replace(/^\/+/, "").replace(/^m\//, "media/")}`;

async function sbGet(path) { const r = await fetch(`${SB_URL}/rest/v1/${path}`, { headers: svc() }); if (!r.ok) throw new Error("db " + r.status); return r.json(); }
async function getDoc(col, id) { const r = await sbGet(`docs?collection=eq.${col}&id=eq.${encodeURIComponent(id)}&select=data`); return r[0] ? r[0].data : null; }
async function mergeDoc(col, id, patch) {
  const cur = (await getDoc(col, id)) || {};
  const r = await fetch(`${SB_URL}/rest/v1/docs`, { method: "POST", headers: { ...svc(), Prefer: "resolution=merge-duplicates" },
    body: JSON.stringify({ collection: col, id, data: { ...cur, ...patch }, updated_at: new Date().toISOString() }) });
  if (!r.ok) throw new Error("db write " + r.status);
}
async function ownerFrom(req) {
  const auth = req.headers.authorization || ""; if (!auth.startsWith("Bearer ")) return null;
  const u = await fetch(`${SB_URL}/auth/v1/user`, { headers: { apikey: SB_PUB, Authorization: auth } }); if (!u.ok) return null;
  const email = ((await u.json()).email || "").toLowerCase();
  const m = await sbGet(`members?email=eq.${encodeURIComponent(email)}&select=role`);
  return m[0] && m[0].role === "owner" ? email : null;
}
async function igPost(path, params) {
  const r = await fetch(`${G}/${path}`, { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: new URLSearchParams(params) });
  const j = await r.json(); if (j.error) throw new Error(j.error.message || "Instagram error"); return j;
}
async function igGet(path, params) {
  const r = await fetch(`${G}/${path}?${new URLSearchParams(params)}`); const j = await r.json(); if (j.error) throw new Error(j.error.message || "Instagram error"); return j;
}
async function waitReady(id, token) {
  for (let i = 0; i < 25; i++) {
    const s = await igGet(id, { fields: "status_code", access_token: token });
    if (s.status_code === "FINISHED") return;
    if (s.status_code === "ERROR" || s.status_code === "EXPIRED") throw new Error("Instagram could not process the file (" + s.status_code + ")");
    await new Promise(r => setTimeout(r, 2000));
  }
  throw new Error("Instagram is still processing the video; try again in a minute");
}
async function tokenFor(account) {
  const c = (await sbGet(`ig_connections?account_id=eq.${encodeURIComponent(account)}&select=*`))[0];
  if (!c) throw new Error("This account isn't connected yet (Settings → Instagram accounts → Connect)");
  return c; // system-user token from Unified login: never expires
}
// ---- Upload-Post (beta fallback while Meta's own login is held back): an approved scheduler with an API.
const UP = "https://api.upload-post.com";
const upHead = () => ({ Authorization: "Apikey " + env("UPLOAD_POST_API_KEY") });
const upUser = acc => "cr-" + acc;
async function upJson(method, path, body) {
  const r = await fetch(UP + path, { method, headers: { ...upHead(), ...(body ? { "Content-Type": "application/json" } : {}) }, body: body ? JSON.stringify(body) : undefined });
  const j = await r.json().catch(() => ({})); if (!r.ok && r.status !== 409) throw new Error(j.message || j.error || ("Upload-Post " + r.status)); return j;
}
async function upPublish(p, account, appr) {
  const m = p.media || {}, fmt = String(p.format || "").toLowerCase(), fd = new FormData();
  fd.append("user", upUser(account)); fd.append("platform[]", "instagram"); fd.append("title", p.caption || ""); fd.append("is_ai_generated", "true");
  let path;
  if (m.type === "video" && m.src) {
    path = "/api/upload"; fd.append("video", abs(m.src)); fd.append("async_upload", "true");
    if (fmt.startsWith("story")) fd.append("media_type", "STORIES");
    const coverAppr = await getDoc("approvals", p.id + "__cover");
    if (p.cover && p.cover.src && coverAppr && coverAppr.decision === "yes") fd.append("cover_url", abs(p.cover.src));
  } else if ((m.slides || []).length) {
    path = "/api/upload_photos"; (m.slides || []).slice(0, 10).forEach(u => fd.append("photos[]", abs(u))); fd.append("async_upload", "true");
    if (fmt.startsWith("story")) fd.append("media_type", "STORIES");
  } else throw new Error("This post has no media to publish");
  const r = await fetch(UP + path, { method: "POST", headers: upHead(), body: fd });
  const j = await r.json().catch(() => ({}));
  if (!r.ok || j.success === false) throw new Error((j.message || j.error || "Upload-Post " + r.status) + (r.status === 429 ? " (free plan: 10 uploads a month used up)" : ""));
  const ig = j.results && j.results.instagram || {};
  return { id: ig.post_id || j.request_id || j.job_id || "", permalink: ig.url || "", requestId: j.request_id || "", via: "upload-post" };
}
function approvedNow(p, appr) { return appr && appr.decision === "yes" && appr.version === (p.version || 1); }

async function publishPost(postId, account, by) {
  const p = await getDoc("posts", postId); if (!p) throw new Error("No such post");
  const appr = await getDoc("approvals", postId);
  if (!approvedNow(p, appr)) throw new Error("Only an approved post (this exact version) can be published");
  if (!(p.accounts && p.accounts.length ? p.accounts : ["main"]).includes(account)) throw new Error("This post isn't set for that account");
  if (p.published && p.published[account]) return { already: true, ...p.published[account] };
  const accInfo = ((((await getDoc("meta", "accounts")) || {}).list) || []).find(a => a.id === account) || {};
  if (accInfo.provider === "uploadpost") {
    const rec = { ...(await upPublish(p, account, appr)), at: new Date().toISOString(), by };
    await mergeDoc("posts", postId, { published: { ...(p.published || {}), [account]: rec },
      history: [...(p.history || []), { when: now(), what: `Sent to Instagram ${accInfo.handle || account} via Upload-Post${rec.permalink ? ": " + rec.permalink : " (processing; link appears when done)"}`, by }].slice(-30) });
    return rec;
  }
  const c = await tokenFor(account), uid = c.ig_user_id, tok = c.token, m = p.media || {};
  const fmt = String(p.format || "").toLowerCase(), caption = p.caption || "";
  let creation;
  if (fmt.startsWith("story")) {
    const src = m.type === "video" ? m.src : (m.slides || [])[0];
    const j = await igPost(`${uid}/media`, { media_type: "STORIES", [m.type === "video" ? "video_url" : "image_url"]: abs(src), access_token: tok });
    await waitReady(j.id, tok); creation = j.id;
  } else if (m.type === "video" && m.src) {
    const coverAppr = await getDoc("approvals", postId + "__cover");
    const params = { media_type: "REELS", video_url: abs(m.src), caption, share_to_feed: "true", access_token: tok };
    if (p.cover && p.cover.src && coverAppr && coverAppr.decision === "yes") params.cover_url = abs(p.cover.src);
    const j = await igPost(`${uid}/media`, params); await waitReady(j.id, tok); creation = j.id;
  } else if ((m.slides || []).length > 1) {
    const kids = [];
    for (const s of m.slides.slice(0, 10)) {
      const isVid = /\.mp4$/i.test(s);
      const k = await igPost(`${uid}/media`, { is_carousel_item: "true", [isVid ? "video_url" : "image_url"]: abs(s), ...(isVid ? { media_type: "VIDEO" } : {}), access_token: tok });
      if (isVid) await waitReady(k.id, tok); kids.push(k.id);
    }
    const j = await igPost(`${uid}/media`, { media_type: "CAROUSEL", children: kids.join(","), caption, access_token: tok }); await waitReady(j.id, tok); creation = j.id;
  } else if ((m.slides || [])[0]) {
    const j = await igPost(`${uid}/media`, { image_url: abs(m.slides[0]), caption, access_token: tok }); await waitReady(j.id, tok); creation = j.id;
  } else throw new Error("This post has no media to publish");
  const pub = await igPost(`${uid}/media_publish`, { creation_id: creation, access_token: tok });
  const info = await igGet(pub.id, { fields: "permalink", access_token: tok }).catch(() => ({}));
  const rec = { id: pub.id, permalink: info.permalink || "", at: new Date().toISOString(), by };
  await mergeDoc("posts", postId, { published: { ...(p.published || {}), [account]: rec },
    history: [...(p.history || []), { when: now(), what: `Published on ${c.username ? "@" + c.username : account}${info.permalink ? ": " + info.permalink : ""}`, by }].slice(-30) });
  return rec;
}
function dueIST(p) {
  const t = String(p.time || "7:30 pm").match(/(\d{1,2})(?::(\d{2}))?\s*(am|pm)?/i); if (!t || !p.date) return false;
  let h = +t[1] % 12; if ((t[3] || "pm").toLowerCase() === "pm") h += 12;
  const when = Date.parse(`${p.date}T${String(h).padStart(2, "0")}:${t[2] || "00"}:00+05:30`);
  return when <= Date.now() && Date.now() - when < 36 * 3600e3;
}

module.exports = async (req, res) => {
  const action = (req.query && req.query.action) || "";
  let body = req.body; if (typeof body === "string") { try { body = JSON.parse(body); } catch { body = {}; } } body = body || {};
  if (!env("SUPABASE_SECRET_KEY")) return res.status(200).json({ ok: false, why: "SUPABASE_SECRET_KEY is needed in Vercel" });
  try {
    if ((action === "upconnect" || action === "upcheck") && req.method === "POST") {
      if (!(await ownerFrom(req))) return res.status(403).json({ ok: false, why: "Only the owner can connect Instagram" });
      if (!env("UPLOAD_POST_API_KEY")) return res.status(200).json({ ok: false, why: "Add UPLOAD_POST_API_KEY in Vercel first" });
      const acc = String(body.account || ""); if (!/^[a-z0-9_-]{1,20}$/.test(acc)) return res.status(400).json({ ok: false });
      if (action === "upconnect") {
        await upJson("POST", "/api/uploadposts/users", { username: upUser(acc), display_name: acc }).catch(() => {});
        const j = await upJson("POST", "/api/uploadposts/users/generate-jwt", { username: upUser(acc) });
        return res.status(200).json({ ok: true, url: j.access_url });
      }
      const u = await upJson("GET", `/api/uploadposts/users/${upUser(acc)}`);
      const prof = u.profile || u.user || u; const ig = (prof.social_accounts || {}).instagram;
      const handle = ig && (ig.username || ig.handle || ig.display_name) || "";
      const accts = (await getDoc("meta", "accounts")) || { list: [] };
      await mergeDoc("meta", "accounts", { list: (accts.list || []).map(a => a.id === acc ? { ...a, provider: "uploadpost", connected: !!ig, connectedAt: ig ? now() : a.connectedAt, handle: handle ? "@" + String(handle).replace(/^@/, "") : a.handle } : a) });
      return res.status(200).json({ ok: true, connected: !!ig, handle });
    }
    if ((action === "start" || action === "callback") && !env("META_APP_SECRET")) return res.status(200).json({ ok: false, why: "META_APP_SECRET is needed in Vercel" });
    if (action === "start" && req.method === "POST") {
      if (!(await ownerFrom(req))) return res.status(403).json({ ok: false, why: "Only the owner can connect Instagram" });
      const acc = String(body.account || ""); if (!/^[a-z0-9_-]{1,20}$/.test(acc)) return res.status(400).json({ ok: false });
      const exp = Date.now() + 15 * 60e3, state = `${acc}.${exp}.${sign(acc + "." + exp)}`;
      const url = `https://www.facebook.com/${V}/dialog/oauth?client_id=${APP_ID}&config_id=${CONFIG_ID}&display=popup&override_default_response_type=true&redirect_uri=${encodeURIComponent(REDIRECT)}&response_type=code&state=${encodeURIComponent(state)}&prompt=login`;
      return res.status(200).json({ ok: true, url });
    }
    if (action === "callback" && req.method === "GET") {
      const [acc, exp, sig] = String(req.query.state || "").split(".");
      if (!acc || !sameSecret(sign(acc + "." + exp), sig) || +exp < Date.now()) return res.redirect(302, `${SITE}/#settings`);
      if (req.query.error || !req.query.code) return res.redirect(302, `${SITE}/?ig=cancelled#settings`);
      const tk = await fetch(`${G}/oauth/access_token?${new URLSearchParams({ client_id: APP_ID, client_secret: env("META_APP_SECRET"), redirect_uri: REDIRECT, code: String(req.query.code) })}`).then(r => r.json());
      if (!tk.access_token) throw new Error((tk.error && tk.error.message) || "Meta sign-in failed");
      const token = tk.access_token;
      // Find the Instagram account(s) this login granted: system-user path first, then the Page-linked path.
      let igs = [];
      const a1 = await fetch(`${G}/me/assigned_instagram_accounts?fields=id,username&access_token=${token}`).then(r => r.json()).catch(() => ({}));
      if (a1.data && a1.data.length) igs = a1.data.map(x => ({ id: x.id, username: x.username }));
      if (!igs.length) {
        const a2 = await fetch(`${G}/me/accounts?fields=instagram_business_account{id,username}&access_token=${token}`).then(r => r.json()).catch(() => ({}));
        igs = (a2.data || []).filter(p => p.instagram_business_account).map(p => ({ id: p.instagram_business_account.id, username: p.instagram_business_account.username }));
      }
      if (!igs.length) throw new Error("No Instagram account was shared in the Meta sign-in");
      const accts0 = (await getDoc("meta", "accounts")) || { list: [] };
      const want = String(((accts0.list || []).find(a => a.id === acc) || {}).handle || "").replace(/^@/, "").toLowerCase();
      const me = igs.find(x => (x.username || "").toLowerCase() === want) || igs[0];
      me.user_id = me.id; me.account_type = "BUSINESS";
      const saved = await fetch(`${SB_URL}/rest/v1/ig_connections`, { method: "POST", headers: { ...svc(), Prefer: "resolution=merge-duplicates" },
        body: JSON.stringify({ account_id: acc, ig_user_id: String(me.user_id), username: me.username || "", account_type: me.account_type || "", token, workspace_id: "gomax", created_at: new Date().toISOString(), refreshed_at: new Date().toISOString() }) });
      // Never report a connection we did not store: without this the account is marked connected with no token.
      if (!saved.ok) throw new Error("db write " + saved.status + " (token not saved)");
      const accts = (await getDoc("meta", "accounts")) || { list: [] };
      const others = igs.filter(x => x.id !== me.id).map(x => "@" + x.username);
      const list = (accts.list || []).map(a => a.id === acc ? { ...a, handle: me.username ? "@" + me.username : a.handle, connected: true, connectedAt: now(), alsoShared: others } : a);
      await mergeDoc("meta", "accounts", { list });
      return res.redirect(302, `${SITE}/?ig=connected#settings`);
    }
    if (action === "publish" && req.method === "POST") {
      const cron = !!env("CRON_SECRET") && sameSecret(req.headers["x-cron-secret"], env("CRON_SECRET"));
      const owner = cron ? null : await ownerFrom(req);
      if (!cron && !owner) return res.status(403).json({ ok: false, why: "Only the owner can publish" });
      const rec = await publishPost(String(body.postId || ""), String(body.account || ""), cron ? "Claude (scheduled)" : "Sharad (Post now)");
      return res.status(200).json({ ok: true, ...rec });
    }
    if (action === "due" && req.method === "POST") {
      if (!env("CRON_SECRET") || !sameSecret(req.headers["x-cron-secret"], env("CRON_SECRET"))) return res.status(403).json({ ok: false });
      const accts = ((await getDoc("meta", "accounts")) || {}).list || [];
      const auto = accts.filter(a => a.postedBy === "claude" && a.connected).map(a => a.id);
      const rows = await sbGet("docs?collection=eq.posts&select=id,data");
      const done = [], failed = [];
      for (const { id, data: p } of rows) {
        if (p.status === "archived" || !dueIST(p)) continue;
        for (const a of auto) {
          if (!(p.accounts || ["main"]).includes(a) || (p.published && p.published[a])) continue;
          const appr = await getDoc("approvals", id); if (!approvedNow(p, appr)) continue;
          try { done.push({ id, a, ...(await publishPost(id, a, "Claude (scheduled)")) }); } catch (e) { failed.push({ id, a, why: String(e.message || e) }); }
        }
      }
      return res.status(200).json({ ok: true, done, failed });
    }
    return res.status(405).json({ ok: false });
  } catch (e) {
    if (action === "callback") return res.redirect(302, `${SITE}/?ig=failed#settings`);
    return res.status(200).json({ ok: false, why: String(e.message || e) });
  }
};
