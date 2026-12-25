"use client";
import { useStore } from "@/lib/store";
import { useAuth } from "@/lib/auth";
import { Icon } from "@/lib/icons";
import { RULES } from "@/lib/vocab";

export function SettingsPanel() {
  const { agents, businesses, biz } = useStore();
  const { email, isOwner, role } = useAuth();

  const bizList = businesses.length ? businesses : [{ id: "gomax", name: "GoMax Industries" }];
  const curBiz = bizList.find((b) => b.id === biz) ?? bizList[0];

  return (
    <div>
      {/* Account */}
      <div className="sec">
        <div className="sech"><h2>Account</h2></div>
        <div className="card" style={{ padding: "14px 16px" }}>
          <div className="kv">
            <span className="lbl">Signed in as</span>
            <p>{email}</p>
          </div>
          <div className="kv" style={{ marginTop: 10 }}>
            <span className="lbl">Role</span>
            <p>{isOwner ? "Owner · can approve" : role === "team" ? "Team member" : "No role"}</p>
          </div>
          <div className="kv" style={{ marginTop: 10 }}>
            <span className="lbl">Current workspace</span>
            <p>{curBiz.name} ({biz})</p>
          </div>
        </div>
      </div>

      {/* Agents */}
      <div className="sec">
        <div className="sech"><h2>Agents</h2><span className="c">{agents.length} configured</span></div>
        {agents.length ? (
          <div className="sgrid">
            {agents.map((ag) => (
              <div key={ag.id} className="card agent">
                <h3>
                  <span style={{ display: "flex", alignItems: "center", gap: 7 }}>
                    <Icon name="bot" size={16} />{ag.id ?? ag.name ?? "Agent"}
                  </span>
                  <span className={`pill ${ag.enabled !== false ? "t-good" : "t-neutral"}`} style={{ fontSize: 11 }}>
                    {ag.enabled !== false ? "Active" : "Paused"}
                  </span>
                </h3>
                {ag.schedule && <div className="sch">{ag.schedule}</div>}
                {ag.lastRun && <div className="last">Last run: {ag.lastRun}</div>}
                {ag.lastNote && <p>{ag.lastNote}</p>}
              </div>
            ))}
          </div>
        ) : (
          <div className="empty">Agent schedules appear here after the first run.</div>
        )}
      </div>

      {/* Rules */}
      <div className="sec">
        <div className="sech"><h2>Brand rules</h2><span className="c">{RULES.length} rules</span></div>
        <div className="card">
          <ul className="rules" style={{ margin: 0, paddingLeft: 34, paddingTop: 14, paddingBottom: 14, color: "var(--ink2)" }}>
            {RULES.map((r, i) => <li key={i} style={{ margin: "4px 0" }}>{r}</li>)}
          </ul>
        </div>
      </div>
    </div>
  );
}
