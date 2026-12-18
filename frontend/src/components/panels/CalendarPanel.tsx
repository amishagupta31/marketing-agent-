"use client";
import { useStore } from "@/lib/store";
import { Icon } from "@/lib/icons";
import { TODAY, addDays, fmtD } from "@/lib/utils";
import { ST } from "@/lib/vocab";
import type { Post } from "@/lib/types";

const DAYS_OF_WEEK = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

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
  const raw = p.cover?.src ?? m.poster ?? m.slides?.[0] ?? (m.type === "image" ? m.src : null) ?? null;
  return resolveMedia(raw);
}

export function CalendarPanel() {
  const { posts, calOff, patch } = useStore();

  const activePosts = posts.filter((p) => !["archived", "paused"].includes(p.status ?? ""));

  const weekStart = (() => {
    const d = new Date(TODAY + "T00:00:00");
    const diff = d.getDay();
    d.setDate(d.getDate() - diff + calOff * 7);
    return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  })();

  const days = Array.from({ length: 7 }, (_, i) => addDays(weekStart, i));

  const postsOnDay = (date: string) =>
    activePosts.filter((p) => p.date === date).sort((a, b) =>
      (a.time ?? "07:30").localeCompare(b.time ?? "07:30")
    );

  const weekLabel = (() => {
    const s = new Date(weekStart + "T00:00:00");
    const e = new Date(addDays(weekStart, 6) + "T00:00:00");
    return `${s.toLocaleDateString("en-IN", { day: "numeric", month: "short" })} – ${e.toLocaleDateString("en-IN", { day: "numeric", month: "short" })}`;
  })();

  return (
    <div>
      {/* Week nav */}
      <div className="calbar" style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap", marginBottom: 14 }}>
        <button className="btn sm icon" onClick={() => patch({ calOff: calOff - 1 })} aria-label="Previous week">
          <Icon name="left" size={16} />
        </button>
        <span style={{ font: "400 22px var(--display)", margin: "0 6px" }}>{weekLabel}</span>
        <button className="btn sm icon" onClick={() => patch({ calOff: calOff + 1 })} aria-label="Next week">
          <Icon name="right" size={16} />
        </button>
        {calOff !== 0 && (
          <button className="btn sm quiet" onClick={() => patch({ calOff: 0 })}>Today</button>
        )}
      </div>

      {/* Days grid */}
      <div className="days">
        {days.map((date) => {
          const dayPosts = postsOnDay(date);
          const d = new Date(date + "T00:00:00");
          const isToday = date === TODAY;
          const isPast = date < TODAY;
          return (
            <div key={date} className={`day${isToday ? " today" : ""}${isPast && !dayPosts.length ? " past" : ""}`}>
              <div className="dn" style={{ display: "flex", justifyContent: "space-between", fontSize: 12, fontWeight: 600, color: "var(--ink2)" }}>
                <span>{DAYS_OF_WEEK[d.getDay()]}</span>
                <span>{d.getDate()}</span>
              </div>
              {dayPosts.map((p) => {
                const [statusLabel, statusCls] = ST[p.status ?? "planned"] ?? ["Planned", "t-neutral"];
                const thumb = thumbOf(p);
                return (
                  <div key={p.id} className="ci" style={{ display: "flex", flexDirection: "column", gap: 5, borderRadius: 9, padding: 6, background: "var(--sunk)", cursor: "pointer" }}>
                    <div className="im" style={{ aspectRatio: "4/5", borderRadius: 6, background: `var(--line2) ${thumb ? `url('${thumb}') center/cover no-repeat` : ""}`, display: "grid", placeItems: "center", color: "var(--ink3)" }}>
                      {!thumb && <Icon name="film" size={16} />}
                    </div>
                    <b style={{ fontSize: 12, fontWeight: 600, lineHeight: 1.3, display: "-webkit-box", WebkitLineClamp: 2, WebkitBoxOrient: "vertical", overflow: "hidden" }}>{p.title}</b>
                    <div style={{ display: "flex", gap: 5, alignItems: "center", fontSize: 11, color: "var(--ink2)" }}>
                      <i className={`dot ${statusCls}`} />
                      <span>{p.time ?? "7:30 pm"}</span>
                    </div>
                  </div>
                );
              })}
            </div>
          );
        })}
      </div>
    </div>
  );
}
