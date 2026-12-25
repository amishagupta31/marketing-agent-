"use client";
import { useStore } from "@/lib/store";
import { useAuth } from "@/lib/auth";
import { Icon } from "@/lib/icons";
import { Pill } from "@/components/ui/Pill";
import { ST, RULES, DEF_BIZ } from "@/lib/vocab";
import type { Business } from "@/lib/types";

export function AdminPanel() {
  const { businesses, raw, biz: currentBiz, setBiz, setTab, beat, agents } = useStore();
  const { isOwner } = useAuth();

  if (!isOwner) {
    return (
      <div className="state t-warn" style={{ maxWidth: 420, margin: "40px auto" }}>
        <Icon name="lock" size={18} />
        <div>
          <b>Owner access only</b>
          <small>Sign in with the owner account to view the admin panel.</small>
        </div>
      </div>
    );
  }

  const ws: Business[] = businesses.length ? businesses : DEF_BIZ;
  const allPosts = raw.posts ?? [];
  const allIdeas = raw.ideas ?? [];
  const allTasks = raw.tasks ?? [];

  const bizOf = (d: { business?: string }) => d.business ?? "gomax";

  const totalPosts = allPosts.length;
  const activePosts = allPosts.filter((p) => !["archived", "paused"].includes(p.status ?? "")).length;
  const liveIdeas = allIdeas.filter((i) => i.status !== "dropped").length;
  const busy = beat?.working?.length;

  const handleSwitch = (id: string) => {
    setBiz(id);
    setTab("inbox");
  };

  return (
    <div>
      {/* Hero */}
      <div className="adm-hero">
        <h2>Platform admin</h2>
        <p>
          Control Room · {ws.length} workspace{ws.length !== 1 ? "s" : ""} ·{" "}
          {new Date().toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "long" })}
        </p>
        <div className="adm-pills">
          <span className="adm-pill"><Icon name="grid" size={13} /> {ws.length} Workspace{ws.length !== 1 ? "s" : ""}</span>
          <span className="adm-pill"><Icon name="film" size={13} /> {activePosts} Active posts</span>
          <span className="adm-pill"><Icon name="bulb" size={13} /> {liveIdeas} Ideas</span>
          <span className="adm-pill">
            <i style={{ width: 8, height: 8, borderRadius: 9, background: busy ? "#fdb022" : beat ? "#47cd89" : "var(--ink3)", display: "inline-block", marginRight: 2 }} />
            {busy ? "Claude working" : "Claude ready"}
          </span>
        </div>
      </div>

      {/* KPIs */}
      <div className="kpis" style={{ marginBottom: 24 }}>
        <div className="kpi">
          <div className="k"><Icon name="grid" size={13} /> Workspaces</div>
          <div className="v">{ws.length}</div>
          <div className="s">all active</div>
        </div>
        <div className="kpi hot">
          <div className="k"><Icon name="film" size={13} /> Content</div>
          <div className="v">{activePosts}<small>/{totalPosts}</small></div>
          <div className="s">active / total posts</div>
        </div>
        <div className="kpi">
          <div className="k"><Icon name="bulb" size={13} /> Ideas</div>
          <div className="v">{liveIdeas}<small>/{allIdeas.length}</small></div>
          <div className="s">live / total</div>
        </div>
        <div className="kpi">
          <div className="k"><Icon name="bot" size={13} /> Agents</div>
          <div className="v">{agents.length}</div>
          <div className="s">{busy ? "working now" : "standing by"}</div>
        </div>
      </div>

      {/* Layout */}
      <div className="adm-layout">
        {/* Left: workspaces */}
        <div>
          <div className="sec">
            <div className="sech">
              <h2>Workspaces</h2>
              <span className="c">{ws.length} total</span>
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              {ws.map((w) => {
                const wPosts = allPosts.filter((p) => bizOf(p) === w.id);
                const wActive = wPosts.filter((p) => !["archived", "paused"].includes(p.status ?? "")).length;
                const wIdeas = allIdeas.filter((i) => bizOf(i) === w.id).length;
                const wTasks = allTasks.filter((t) => bizOf(t) === w.id && !t.done).length;
                const isCurrent = currentBiz === w.id;

                return (
                  <div key={w.id} className="card" style={{ overflow: "hidden" }}>
                    <div className="ws-bar" />
                    <div className="adm-ws">
                      <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                        <div style={{ width: 38, height: 38, borderRadius: 9, background: w.logo ? "var(--sunk)" : "var(--navy)", display: "grid", placeItems: "center", overflow: "hidden", flex: "none" }}>
                          {w.logo
                            ? <img src={w.logo} style={{ width: "100%", height: "100%", objectFit: "contain" }} alt={w.name} />
                            : <Icon name="grid" size={18} />
                          }
                        </div>
                        <div style={{ flex: 1, minWidth: 0 }}>
                          <div className="wn">{w.name}</div>
                          <div style={{ fontSize: 12, color: "var(--ink3)" }}>{w.id}</div>
                        </div>
                        {isCurrent && <span className="pill t-good" style={{ fontSize: 11.5 }}>Current</span>}
                      </div>
                      <div className="wm">
                        <span><Icon name="film" size={12} /> {wActive} active posts</span>
                        <span><Icon name="bulb" size={12} /> {wIdeas} ideas</span>
                        {wTasks > 0 && <span><Icon name="check" size={12} /> {wTasks} open tasks</span>}
                      </div>
                      <div className="wa">
                        <button className="btn sm" onClick={() => handleSwitch(w.id)}>
                          <Icon name="grid" size={13} /> View workspace
                        </button>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* Right: stats + agents + rules */}
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          {/* Content by status */}
          <div className="sec">
            <div className="sech"><h2>Content</h2></div>
            <div className="card">
              {(["planned", "making", "ready", "approved", "posted", "archived"] as const).map((st) => {
                const n = allPosts.filter((p) => p.status === st).length;
                if (!n) return null;
                const [label, cls] = ST[st] ?? [st, "t-neutral"];
                return (
                  <div key={st} className="adm-stat">
                    <span className="ak">{label}</span>
                    <span className="av">{n}</span>
                  </div>
                );
              })}
              {allPosts.length === 0 && (
                <div className="adm-stat">
                  <span className="ak" style={{ fontStyle: "italic", color: "var(--ink3)" }}>No posts yet.</span>
                </div>
              )}
            </div>
          </div>

          {/* Agents */}
          <div className="sec">
            <div className="sech"><h2>Agents</h2></div>
            <div className="card">
              {agents.length ? agents.map((ag) => (
                <div key={ag.id} className="adm-stat">
                  <div className="ak" style={{ display: "flex", alignItems: "center", gap: 8 }}>
                    <Icon name="bot" size={14} /> {ag.id ?? ag.name ?? "Agent"}
                  </div>
                  <span className={`pill ${ag.lastRun ? "t-good" : "t-neutral"}`}>
                    {ag.lastRun ?? "Never run"}
                  </span>
                </div>
              )) : (
                <div className="adm-stat">
                  <span className="ak" style={{ fontStyle: "italic", color: "var(--ink3)" }}>No agent runs recorded yet.</span>
                </div>
              )}
            </div>
          </div>

          {/* Brand rules */}
          <div className="sec">
            <div className="sech"><h2>Brand rules</h2><span className="c">{RULES.length}</span></div>
            <div className="card">
              {RULES.map((r, i) => (
                <div key={i} className="adm-rule">
                  <span className="adm-ri">{i + 1}</span>
                  {r}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
