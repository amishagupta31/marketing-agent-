/* The one API client.
 *
 * The session lives in HttpOnly cookies set by the backend, so there is no
 * token in localStorage, no token in JavaScript, and nothing for an injected
 * script to steal. Requests go to this app's own origin: next.config.ts
 * rewrites /api/* to the backend, which keeps the cookies first-party.
 *
 * When the access token expires the client refreshes once, in a single
 * in-flight request shared by every caller, and replays the original call.
 */
const BASE = process.env.NEXT_PUBLIC_API_BASE ?? "";

export type Member = { role: string; name: string | null } | null;
export type Session = {
  id: string | null;
  email: string | null;
  member: Member;
  role: string | null;
  permissions: string[];
};

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
    this.name = "ApiError";
  }
}

/* --- session-expiry notification ------------------------------------- */
type Listener = () => void;
const sessionEndedListeners = new Set<Listener>();

export function onSessionEnded(fn: Listener): () => void {
  sessionEndedListeners.add(fn);
  return () => sessionEndedListeners.delete(fn);
}

function sessionEnded() {
  sessionEndedListeners.forEach((fn) => {
    try { fn(); } catch { /* a listener must never break a request */ }
  });
}

/* --- single-flight refresh ------------------------------------------- */
let refreshing: Promise<boolean> | null = null;

async function refreshSession(): Promise<boolean> {
  if (!refreshing) {
    refreshing = fetch(BASE + "/api/auth/refresh", { method: "POST", credentials: "include" })
      .then((res) => res.ok)
      .catch(() => false)
      .finally(() => { refreshing = null; });
  }
  return refreshing;
}

const NO_RETRY = ["/api/auth/login", "/api/auth/refresh", "/api/auth/logout", "/api/auth/set-password"];

async function req<T>(path: string, init: RequestInit = {}, retry = true): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...((init.headers as Record<string, string>) ?? {}),
  };

  const res = await fetch(BASE + path, { ...init, headers, credentials: "include" });

  if (res.status === 401 && retry && !NO_RETRY.includes(path)) {
    if (await refreshSession()) return req<T>(path, init, false);
    sessionEnded();
  }

  const json = await res.json().catch(() => ({}));
  if (!res.ok) {
    if (res.status === 401) sessionEnded();
    throw new ApiError(res.status, (json as { detail?: string }).detail ?? "Something went wrong");
  }
  return json as T;
}

export const api = {
  /* --- session --- */
  login: (email: string, password: string) =>
    req<{ ok: boolean; user: { id: string; email: string }; member: Member; role: string }>(
      "/api/auth/login", { method: "POST", body: JSON.stringify({ email, password }) },
    ),

  logout: () => req<{ ok: boolean }>("/api/auth/logout", { method: "POST" }),

  refresh: () => req<{ ok: boolean }>("/api/auth/refresh", { method: "POST" }),

  me: () => req<{ ok: boolean } & Session>("/api/auth/me"),

  reset: (email: string) =>
    req<{ ok: boolean }>("/api/auth/reset", { method: "POST", body: JSON.stringify({ email }) }),

  setPassword: (accessToken: string, password: string) =>
    req<{ ok: boolean; email: string; member: Member }>("/api/auth/set-password", {
      method: "POST", body: JSON.stringify({ access_token: accessToken, password }),
    }),

  /* --- data --- */
  getCollection: <T>(collection: string) => req<T[]>("/api/data/" + collection),

  upsertDoc: (collection: string, id: string, data: Record<string, unknown>) =>
    req("/api/data/" + collection + "/" + id, { method: "PUT", body: JSON.stringify({ data }) }),

  deleteDoc: (collection: string, id: string) =>
    req("/api/data/" + collection + "/" + id, { method: "DELETE" }),

  mergeDoc: (collection: string, id: string, patch: Record<string, unknown>) =>
    req("/api/data/rpc/merge", { method: "POST", body: JSON.stringify({ collection, id, patch }) }),

  getMeta: (id: string) => req<{ data: unknown }>("/api/data/meta/" + id),

  /* --- Instagram --- */
  igConnect: (account: string) =>
    req<{ ok: boolean; provider: string; url: string }>("/api/ig/connect", {
      method: "POST", body: JSON.stringify({ account }),
    }),

  igStatus: (account: string) =>
    req<{ ok: boolean; connected: boolean; handle: string; provider: string }>("/api/ig/status", {
      method: "POST", body: JSON.stringify({ account }),
    }),

  igPublish: (postId: string, account: string) =>
    req<{ ok: boolean; permalink?: string; already?: boolean }>("/api/ig/publish", {
      method: "POST", body: JSON.stringify({ postId, account }),
    }),

  /* --- agents --- */
  nudge: (agent?: string) =>
    req<{ ok: boolean }>("/api/nudge", { method: "POST", body: JSON.stringify({ agent }) }),
};
