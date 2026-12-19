"use client";
import { useStore } from "@/lib/store";
import { Icon } from "@/lib/icons";

export function InsightsPanel() {
  const { stats, goal, reports } = useStore();

  const followers = stats?.followers ?? [];
  const latestF = followers.length ? followers[followers.length - 1]?.n : null;
  const prevF = followers.length > 1 ? followers[followers.length - 2]?.n : null;
  const diff = latestF && prevF ? latestF - prevF : null;
  const target = goal?.target ?? 20000;
  const pct = latestF ? Math.min(100, (100 * latestF) / target) : 0;

  return (
    <div>
      {/* KPIs */}
      <div className="kpis" style={{ gridTemplateColumns: "repeat(3, minmax(0,1fr))" }}>
        <div className="kpi hot">
          <div className="k"><Icon name="user" size={13} /> Followers</div>
          <div className="v">{latestF?.toLocaleString("en-IN") ?? "–"}</div>
          <div className="s">{diff != null ? (diff >= 0 ? "+" : "") + diff.toLocaleString("en-IN") + " vs last week" : "Goal: " + target.toLocaleString("en-IN")}</div>
        </div>
        <div className="kpi">
          <div className="k"><Icon name="chart" size={13} /> Goal progress</div>
          <div className="v">{pct.toFixed(0)}<small>%</small></div>
          <div className="s">of {target.toLocaleString("en-IN")} followers</div>
        </div>
        <div className="kpi">
          <div className="k"><Icon name="zap" size={13} /> Agent reports</div>
          <div className="v">{reports.length}</div>
          <div className="s">total runs</div>
        </div>
      </div>

      {/* Progress bar */}
      {latestF != null && (
        <div className="card" style={{ padding: "16px 18px", marginBottom: 24 }}>
          <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13, color: "var(--ink2)", marginBottom: 8 }}>
            <span>Follower goal</span>
            <span style={{ fontWeight: 600 }}>{latestF.toLocaleString("en-IN")} / {target.toLocaleString("en-IN")}</span>
          </div>
          <div className="prog">
            <i style={{ width: pct + "%" }} />
          </div>
          {goal?.deadlineLabel && (
            <div style={{ fontSize: 12, color: "var(--ink3)", marginTop: 6 }}>Deadline: {goal.deadlineLabel}</div>
          )}
        </div>
      )}

      {/* Follower history */}
      {followers.length > 1 && (
        <div className="sec">
          <div className="sech"><h2>Follower history</h2></div>
          <div className="card" style={{ padding: "14px 16px" }}>
            <div className="bars" style={{ display: "flex", flexDirection: "column", gap: 9 }}>
              {(() => {
                const maxN = Math.max(...followers.map(f => f.n), 1);
                return [...followers].reverse().slice(0, 8).map((f, i) => {
                const barPct = Math.min(100, (100 * f.n) / maxN);
                return (
                  <div key={i} className="bar">
                    <div className="nm" style={{ gridColumn: "1/-1", display: "flex", justifyContent: "space-between", gap: 8, color: "var(--ink2)" }}>
                      <span>{f.date}</span>
                      <span style={{ fontVariantNumeric: "tabular-nums", fontWeight: 600 }}>{f.n.toLocaleString("en-IN")}</span>
                    </div>
                    <div className="tr" style={{ height: 10, borderRadius: 5, background: "var(--sunk)", position: "relative", overflow: "hidden" }}>
                      <i style={{ position: "absolute", inset: "0 auto 0 0", width: barPct + "%", background: "var(--navy)", borderRadius: 5 }} />
                    </div>
                  </div>
                );
              });
              })()}
            </div>
          </div>
        </div>
      )}

      {/* Reports */}
      {reports.length > 0 && (
        <div className="sec">
          <div className="sech"><h2>Agent reports</h2><span className="c">{reports.length}</span></div>
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            {reports.slice(0, 5).map((r) => (
              <div key={r.id} className="card" style={{ padding: "14px 16px" }}>
                <div style={{ fontWeight: 600, fontSize: 14 }}>{r.title ?? r.id}</div>
                {r.date && <div style={{ fontSize: 12.5, color: "var(--ink3)", marginTop: 4 }}>{r.date}</div>}
                {(r.actions ?? []).length > 0 && (
                  <div style={{ marginTop: 10, display: "flex", gap: 6, flexWrap: "wrap" }}>
                    {r.actions!.map((a) => (
                      <span key={a.id} style={{ fontSize: 12.5, background: "var(--sunk)", borderRadius: 7, padding: "3px 9px" }}>{a.label}</span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {reports.length === 0 && followers.length === 0 && (
        <div className="empty">Reports and stats appear here after each agent run.</div>
      )}
    </div>
  );
}
