import { create } from "zustand";
import type {
  Post, Task, Idea, Agent, AiReel, Report, Business,
  BeatState, GoalState, StatsState, AccountsMeta, Approval, Platform,
} from "./types";
import { supabase } from "./supabase";
import { TODAY } from "./utils";

export type TabId = "inbox" | "calendar" | "content" | "ideas" | "insights" | "settings" | "admin";

interface RawCollections {
  posts: Post[];
  tasks: Task[];
  ideas: Idea[];
  reports: Report[];
  ai: AiReel[];
  agents: Agent[];
}

interface AppState {
  /* Auth */
  email: string;
  me: string | null;
  isOwner: boolean;
  loaded: boolean;

  /* Navigation */
  tab: TabId;
  sel: string | null;
  dtab: string;
  mobileDetail: boolean;
  platform: Platform;

  /* Data — raw (all workspaces) */
  raw: RawCollections;

  /* Data — filtered to current workspace */
  posts: Post[];
  tasks: Task[];
  ideas: Idea[];
  reports: Report[];
  ai: AiReel[];
  agents: Agent[];

  /* Decisions */
  approvals: Record<string, Approval>;
  aiAppr: Record<string, Approval>;
  fixAppr: Record<string, Approval>;

  /* Meta */
  goal: GoalState | null;
  masla: unknown;
  stats: StatsState | null;
  beat: BeatState | null;
  accounts: AccountsMeta | null;
  business: Record<string, string> | null;
  businesses: Business[];

  /* Workspace */
  biz: string;

  /* UI */
  cf: { type: string; view: string; q: string };
  ifl: string;
  calOff: number;
  mStep: string;
  showDone: boolean;
  editIdea: string | null;
  listY: number;

  /* Actions */
  setBiz: (id: string) => void;
  setTab: (tab: TabId) => void;
  setSel: (key: string | null, dtab?: string) => void;
  setLoaded: (v: boolean) => void;
  setAuth: (email: string, me: string, isOwner: boolean) => void;
  applyBiz: () => void;
  setRaw: (key: keyof RawCollections, docs: Post[] & Task[] & Idea[] & Report[] & AiReel[] & Agent[]) => void;
  setApprovals: (k: "approvals" | "aiAppr" | "fixAppr", v: Record<string, Approval>) => void;
  setMeta: (k: string, v: unknown) => void;
  setPlatform: (p: Platform) => void;
  patch: (partial: Partial<AppState>) => void;
}

const bizOf = (d: { business?: string }): string => d.business ?? "gomax";

const getStoredBiz = (): string => {
  try { return localStorage.getItem("cr_biz") ?? "gomax"; } catch { return "gomax"; }
};

const getStoredPlatform = (): Platform => {
  try {
    const v = localStorage.getItem("cr.plat");
    if (v === "ig" || v === "yt" || v === "wa") return v;
  } catch {}
  return "ig";
};

export const useStore = create<AppState>((set, get) => ({
  email: "",
  me: null,
  isOwner: false,
  loaded: false,

  tab: "inbox",
  sel: null,
  dtab: "details",
  mobileDetail: false,
  platform: getStoredPlatform(),

  raw: { posts: [], tasks: [], ideas: [], reports: [], ai: [], agents: [] },
  posts: [],
  tasks: [],
  ideas: [],
  reports: [],
  ai: [],
  agents: [],

  approvals: {},
  aiAppr: {},
  fixAppr: {},

  goal: null,
  masla: null,
  stats: null,
  beat: null,
  accounts: null,
  business: null,
  businesses: [],

  biz: getStoredBiz(),

  cf: { type: "all", view: "active", q: "" },
  ifl: "open",
  calOff: 0,
  mStep: "M",
  showDone: false,
  editIdea: null,
  listY: 0,

  setBiz: (id) => {
    try { localStorage.setItem("cr_biz", id); } catch {}
    set({ biz: id, sel: null, mobileDetail: false });
    get().applyBiz();
  },

  setTab: (tab) => {
    set({ tab });
    try { history.replaceState(null, "", "#" + tab); } catch {}
  },

  setSel: (key, dtab) => {
    set({ sel: key, ...(dtab ? { dtab } : {}), mobileDetail: !!key });
  },

  setLoaded: (v) => set({ loaded: v }),

  setAuth: (email, me, isOwner) => set({ email, me, isOwner }),

  applyBiz: () => {
    const { raw, biz } = get();
    set({
      posts: (raw.posts as Post[]).filter((d) => bizOf(d) === biz),
      tasks: (raw.tasks as Task[]).filter((d) => bizOf(d) === biz),
      ideas: (raw.ideas as Idea[]).filter((d) => bizOf(d) === biz),
      reports: (raw.reports as Report[]).filter((d) => bizOf(d) === biz),
      ai: (raw.ai as AiReel[]).filter((d) => bizOf(d) === biz),
    });
  },

  setRaw: (key, docs) => {
    const raw = { ...get().raw, [key]: docs };
    set({ raw });
    get().applyBiz();
  },

  setApprovals: (k, v) => set({ [k]: v } as Pick<AppState, "approvals" | "aiAppr" | "fixAppr">),

  setMeta: (k, v) => set({ [k]: v } as Partial<AppState>),

  setPlatform: (p) => {
    try { localStorage.setItem("cr.plat", p); } catch {}
    set({ platform: p });
  },

  patch: (partial) => set(partial as Partial<AppState>),
}));

/* ---------- Supabase DB helpers ---------- */
export async function dbGet<T>(collection: string): Promise<T[]> {
  const { data, error } = await supabase
    .from("docs")
    .select("id,data")
    .eq("collection", collection);
  if (error) throw error;
  return (data ?? []).map((row) => ({ id: row.id, ...(row.data as Record<string, unknown>) })) as T[];
}

export async function dbSet(collection: string, id: string, data: Record<string, unknown>): Promise<void> {
  const { error } = await supabase.from("docs").upsert({ collection, id, data });
  if (error) throw error;
}

export async function dbUpdate(collection: string, id: string, patch: Record<string, unknown>): Promise<void> {
  const { error } = await supabase.rpc("doc_merge", { c: collection, i: id, patch });
  if (error) throw error;
}

export async function dbDelete(collection: string, id: string): Promise<void> {
  const { error } = await supabase.from("docs").delete().eq("collection", collection).eq("id", id);
  if (error) throw error;
}

export async function dbAdd(collection: string, data: Record<string, unknown>): Promise<string> {
  const id = crypto.randomUUID();
  await dbSet(collection, id, data);
  return id;
}

/* ---------- History helper ---------- */
export function historyEntry(what: string, by?: string | null) {
  return {
    history: [
      { what, when: new Date().toLocaleString("en-IN", { day: "numeric", month: "short", hour: "numeric", minute: "2-digit" }), by: by ?? "Claude" },
    ],
  };
}

/* ---------- API call helper (proxied through Next.js to backend) ---------- */
export async function callApi(action: string, body?: Record<string, unknown>) {
  const { data } = await supabase.auth.getSession();
  const token = data?.session?.access_token;
  if (!token) throw new Error("Sign in first");
  const r = await fetch("/api/ig?action=" + action, {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: JSON.stringify(body ?? {}),
  });
  const j = await r.json().catch(() => ({}));
  if (!j.ok) throw new Error(j.why ?? "Didn't work");
  return j;
}
