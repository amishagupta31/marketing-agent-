"use client";
import { useEffect, useState } from "react";
import { supabase } from "@/lib/supabase";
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

  /* ---- Boot: check existing session ---- */
  useEffect(() => {
    supabase.auth.getSession().then(({ data }) => {
      if (data?.session) bootData();
    });
    supabase.auth.onAuthStateChange((_event, session) => {
      if (session) bootData();
    });
    // Handle hash-based tab navigation
    const hash = location.hash.slice(1) as TabId;
    if (["inbox","calendar","content","ideas","insights","settings","admin"].includes(hash)) {
      setTab(hash);
    }
    window.addEventListener("hashchange", () => {
      const h = location.hash.slice(1) as TabId;
      if (["inbox","calendar","content","ideas","insights","settings","admin"].includes(h)) setTab(h);
    });
  }, []);

  async function bootData() {
    setAuthed(true);

    // Get current user
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return;

    const { data: member } = await supabase.from("members").select("role,name").eq("email", user.email!.toLowerCase()).single();
    if (member) {
      setAuth(user.email!, member.name ?? user.email!, member.role === "owner");
    }

    // Set up Realtime subscriptions
    const channel = supabase
      .channel("docs-live")
      .on("postgres_changes", { event: "*", schema: "public", table: "docs" }, () => {
        refreshCollections();
      })
      .subscribe((status) => {
        if (status === "CHANNEL_ERROR") setBanner("Live updates stopped. Reload to reconnect.");
        if (status === "SUBSCRIBED") setBanner("");
      });

    // Initial load
    const timer = setTimeout(() => setBanner("Still connecting… data can't be reached yet."), 10000);
    await refreshCollections();
    clearTimeout(timer);
    setBanner("");

    return () => { supabase.removeChannel(channel); };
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

      // Approvals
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

      // Meta
      const [growth, beat, businesses, bizMeta, accounts, goal] = await Promise.all([
        dbGet("growth"),
        supabase.from("docs").select("data").eq("collection","meta").eq("id","agent").single(),
        dbGet<Business>("businesses"),
        supabase.from("docs").select("data").eq("collection","meta").eq("id","business").single(),
        supabase.from("docs").select("data").eq("collection","meta").eq("id","accounts").single(),
        supabase.from("docs").select("data").eq("collection","meta").eq("id","goal").single(),
      ]);
      const maslaDoc = (growth as { id: string; [k: string]: unknown }[]).find((d) => d.id === "masla");
      const statsDoc = (growth as { id: string; [k: string]: unknown }[]).find((d) => d.id === "stats");
      setMeta("masla", maslaDoc ?? null);
      setMeta("stats", statsDoc ?? null);
      setMeta("beat", beat.data?.data ?? null);
      setMeta("businesses", businesses);
      setMeta("business", bizMeta.data?.data ?? null);
      setMeta("accounts", accounts.data?.data ?? null);
      setMeta("goal", goal.data?.data ?? null);
    } catch {
      setBanner("Couldn't load data. Check your connection.");
    }
  }

  if (!authed) {
    return <AuthGate onAuth={() => { setAuthed(true); bootData(); }} />;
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
        {/* Mobile top bar */}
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

        {/* Page header */}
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

        {/* Panels */}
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
