"use client";
import { useStore } from "@/lib/store";
import { Icon } from "@/lib/icons";
import { ST, TYPES } from "@/lib/vocab";
import { fmtD } from "@/lib/utils";
import type { Post } from "@/lib/types";

function typeOfPost(p: Post): string {
  const f = String(p.format ?? "").toLowerCase();
  if (f.startsWith("story")) return "story";
  if (f.includes("reel") || f.includes("video")) return "reel";
  if (f.includes("carousel")) return "carousel";
  return "meme";
}

const CR_BASE = "https://gomax-control-room.vercel.app";
function resolveMedia(src: string | null | undefined): string | null {
  if (!src) return null;
  return src.startsWith("http") ? src : CR_BASE + "/" + src.replace(/^\//, "");
}
function thumbOf(p: Post): string | null {
  const m = p.media ?? {};
  const raw =
    p.cover?.src ??
    m.poster ??
    m.slides?.[0] ??
    (m.src && (m.type === "image" || /\.(jpe?g|png|webp|gif)$/i.test(m.src)) ? m.src : null) ??
    null;
  return resolveMedia(raw);
}

export function ContentPanel() {
  const { posts, cf, patch, approvals } = useStore();

  const viewFiltered = (() => {
    let list = posts.filter((p) => !p.adsOnly);
    if (cf.view === "active") list = list.filter((p) => !["archived", "paused"].includes(p.status ?? ""));
    if (cf.view === "archived") list = list.filter((p) => ["archived", "paused"].includes(p.status ?? ""));
    if (cf.type !== "all") list = list.filter((p) => typeOfPost(p) === cf.type);
    if (cf.q) {
      const q = cf.q.toLowerCase();
      list = list.filter((p) => p.title?.toLowerCase().includes(q) || p.caption?.toLowerCase().includes(q));
    }
    return list.sort((a, b) => (a.date ?? "").localeCompare(b.date ?? ""));
  })();

  const effStatus = (p: Post): string => {
    if (p.status === "changes" && p.needsInput) return "input";
    if (["posted", "archived", "paused", "changes", "making", "working"].includes(p.status ?? "")) return p.status ?? "planned";
    const a = approvals[p.id];
    if (a?.decision === "yes" && a.version === (p.version ?? 1)) return "approved";
    if (p.status === "approved") return "ready";
    return p.status ?? "planned";
  };

  return (
    <div>
      {/* Filters */}
      <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 16, alignItems: "center" }}>
        <div className="chips">
          {(["all", "reel", "ai", "carousel", "story", "meme"] as const).map((v) => (
            <button key={v} className="chip" aria-pressed={cf.type === v} onClick={() => patch({ cf: { ...cf, type: v } })}>
              {v === "all" ? "All" : TYPES[v]?.[0] ?? v}
            </button>
          ))}
        </div>
        <div className="chips" style={{ marginLeft: "auto" }}>
          {(["active", "archived"] as const).map((v) => (
            <button key={v} className="chip" aria-pressed={cf.view === v} onClick={() => patch({ cf: { ...cf, view: v } })}>
              {v === "active" ? "Active" : "Archived"}
            </button>
          ))}
        </div>
      </div>

      {/* Search */}
      <div style={{ marginBottom: 16 }}>
        <input
          type="search"
          placeholder="Search content…"
          value={cf.q}
          onChange={(e) => patch({ cf: { ...cf, q: e.target.value } })}
          style={{ maxWidth: 320 }}
        />
      </div>

      {/* Grid */}
      {!viewFiltered.length ? (
        <div className="empty">Nothing here.</div>
      ) : (
        <div className="tiles">
          {viewFiltered.map((p) => {
            const type = typeOfPost(p);
            const thumb = thumbOf(p);
            const [typeName, typeIcon] = TYPES[type] ?? ["Post", "image"];
            const eff = effStatus(p);
            const [statusLabel, statusCls] = ST[eff] ?? ["Planned", "t-neutral"];

            return (
              <div key={p.id} className="tile">
                <div
                  className={`pic${thumb ? "" : " ph"}`}
                  style={thumb ? { backgroundImage: `url('${thumb}')` } : {}}
                >
                  {!thumb && <Icon name={typeIcon as never} size={32} />}
                  <span className="tg" style={{ position: "absolute", top: 9, right: 9, display: "flex", alignItems: "center", gap: 5, background: "rgba(10,14,22,.66)", color: "#fff", fontSize: 11.5, fontWeight: 600, borderRadius: 7, padding: "3px 8px" }}>
                    <Icon name={typeIcon as never} size={13} />{typeName}
                  </span>
                </div>
                <div className="bd">
                  <div className="tt">{p.title}</div>
                  <div className="mt" style={{ fontSize: 12, color: "var(--ink3)", display: "flex", gap: 6, alignItems: "center" }}>
                    <span className={`pill ${statusCls}`} style={{ fontSize: 11 }}>{statusLabel}</span>
                    <span>{fmtD(p.date)}</span>
                  </div>
                  <div className="ac">
                    <button className="btn" style={{ minHeight: 34, padding: "0 8px", fontSize: 13, gridColumn: "1/-1" }} onClick={() => window.open(`${CR_BASE}/#${p.id}`, "_blank")}>
                      Open
                    </button>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
