import { create } from "zustand";
import type {
  Post, Task, Idea, Agent, AiReel, Report, Business,
  BeatState, GoalState, StatsState, AccountsMeta, Approval, Platform,
} from "./types";
import { api } from "./api";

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
  /* Auth — a copy of the session held by lib/auth.tsx, for convenience in
     components. The backend is what actually enforces any of it. */
  email: string;
  me: string | null;
  role: string | null;
  permissions: string[];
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
  setAuth: (email: string, me: string, role: string | null, permissions: string[]) => void;
  can: (permission: string) => boolean;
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
  role: null,
  permissions: [],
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

  setAuth: (email, me, role, permissions) =>
    set({ email, me, role, permissions, isOwner: role === "owner" }),

  can: (permission) => get().permissions.includes(permission),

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

/* ---------- DB helpers (all go through backend) ---------- */
export async function dbGet<T>(collection: string): Promise<T[]> {
  return api.getCollection<T>(collection);
}

export async function dbSet(collection: string, id: string, data: Record<string, unknown>): Promise<void> {
  await api.upsertDoc(collection, id, data);
}

export async function dbUpdate(collection: string, id: string, patch: Record<string, unknown>): Promise<void> {
  await api.mergeDoc(collection, id, patch);
}

export async function dbDelete(collection: string, id: string): Promise<void> {
  await api.deleteDoc(collection, id);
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

/* ---------- Instagram helpers (each one its own endpoint) ---------- */
export async function igConnect(account: string) {
  return api.igConnect(account);
}

export async function igStatus(account: string) {
  return api.igStatus(account);
}

export async function igPublish(postId: string, account: string) {
  return api.igPublish(postId, account);
}
