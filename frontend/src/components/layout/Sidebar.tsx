"use client";
import { useStore } from "@/lib/store";
import { Icon } from "@/lib/icons";
import { TABS } from "@/lib/vocab";
import { api, clearToken } from "@/lib/api";
import type { TabId } from "@/lib/store";

export function Sidebar() {
  const { tab, setTab, isOwner, email, businesses, biz, setBiz, beat, goal, platform, setPlatform } = useStore();

  const bizList = businesses.length ? businesses : [
    { id: "gomax", name: "GoMax Industries", logo: "/media/logo.png" },
    { id: "mehshafa", name: "Mehshafa" },
  ];

  const activeTabs: [string, string, string][] = [
    ...TABS,
    ...(isOwner ? [["admin", "Admin", "settings"] as [string, string, string]] : []),
  ];

  const busy = beat?.working?.length;
  const latestFollowers = goal?.followers ?? 0;
  const target = goal?.target ?? 20000;
  const pct = latestFollowers ? Math.min(100, (100 * latestFollowers) / target) : 0;

  const handleSignOut = async () => {
    await api.logout().catch(() => {});
    clearToken();
    location.reload();
  };

  return (
    <aside className="side" aria-label="Main">
      <div className="logo" id="logoBox">
        <div className="agency">
          <small>Control Room</small>
          <b>Sanidhi Garg</b>
        </div>
      </div>

      {/* Workspace selector */}
      <div className="clientpill">
        <select
          aria-label="Client"
          value={biz}
          onChange={(e) => setBiz(e.target.value)}
        >
          {bizList.map((b) => (
            <option key={b.id} value={b.id}>{b.name}</option>
          ))}
        </select>
      </div>

      {/* Platform switch */}
      <div className="platsw" role="group" aria-label="Platform" style={{ margin: "0 0 12px" }}>
        {(["ig", "yt", "wa"] as const).map((v) => (
          <button
            key={v}
            data-v={v}
            aria-pressed={platform === v}
            title={v === "ig" ? "Instagram" : v === "yt" ? "YouTube" : "WhatsApp"}
            onClick={() => setPlatform(v)}
          >
            {v === "ig" && (
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <rect x="3" y="3" width="18" height="18" rx="5"/>
                <circle cx="12" cy="12" r="4"/>
                <circle cx="17.5" cy="6.5" r="1.2" fill="currentColor" stroke="none"/>
              </svg>
            )}
            {v === "yt" && (
              <svg width="22" height="20" viewBox="0 0 24 24">
                <path fill="currentColor" d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 31 31 0 0 0 .5 12 31 31 0 0 0 1 16.8a3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8ZM9.7 15.1V8.9l5.8 3.1-5.8 3.1Z"/>
              </svg>
            )}
            {v === "wa" && (
              <svg width="20" height="20" viewBox="0 0 24 24">
                <path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4c1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.8-1.2.2-.6.2-1.1.1-1.2l-.4-.2Z"/>
              </svg>
            )}
          </button>
        ))}
      </div>

      {/* Nav items */}
      <div id="sideNav">
        {activeTabs.map(([k, label, icon]) => (
          <button
            key={k}
            className="nv"
            aria-current={tab === k ? "page" : undefined}
            onClick={() => setTab(k as TabId)}
          >
            <Icon name={icon as never} size={18} />
            {label}
          </button>
        ))}
      </div>

      <div className="sp" />

      {/* Settings */}
      <button
        className="nv"
        aria-current={tab === "settings" ? "page" : undefined}
        onClick={() => setTab("settings")}
      >
        <Icon name="settings" size={18} />
        Settings
      </button>

      {/* Sign out */}
      <button className="nv" onClick={handleSignOut}>
        <Icon name="logout" size={18} />
        Sign out
      </button>

      <div className="who">
        {email}{isOwner ? " · can approve" : ""}
      </div>
    </aside>
  );
}
