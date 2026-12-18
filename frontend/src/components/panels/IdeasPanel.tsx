"use client";
import { useStore } from "@/lib/store";
import { Icon } from "@/lib/icons";
import { ISTAT, ITYPES } from "@/lib/vocab";
import type { Idea } from "@/lib/types";

const ITYPES_MAP: Record<string, string> = {
  funny: "Funny", knowledge: "Knowledge", real: "Real", tiku: "Tiku", human: "Human",
  game: "Game", meme: "Meme", story: "Story", ai: "AI", collab: "Collab", trend: "Trend copy",
};

export function IdeasPanel() {
  const { ideas, ifl, patch } = useStore();

  const openIdeas = ideas.filter((i) => !["dropped", "made", "future"].includes(i.status ?? ""));
  const laterIdeas = ideas.filter((i) => i.status === "future");
  const doneIdeas = ideas.filter((i) => ["made", "dropped"].includes(i.status ?? ""));

  const IdeaCard = ({ idea }: { idea: Idea }) => {
    const [statusLabel, statusCls] = ISTAT[idea.status ?? "idea"] ?? ["New", "t-neutral"];
    return (
      <div className="card icard">
        <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "space-between", gap: 8 }}>
          <h3 style={{ flex: 1 }}>{idea.title}</h3>
          <span className={`pill ${statusCls}`} style={{ fontSize: 11, flexShrink: 0 }}>{statusLabel}</span>
        </div>
        {idea.line && <p>{idea.line}</p>}
        <div className="meta" style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap", fontSize: 12, color: "var(--ink3)" }}>
          {idea.type && <span>{ITYPES_MAP[idea.type] ?? idea.type}</span>}
          {idea.source && <span>· From {idea.source}</span>}
          {idea.added && <span>· {idea.added}</span>}
        </div>
        <div className="acts" style={{ display: "flex", gap: 6, marginTop: "auto", paddingTop: 4 }}>
          {idea.status === "waiting" && (
            <>
              <button className="btn pri sm" style={{ flex: 1 }}><Icon name="zap" size={14} />Make it</button>
              <button className="btn sm" style={{ flex: 1 }}>Schedule</button>
            </>
          )}
          {idea.status === "idea" && (
            <>
              <button className="btn pri sm" style={{ flex: 1 }}><Icon name="zap" size={14} />Make it</button>
              <button className="btn sm icon"><Icon name="more" size={16} /></button>
            </>
          )}
          {!["waiting", "idea"].includes(idea.status ?? "") && (
            <button className="btn sm icon"><Icon name="more" size={16} /></button>
          )}
        </div>
      </div>
    );
  };

  return (
    <div>
      {/* Filter tabs */}
      <div style={{ display: "flex", gap: 6, marginBottom: 20 }}>
        {(["open", "later", "done"] as const).map((v) => (
          <button
            key={v}
            className="chip"
            aria-pressed={ifl === v}
            onClick={() => patch({ ifl: v })}
          >
            {v === "open" ? "Open" : v === "later" ? "For later" : "Done"}
            <small style={{ color: "var(--ink3)", fontWeight: 500 }}>
              {v === "open" ? openIdeas.length : v === "later" ? laterIdeas.length : doneIdeas.length}
            </small>
          </button>
        ))}
      </div>

      {/* Ideas grid */}
      {(() => {
        const list = ifl === "open" ? openIdeas : ifl === "later" ? laterIdeas : doneIdeas;
        if (!list.length) {
          return (
            <div className="empty">
              {ifl === "open" ? "No open ideas." : ifl === "later" ? "Nothing parked for later." : "No completed ideas yet."}
            </div>
          );
        }
        return (
          <div className="igrid">
            {list.map((idea) => <IdeaCard key={idea.id} idea={idea} />)}
          </div>
        );
      })()}
    </div>
  );
}
