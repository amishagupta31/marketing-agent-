// Instant replies in the Control Room chat (seconds, not minutes), via the Claude API.
// Needs one Vercel env var (Sharad sets it): ANTHROPIC_API_KEY. Optional: ANTHROPIC_MODEL (default claude-sonnet-5-5).
// Reads the post/idea and its chat with the signed-in user's own login (row-level security applies),
// asks Claude, writes the reply into the same chat. If the request needs real work on media
// (new version, edit a video, make a cover), the reply says so and the GitHub agent is woken to do it.
const SB_URL = "https://dmpyizhgwuogusqoftxr.supabase.co";
const SB_KEY = "sb_publishable_kR31LcsysarL7ShO21_eLw_GenC6jNx";
const REPO = process.env.GITHUB_REPO || "Sanidhiaitest/gomax_marketing_agent";
const COLS = ["posts", "aiReels", "ideas"];

const RULES = `You are Claude, GoMax Industries' social media teammate, replying inside the GoMax Control Room chat.
GoMax makes tile adhesives and grouts ("GoMax — The Adhesive Makers"). Audience: masons (mistri), contractors, architects, homeowners. Goal: virality, followers, reach.
Reply like a teammate on WhatsApp: short, warm, Hinglish or English (match the user), 1-4 lines.
Hard rules: never post, comment or DM anything; Sharad approves every exact version. Never invent numbers, claims, customers or tests. Never make AI content of Tiku Talsania (real clips only). Real GoMax bag photos only. No ad spend. Before any AI generation say the tool and cost and wait for a yes. Higgsfield only if Sharad asks for it.
You can answer questions, give opinions, suggest hooks/captions/ideas, and rewrite caption text right here.
You cannot edit media yourself in this chat. If the message asks for a change to the video/image/carousel/cover, or to make something new, say exactly what will change, and set needs_agent true: the making agent picks it up within minutes and puts the new version in the Inbox.
If this chat is a "Make one like this" request (the post has refUrl or the message has an attached video), you cannot watch videos here: say in one line that you are studying it and the full plan with tool and cost comes in a few minutes, and set needs_agent true.
Output ONLY JSON: {"reply": "...", "needs_agent": true|false, "caption": "<full new caption, only if the user asked you to change the caption>"}`;

const now = () => new Date().toLocaleString("en-IN", { timeZone: "Asia/Kolkata", day: "numeric", month: "short", hour: "numeric", minute: "2-digit" });

async function wakeAgent() {
  const t = process.env.GITHUB_DISPATCH_TOKEN; if (!t) return false;
  const r = await fetch(`https://api.github.com/repos/${REPO}/actions/workflows/agents.yml/dispatches`, {
    method: "POST", headers: { Authorization: "Bearer " + t, Accept: "application/vnd.github+json", "User-Agent": "gomax-control-room", "Content-Type": "application/json" },
    body: JSON.stringify({ ref: "main", inputs: { agent: "watcher" } }) }).catch(() => null);
  return !!(r && r.status === 204);
}

module.exports = async (req, res) => {
  if (req.method !== "POST") return res.status(405).json({ ok: false });
  const auth = req.headers.authorization || "";
  if (!auth.startsWith("Bearer ")) return res.status(401).json({ ok: false, why: "sign in" });
  // Verify the caller before the answer can say anything about this deployment.
  const who = await fetch(SB_URL + "/auth/v1/user", { headers: { apikey: SB_KEY, Authorization: auth } }).catch(() => null);
  if (!who || !who.ok) return res.status(401).json({ ok: false, why: "sign in" });
  const key = process.env.ANTHROPIC_API_KEY;
  if (!key) return res.status(200).json({ ok: false, why: "ANTHROPIC_API_KEY not set" });
  let body = req.body; if (typeof body === "string") { try { body = JSON.parse(body); } catch { body = {}; } }
  const { col, id } = body || {};
  if (!COLS.includes(col) || !id || String(id).length > 120) return res.status(400).json({ ok: false });
  const H = { apikey: SB_KEY, Authorization: auth, "Content-Type": "application/json" };

  const rows = await fetch(`${SB_URL}/rest/v1/docs?collection=eq.${col}&id=eq.${encodeURIComponent(id)}&select=data`, { headers: H }).then(r => r.ok ? r.json() : null).catch(() => null);
  if (!rows || !rows[0]) return res.status(404).json({ ok: false });
  const d = rows[0].data || {};
  const thread = d.thread || [];
  if (!d.threadPending || !thread.length || thread[thread.length - 1].who === "claude") return res.status(200).json({ ok: true, skipped: "nothing new" });

  const ctx = { title: d.title, format: d.format, date: d.date, status: d.status, version: d.version, series: d.series,
    caption: d.caption, why: d.why, audio: d.audio, hooks: d.hooks, script: d.script, note: d.note, refUrl: d.refUrl,
    history: (d.history || []).slice(-6).map(h => h.what) };
  const msgs = thread.slice(-16).map(m => ({ role: m.who === "claude" ? "assistant" : "user", content: String(m.text || "(attachment)").slice(0, 4000) + ((m.attachments || []).length ? " [attached: " + m.attachments.map(a => a.name || a.id).join(", ") + "]" : "") }));
  while (msgs.length && msgs[0].role === "assistant") msgs.shift();
  const merged = []; for (const m of msgs) { if (merged.length && merged[merged.length - 1].role === m.role) merged[merged.length - 1].content += "\n" + m.content; else merged.push({ ...m }); }

  const ai = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST", headers: { "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({ model: process.env.ANTHROPIC_MODEL || "claude-sonnet-5-5", max_tokens: 800,
      system: RULES + "\n\nThe " + (col === "ideas" ? "idea" : "post") + " this chat is about:\n" + JSON.stringify(ctx).slice(0, 8000), messages: merged })
  }).then(r => r.json()).catch(e => ({ error: String(e) }));
  const text = ai && ai.content && ai.content[0] && ai.content[0].text;
  if (!text) return res.status(502).json({ ok: false, why: "claude", detail: ai && ai.error });
  let out; try { out = JSON.parse(text.slice(text.indexOf("{"), text.lastIndexOf("}") + 1)); } catch { out = { reply: text, needs_agent: false }; }

  // Re-read just before writing so a message sent while Claude was thinking is never lost.
  const again = await fetch(`${SB_URL}/rest/v1/docs?collection=eq.${col}&id=eq.${encodeURIComponent(id)}&select=data`, { headers: H }).then(r => r.ok ? r.json() : null).catch(() => null);
  const latest = (again && again[0] && again[0].data && again[0].data.thread) || thread;
  const newer = latest.length > thread.length && latest.slice(thread.length).some(m => m.who !== "claude");
  if (latest.length > thread.length && latest.slice(thread.length).every(m => m.who === "claude")) return res.status(200).json({ ok: true, skipped: "already answered" });
  const patch = { thread: [...latest, { who: "claude", text: String(out.reply || "").slice(0, 3000), when: now() }].slice(-60), threadPending: !!out.needs_agent || newer };
  if (out.caption && col !== "ideas") { patch.captionSuggestion = String(out.caption).slice(0, 2200); }
  const w = await fetch(`${SB_URL}/rest/v1/rpc/doc_merge`, { method: "POST", headers: H, body: JSON.stringify({ c: col, i: id, patch }) });
  if (!w.ok) return res.status(500).json({ ok: false, why: "save" });
  const woke = out.needs_agent ? await wakeAgent() : false;
  return res.status(200).json({ ok: true, needs_agent: !!out.needs_agent, woke });
};
