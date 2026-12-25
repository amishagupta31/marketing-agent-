"use client";
import { useState } from "react";
import { useStore } from "@/lib/store";
import { useAuth } from "@/lib/auth";
import { Icon } from "@/lib/icons";
import { TYPES } from "@/lib/vocab";
import { fmtD } from "@/lib/utils";
import type { Post, Idea, AiReel, Report } from "@/lib/types";

const PAGE_SIZE = 8;
const CR_BASE = "https://gomax-control-room.vercel.app";

function typeOfPost(p: Post): string {
  const f = String(p.format ?? "").toLowerCase();
  if (f.startsWith("story")) return "story";
  if (f.includes("reel") || f.includes("video")) return "reel";
  if (f.includes("carousel")) return "carousel";
  return "meme";
}

function resolveMedia(src: string | null | undefined): string | null {
  if (!src) return null;
  return src.startsWith("http") ? src : CR_BASE + "/" + src.replace(/^\//, "");
}

function thumbOf(p: Post): string | null {
  const m = p.media ?? {};
  const raw =
    p.cover?.src ??
    m.poster ??
    (m.slides?.[0]) ??
    (m.src && (m.type === "image" || /\.(jpe?g|png|webp|gif)$/i.test(m.src)) ? m.src : null) ??
    null;
  return resolveMedia(raw);
}

export function InboxPanel() {
  const { posts, ideas, approvals, beat, setApprovals } = useStore();
  const { isOwner } = useAuth();
  const [page, setPage] = useState(0);

  async function handleApprove(postId: string, version: number) {
    const updated = { ...approvals, [postId]: { decision: "yes" as const, version } };
    setApprovals("approvals", updated);
    try {
      const { api } = await import("@/lib/api");
      await api.mergeDoc("approvals", postId, { decision: "yes", version });
    } catch {
      // revert on failure
      setApprovals("approvals", approvals);
    }
  }

  const needsYou: { type: string; label: string; id: string; post?: Post; idea?: Idea; reel?: AiReel; report?: Report }[] = [];

  posts.forEach((p) => {
    const eff = (() => {
      if (p.status === "changes" && p.needsInput) return "input";
      if (["posted", "archived", "paused", "changes", "making", "working"].includes(p.status ?? "")) return p.status ?? "planned";
      const a = approvals[p.id];
      if (a?.decision === "yes" && a.version === (p.version ?? 1)) return "approved";
      if (p.status === "approved") return "ready";
      return p.status ?? "planned";
    })();
    if (eff === "ready") needsYou.push({ type: "post", label: "Approve", id: p.id, post: p });
    if (eff === "input") needsYou.push({ type: "input", label: "Needs input", id: p.id, post: p });
  });

  ideas.filter((i) => i.status === "waiting").forEach((i) => {
    needsYou.push({ type: "idea", label: "Make it", id: i.id, idea: i });
  });

  const busy = beat?.working?.length;
  const totalPages = Math.ceil(needsYou.length / PAGE_SIZE);
  const slice = needsYou.slice(page * PAGE_SIZE, page * PAGE_SIZE + PAGE_SIZE);

  if (needsYou.length === 0) {
    return (
      <div style={{ display: "flex", flexDirection: "column", gap: 10, paddingTop: 4 }}>
        <div className="card" style={{ padding: "11px 14px", display: "flex", alignItems: "center", gap: 10 }}>
          <i style={{ width: 7, height: 7, borderRadius: 9, background: busy ? "var(--warn)" : beat ? "var(--good)" : "var(--ink3)", flexShrink: 0 }} />
          <span style={{ fontSize: 13, color: "var(--ink2)" }}>
            {beat ? (busy ? "Claude is working: " + beat.working?.join(" · ") : "Claude checked " + (beat.lastCheck ?? "")) : "Connecting…"}
          </span>
        </div>
        <div className="card" style={{ padding: "36px 20px", textAlign: "center" }}>
          <Icon name="check" size={28} />
          <p style={{ marginTop: 10, fontWeight: 600, fontSize: 14 }}>All clear</p>
          <p style={{ color: "var(--ink3)", fontSize: 13 }}>Nothing waiting.</p>
        </div>
      </div>
    );
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 10, paddingTop: 2 }}>

      {/* Header */}
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", minHeight: 28 }}>
        <span style={{ fontSize: 12.5, color: "var(--ink3)", fontWeight: 500 }}>
          {needsYou.length} waiting
        </span>
        {totalPages > 1 && (
          <div style={{ display: "flex", gap: 4, alignItems: "center" }}>
            <button className="btn quiet" style={{ minHeight: 26, padding: "0 9px", fontSize: 11.5 }} disabled={page === 0} onClick={() => setPage(p => p - 1)}>← Prev</button>
            <span style={{ fontSize: 11.5, color: "var(--ink3)", minWidth: 36, textAlign: "center" }}>{page + 1} / {totalPages}</span>
            <button className="btn quiet" style={{ minHeight: 26, padding: "0 9px", fontSize: 11.5 }} disabled={page >= totalPages - 1} onClick={() => setPage(p => p + 1)}>Next →</button>
          </div>
        )}
      </div>

      {/* Grid */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 10 }}>
        {slice.map((x, i) => {
          const globalIdx = page * PAGE_SIZE + i + 1;

          if ((x.type === "post" || x.type === "input") && x.post) {
            const p = x.post;
            const type = typeOfPost(p);
            const thumb = thumbOf(p);
            const [typeName, typeIcon] = TYPES[type] ?? ["Post", "image"];

            return (
              <div key={x.id + x.type} style={{ background: "var(--surface)", borderRadius: 10, overflow: "hidden", border: "1px solid var(--border)", display: "flex", flexDirection: "column" }}>
                {/* Image */}
                <div style={{
                  position: "relative",
                  paddingBottom: "62%",
                  background: thumb ? `url('${thumb}') top center/cover no-repeat` : "var(--surface2)",
                  flexShrink: 0,
                }}>
                  {!thumb && (
                    <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center" }}>
                      <Icon name={typeIcon as never} size={28} />
                    </div>
                  )}
                  <span style={{ position: "absolute", top: 6, left: 6, background: "rgba(0,0,0,.6)", color: "#fff", fontSize: 10.5, fontWeight: 700, borderRadius: 5, padding: "1px 6px", lineHeight: 1.7 }}>{globalIdx}</span>
                  <span style={{ position: "absolute", top: 6, right: 6, display: "flex", alignItems: "center", gap: 3, background: "rgba(0,0,0,.6)", color: "#fff", fontSize: 10.5, fontWeight: 600, borderRadius: 5, padding: "1px 6px", lineHeight: 1.7 }}>
                    <Icon name={typeIcon as never} size={10} />{typeName}
                  </span>
                  <span style={{ position: "absolute", bottom: 0, left: 0, right: 0, background: "rgba(255,255,255,.92)", color: "#b84a1e", fontSize: 10.5, fontWeight: 700, padding: "4px 8px", textAlign: "center" }}>
                    {x.label} the post
                  </span>
                </div>

                {/* Body */}
                <div style={{ padding: "8px 9px 9px", display: "flex", flexDirection: "column", gap: 4, flex: 1 }}>
                  <div style={{ fontSize: 12, fontWeight: 600, lineHeight: 1.3, color: "var(--ink1)", overflow: "hidden", display: "-webkit-box", WebkitLineClamp: 2, WebkitBoxOrient: "vertical" }} title={p.title}>{p.title}</div>
                  <div style={{ fontSize: 10.5, color: "var(--ink3)" }}>{fmtD(p.date)} · {p.time ?? "7:30 pm"}</div>
                  <div style={{ display: "flex", gap: 5, marginTop: 4 }}>
                    {isOwner && x.type === "post" && (
                      <button className="btn pri" style={{ flex: 1, minHeight: 28, padding: "0 6px", fontSize: 11 }} onClick={() => handleApprove(p.id, p.version ?? 1)}>
                        <Icon name="check" size={12} />Approve
                      </button>
                    )}
                    <button className="btn" style={{ flex: isOwner ? 0 : 1, minHeight: 28, padding: "0 10px", fontSize: 11 }} onClick={() => window.open(`${CR_BASE}/#${p.id}`, "_blank")}>Open</button>
                  </div>
                </div>
              </div>
            );
          }

          if (x.type === "idea" && x.idea) {
            const idea = x.idea;
            return (
              <div key={x.id} style={{ background: "var(--surface)", borderRadius: 10, overflow: "hidden", border: "1px solid var(--border)", display: "flex", flexDirection: "column" }}>
                <div style={{ position: "relative", paddingBottom: "62%", background: "var(--surface2)", flexShrink: 0 }}>
                  <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center" }}>
                    <Icon name="bulb" size={28} />
                  </div>
                  <span style={{ position: "absolute", top: 6, left: 6, background: "rgba(0,0,0,.6)", color: "#fff", fontSize: 10.5, fontWeight: 700, borderRadius: 5, padding: "1px 6px", lineHeight: 1.7 }}>{globalIdx}</span>
                  <span style={{ position: "absolute", top: 6, right: 6, display: "flex", alignItems: "center", gap: 3, background: "rgba(0,0,0,.6)", color: "#fff", fontSize: 10.5, fontWeight: 600, borderRadius: 5, padding: "1px 6px", lineHeight: 1.7 }}>
                    <Icon name="bulb" size={10} />Idea
                  </span>
                  <span style={{ position: "absolute", bottom: 0, left: 0, right: 0, background: "rgba(255,255,255,.92)", color: "#b84a1e", fontSize: 10.5, fontWeight: 700, padding: "4px 8px", textAlign: "center" }}>Your word</span>
                </div>
                <div style={{ padding: "8px 9px 9px", display: "flex", flexDirection: "column", gap: 4, flex: 1 }}>
                  <div style={{ fontSize: 12, fontWeight: 600, lineHeight: 1.3, overflow: "hidden", display: "-webkit-box", WebkitLineClamp: 2, WebkitBoxOrient: "vertical" }}>{idea.title}</div>
                  <div style={{ fontSize: 10.5, color: "var(--ink3)" }}>From {idea.source ?? "Team"}</div>
                  <div style={{ display: "flex", gap: 5, marginTop: 4 }}>
                    <button className="btn pri" style={{ flex: 1, minHeight: 28, padding: "0 6px", fontSize: 11 }}><Icon name="zap" size={12} />Make it</button>
                    <button className="btn" style={{ minHeight: 28, padding: "0 10px", fontSize: 11 }}>Schedule</button>
                  </div>
                </div>
              </div>
            );
          }
          return null;
        })}
      </div>

      {/* Page dots */}
      {totalPages > 1 && (
        <div style={{ display: "flex", justifyContent: "center", gap: 5, paddingTop: 2 }}>
          {Array.from({ length: totalPages }, (_, i) => (
            <button key={i} onClick={() => setPage(i)} style={{ width: 26, height: 26, borderRadius: 6, border: "1px solid var(--border)", background: i === page ? "var(--accent)" : "var(--surface)", color: i === page ? "#fff" : "var(--ink2)", fontSize: 11.5, fontWeight: 600, cursor: "pointer" }}>{i + 1}</button>
          ))}
        </div>
      )}
    </div>
  );
}
