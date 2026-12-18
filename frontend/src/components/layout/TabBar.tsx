"use client";
import { useStore } from "@/lib/store";
import { Icon } from "@/lib/icons";
import { TABS } from "@/lib/vocab";
import type { TabId } from "@/lib/store";

export function TabBar() {
  const { tab, setTab, isOwner, ideas, posts, approvals } = useStore();

  const needsYouCount = posts.filter(
    (p) => p.status === "ready" && !(approvals[p.id]?.decision === "yes")
  ).length;
  const ideasCount = ideas.filter((i) => i.status === "waiting").length;

  const activeTabs: [string, string, string][] = [
    ...TABS,
    ...(isOwner ? [["admin", "Admin", "settings"] as [string, string, string]] : []),
  ];

  const badges: Record<string, number> = { inbox: needsYouCount, ideas: ideasCount };

  return (
    <nav className="tabbar" id="tabbar" aria-label="Main">
      {activeTabs.map(([k, label, icon]) => (
        <button
          key={k}
          aria-current={tab === k ? "page" : undefined}
          onClick={() => setTab(k as TabId)}
        >
          <Icon name={icon as never} size={22} />
          {label}
          {badges[k] ? <span className="n">{badges[k]}</span> : null}
        </button>
      ))}
    </nav>
  );
}
