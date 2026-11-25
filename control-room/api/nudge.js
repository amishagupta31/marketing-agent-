// Wakes the Claude watcher on GitHub right after someone sends a chat / change request in the Control Room,
// so replies come in ~2-4 minutes on the client's own Claude subscription (no per-use API cost).
// Needs one Vercel env var (Sharad sets it): GITHUB_DISPATCH_TOKEN = fine-grained GitHub token,
// repo Sanidhiaitest/gomax_marketing_agent, permission "Actions: Read and write".
const SB_URL = "https://dmpyizhgwuogusqoftxr.supabase.co";
const SB_KEY = "sb_publishable_kR31LcsysarL7ShO21_eLw_GenC6jNx";
const REPO = process.env.GITHUB_REPO || "Sanidhiaitest/gomax_marketing_agent";
let last = 0; // per-instance cooldown

module.exports = async (req, res) => {
  if (req.method !== "POST") return res.status(405).json({ ok: false });
  const auth = req.headers.authorization || "";
  if (!auth.startsWith("Bearer ")) return res.status(401).json({ ok: false, why: "sign in" });
  // Only signed-in Control Room users can wake the agent.
  const u = await fetch(SB_URL + "/auth/v1/user", { headers: { apikey: SB_KEY, Authorization: auth } });
  if (!u.ok) return res.status(401).json({ ok: false, why: "sign in" });
  const token = process.env.GITHUB_DISPATCH_TOKEN;
  if (!token) return res.status(200).json({ ok: false, why: "not set up: GITHUB_DISPATCH_TOKEN missing, the 15-min check still runs" });
  if (Date.now() - last < 45000) return res.status(200).json({ ok: true, queued: "already waking" });
  // Don't stack runs: if a watcher run is queued or running, it will pick this up.
  const h = { Authorization: "Bearer " + token, Accept: "application/vnd.github+json", "User-Agent": "gomax-control-room" };
  const runs = await fetch(`https://api.github.com/repos/${REPO}/actions/workflows/agents.yml/runs?per_page=5`, { headers: h }).then(r => r.json()).catch(() => ({}));
  const busy = (runs.workflow_runs || []).some(r => r.status === "queued" || (r.status === "in_progress" && Date.now() - Date.parse(r.run_started_at) < 60000));
  if (busy) return res.status(200).json({ ok: true, queued: "run already starting" });
  const r = await fetch(`https://api.github.com/repos/${REPO}/actions/workflows/agents.yml/dispatches`, {
    method: "POST", headers: { ...h, "Content-Type": "application/json" },
    body: JSON.stringify({ ref: "main", inputs: { agent: "watcher" } })
  });
  last = Date.now();
  return res.status(200).json({ ok: r.status === 204, status: r.status });
};
