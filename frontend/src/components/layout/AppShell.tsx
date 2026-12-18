"use client";
import { useEffect, useState } from "react";
import { api, clearToken, saveToken } from "@/lib/api";
import { useStore } from "@/lib/store";
import { dbGet } from "@/lib/store";
import { AuthGate } from "./AuthGate";
import { Sidebar } from "./Sidebar";
import { TabBar } from "./TabBar";
import { Toast } from "@/components/ui/Toast";
import { InboxPanel } from "@/components/panels/InboxPanel";
import { CalendarPanel } from "@/components/panels/CalendarPanel";
import { ContentPanel } from "@/components/panels/ContentPanel";
import { IdeasPanel } from "@/components/panels/IdeasPanel";
import { InsightsPanel } from "@/components/panels/InsightsPanel";
import { SettingsPanel } from "@/components/panels/SettingsPanel";
import { AdminPanel } from "@/components/panels/AdminPanel";
import { TAB_TITLES, TAB_SUBS } from "@/lib/vocab";
import type { TabId } from "@/lib/store";
import type { Post, Task, Idea, Report, AiReel, Agent, Business } from "@/lib/types";

export function AppShell() {
  const { tab, setTab, setAuth, setRaw, setApprovals, setMeta, patch, loaded, biz, applyBiz, businesses, beat } = useStore();
  const [authed, setAuthed] = useState(false);
  const [banner, setBanner] = useState("");

  /* ---- Boot: check existing token ---- */
  useEffect(() => {
    const token = typeof window !== "undefined" ? localStorage.getItem("cr_token") : null;
    if (token) {
      api.me().then((res) => {
        if (res?.email) {
          setAuth(res.email, res.member?.name ?? res.email, res.member?.role === "owner");
          setAuthed(true);
          bootData();
        }
      }).catch(() => {
        clearToken();
      });
    }

    const hash = location.hash.slice(1) as TabId;
    if (["inbox","calendar","content","ideas","insights","settings","admin"].includes(hash)) {
      setTab(hash);
    }
    window.addEventListener("hashchange", () => {
      const h = location.hash.slice(1) as TabId;
      if (["inbox","calendar","content","ideas","insights","settings","admin"].includes(h)) setTab(h);
    });
  }, []);

  function handleAuth(_token: string, email: string, member: { role: string; name: string }) {
    setAuth(email, member.name ?? email, member.role === "owner");
    setAuthed(true);
    bootData();
  }

  async function bootData() {
    const timer = setTimeout(() => setBanner("Still connecting… data can't be reached yet."), 10000);
    await refreshCollections();
    clearTimeout(timer);
    setBanner("");
  }

  async function refreshCollections() {
    try {
      const [posts, tasks, ideas, reports, ai, agents] = await Promise.all([
        dbGet<Post>("posts"),
        dbGet<Task>("tasks"),
        dbGet<Idea>("ideas"),
        dbGet<Report>("reports"),
        dbGet<AiReel>("aiReels"),
        dbGet<Agent>("agents"),
      ]);
      setRaw("posts", posts as never);
      setRaw("tasks", tasks as never);
      setRaw("ideas", ideas as never);
      setRaw("reports", reports as never);
      setRaw("ai", ai as never);
      setRaw("agents", agents as never);
      patch({ loaded: true, agents });

      const [approvals, aiAppr, fixAppr] = await Promise.all([
        dbGet("approvals"),
        dbGet("aiApprovals"),
        dbGet("fixApprovals"),
      ]);
      const toMap = (arr: { id: string; [k: string]: unknown }[]) =>
        Object.fromEntries(arr.map((d) => [d.id, d]));
      setApprovals("approvals", toMap(approvals as never));
      setApprovals("aiAppr", toMap(aiAppr as never));
      setApprovals("fixAppr", toMap(fixAppr as never));

      const [growth, beatRes, businesses, bizMetaRes, accountsRes, goalRes] = await Promise.all([
        dbGet("growth"),
        api.getMeta("agent"),
        dbGet<Business>("businesses"),
        api.getMeta("business"),
        api.getMeta("accounts"),
        api.getMeta("goal"),
      ]);
      const maslaDoc = (growth as { id: string; [k: string]: unknown }[]).find((d) => d.id === "masla");
      const statsDoc = (growth as { id: string; [k: string]: unknown }[]).find((d) => d.id === "stats");
      setMeta("masla", maslaDoc ?? null);
      setMeta("stats", statsDoc ?? null);
      setMeta("beat", (beatRes as { data: unknown })?.data ?? null);
      setMeta("businesses", businesses);
      setMeta("business", (bizMetaRes as { data: unknown })?.data ?? null);
      setMeta("accounts", (accountsRes as { data: unknown })?.data ?? null);
      setMeta("goal", (goalRes as { data: unknown })?.data ?? null);
    } catch {
      setBanner("Couldn't load data. Check your connection.");
    }
  }

  if (!authed) {
    return <AuthGate onAuth={handleAuth} />;
  }

  const bizList = businesses.length ? businesses : [{ id: "gomax", name: "GoMax Industries", logo: "/media/logo.png" }, { id: "mehshafa", name: "Mehshafa" }];
  const curBiz = bizList.find((b) => b.id === biz) ?? bizList[0];
  const h = new Date().getHours();
  const greeting = h < 12 ? "Good morning" : h < 17 ? "Good afternoon" : "Good evening";
  const busy = beat?.working?.length;

  const titleMap: Record<string, string> = {
    inbox: `${curBiz.name} inbox`,
    ...TAB_TITLES,
  };
  const rawTitle = titleMap[tab] ?? tab;
  const isEmphTitle = ["inbox", "calendar", "content", "ideas", "insights", "admin"].includes(tab);

  return (
    <div className="app">
      <Sidebar />
      <div className="main">
        <div className="mtop">
          <span style={{ font: "400 18px var(--display)" }}>Control Room</span>
          <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
            <select
              value={biz}
              onChange={(e) => useStore.getState().setBiz(e.target.value)}
              className="accsel"
              aria-label="Client"
            >
              {bizList.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
            </select>
          </div>
        </div>

        <div className="pagehead">
          <h1>
            {isEmphTitle
              ? <>
                  {rawTitle.replace(/ (\S+)$/, " ").trimEnd()}{" "}
                  <em>{rawTitle.match(/\S+$/)}</em>
                </>
              : rawTitle
            }
            <div className="sub">{TAB_SUBS[tab] ?? ""}</div>
          </h1>
          <div className="hstat">
            <select
              value={biz}
              onChange={(e) => useStore.getState().setBiz(e.target.value)}
              className="accsel"
              aria-label="Client"
            >
              {bizList.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
            </select>
            <span className="beat">
              <i className={busy ? "busy" : beat ? "ok" : ""} />
              <span>{beat ? (busy ? "Claude is working" : "Claude ready") : "Connecting…"}</span>
            </span>
          </div>
        </div>

        {banner && <div className="banner">{banner}</div>}

        {tab === "inbox" && <section><InboxPanel /></section>}
        {tab === "calendar" && <section><CalendarPanel /></section>}
        {tab === "content" && <section><ContentPanel /></section>}
        {tab === "ideas" && <section><IdeasPanel /></section>}
        {tab === "insights" && <section><InsightsPanel /></section>}
        {tab === "settings" && <section><SettingsPanel /></section>}
        {tab === "admin" && <section><AdminPanel /></section>}
      </div>
      <TabBar />
      <Toast />
    </div>
  );
}
