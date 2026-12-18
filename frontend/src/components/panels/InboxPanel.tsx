"use client";
import { useStore } from "@/lib/store";
import { Icon } from "@/lib/icons";
import { TYPES } from "@/lib/vocab";
import { fmtD } from "@/lib/utils";
import type { Post, Idea, AiReel, Report } from "@/lib/types";

function typeOfPost(p: Post): string {
  const f = String(p.format ?? "").toLowerCase();
  if (f.startsWith("story")) return "story";
  if (f.includes("reel") || f.includes("video")) return "reel";
  if (f.includes("carousel")) return "carousel";
  return "meme";
}

function thumbOf(p: Post): string | null {
  const m = p.media ?? {};
  return (
    p.cover?.src ??
    m.poster ??
    (m.slides?.[0]) ??
    (m.src && (m.type === "image" || /\.(jpe?g|png|webp|gif)$/i.test(m.src)) ? m.src : null) ??
    null
  );
}

export function InboxPanel() {
  const { posts, ideas, reports, ai, approvals, aiAppr, fixAppr, isOwner, me, beat, businesses, biz } = useStore();

  const bizList = businesses.length ? businesses : [{ id: "gomax", name: "GoMax Industries" }];
  const curBiz = bizList.find((b) => b.id === biz) ?? bizList[0];

  const needsYou: { type: string; label: string; id: string; post?: Post; idea?: Idea; reel?: AiReel; report?: Report; action?: { id: string; label: string } }[] = [];

  posts.forEach((p) => {
    const eff = (() => {
      if (p.status === "changes" && p.needsInput) return "input";
      if (["posted", "archived", "paused", "changes", "making", "working"].includes(p.status ?? "")) return p.status ?? "planned";
      const a = approvals[p.id];
      if (a?.decision === "yes" && a.version === (p.version ?? 1)) return "approved";
      if (p.status === "approved") return "ready";
      return p.status ?? "planned";
    })();
    if (eff === "ready") needsYou.push({ type: "post", label: "Approve the post", id: p.id, post: p });
    if (eff === "input") needsYou.push({ type: "input", label: "Claude needs your input", id: p.id, post: p });
  });

  ideas.filter((i) => i.status === "waiting").forEach((i) => {
    needsYou.push({ type: "idea", label: "Make it, schedule it or leave it for later", id: i.id, idea: i });
  });

  const busy = beat?.working?.length;

  if (needsYou.length === 0) {
    return (
      <div>
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          {/* Beat status */}
          <div className="card" style={{ padding: "14px 16px", display: "flex", alignItems: "center", gap: 12 }}>
            <i style={{ width: 8, height: 8, borderRadius: 9, background: busy ? "var(--warn)" : beat ? "var(--good)" : "var(--ink3)", flexShrink: 0 }} />
            <span style={{ fontSize: 13.5, color: "var(--ink2)" }}>
              {beat
                ? busy
                  ? "Claude is working: " + beat.working?.join(" · ")
                  : "Claude checked " + (beat.lastCheck ?? "")
                : "Connecting…"}
            </span>
          </div>

          {/* All clear */}
          <div className="card" style={{ padding: "40px 20px", textAlign: "center" }}>
            <Icon name="check" size={32} />
            <p style={{ marginTop: 12, fontWeight: 600, fontSize: 15 }}>All clear</p>
            <p style={{ color: "var(--ink3)", fontSize: 13.5 }}>Nothing is waiting for you.</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="tiles">
        {needsYou.map((x) => {
          if ((x.type === "post" || x.type === "input") && x.post) {
            const p = x.post;
            const type = typeOfPost(p);
            const thumb = thumbOf(p);
            const [typeName, typeIcon] = TYPES[type] ?? ["Post", "image"];
            return (
              <div key={x.id + x.type} className="tile">
                <div
                  className={`pic${thumb ? "" : " ph"}`}
                  style={thumb ? { backgroundImage: `url('${thumb}')` } : {}}
                >
                  {!thumb && <Icon name={typeIcon as never} size={40} />}
                  <span className="tg" style={{ position: "absolute", top: 9, right: 9, display: "flex", alignItems: "center", gap: 5, background: "rgba(10,14,22,.66)", color: "#fff", fontSize: 11.5, fontWeight: 600, borderRadius: 7, padding: "3px 8px" }}>
                    <Icon name={typeIcon as never} size={13} />{typeName}
                  </span>
                  <span style={{ position: "absolute", bottom: 9, left: 9, right: 9, background: "rgba(255,255,255,.94)", color: "#8a3b1c", fontSize: 12, fontWeight: 700, borderRadius: 8, padding: "5px 8px", textAlign: "center" }}>
                    {x.label}
                  </span>
                </div>
                <div className="bd">
                  <div className="tt">{p.title}</div>
                  <div className="mt" style={{ fontSize: 12, color: "var(--ink3)" }}>
                    {fmtD(p.date)} · {p.time ?? "7:30 pm"}
                  </div>
                  <div className="ac">
                    {isOwner && x.type === "post" && (
                      <button className="btn pri" style={{ minHeight: 34, padding: "0 8px", fontSize: 13 }}>
                        <Icon name="check" size={15} />Approve
                      </button>
                    )}
                    <button className="btn" style={{ minHeight: 34, padding: "0 8px", fontSize: 13 }}>Open</button>
                  </div>
                </div>
              </div>
            );
          }

          if (x.type === "idea" && x.idea) {
            const i = x.idea;
            return (
              <div key={x.id} className="tile">
                <div className="pic ph" style={{ display: "grid", placeItems: "center" }}>
                  <Icon name="bulb" size={40} />
                  <span style={{ position: "absolute", top: 9, right: 9, display: "flex", alignItems: "center", gap: 5, background: "rgba(10,14,22,.66)", color: "#fff", fontSize: 11.5, fontWeight: 600, borderRadius: 7, padding: "3px 8px" }}>
                    <Icon name="bulb" size={13} />Idea
                  </span>
                  <span style={{ position: "absolute", bottom: 9, left: 9, right: 9, background: "rgba(255,255,255,.94)", color: "#8a3b1c", fontSize: 12, fontWeight: 700, borderRadius: 8, padding: "5px 8px", textAlign: "center" }}>
                    Your word
                  </span>
                </div>
                <div className="bd">
                  <div className="tt">{i.title}</div>
                  <div className="mt" style={{ fontSize: 12, color: "var(--ink3)" }}>
                    From {i.source ?? "Team"}{i.added ? " · " + i.added : ""}
                  </div>
                  <div className="ac">
                    <button className="btn pri" style={{ minHeight: 34, padding: "0 8px", fontSize: 13 }}>
                      <Icon name="zap" size={15} />Make it
                    </button>
                    <button className="btn" style={{ minHeight: 34, padding: "0 8px", fontSize: 13 }}>Schedule</button>
                  </div>
                </div>
              </div>
            );
          }

          return null;
        })}
      </div>
    </div>
  );
}
