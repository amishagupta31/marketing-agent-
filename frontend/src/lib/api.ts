const BASE = process.env.NEXT_PUBLIC_BACKEND_URL ?? "";

export function getToken(): string | null {
  try { return localStorage.getItem("cr_token") ?? sessionStorage.getItem("cr_token"); } catch { return null; }
}

export function saveToken(token: string, remember: boolean = true) {
  try {
    if (remember) {
      sessionStorage.removeItem("cr_token");
      localStorage.setItem("cr_token", token);
    } else {
      localStorage.removeItem("cr_token");
      sessionStorage.setItem("cr_token", token);
    }
  } catch {}
}

export function clearToken() {
  try { localStorage.removeItem("cr_token"); sessionStorage.removeItem("cr_token"); } catch {}
}

async function req<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(init.headers as Record<string, string> ?? {}),
  };
  if (token) headers["Authorization"] = "Bearer " + token;

  const res = await fetch(BASE + path, { ...init, headers });
  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(json.detail ?? "Request failed");
  return json as T;
}

export const api = {
  login: (email: string, password: string) =>
    req<{ access_token: string; refresh_token: string; user: { email: string; id: string }; member: { role: string; name: string } }>(
      "/api/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }
    ),

  logout: () => req("/api/auth/logout", { method: "POST" }),

  reset: (email: string) =>
    req("/api/auth/reset", { method: "POST", body: JSON.stringify({ email }) }),

  me: () => req<{ email: string; id: string; member: { role: string; name: string } }>("/api/auth/me"),

  getCollection: <T>(collection: string) =>
    req<T[]>("/api/data/" + collection),

  upsertDoc: (collection: string, id: string, data: Record<string, unknown>) =>
    req("/api/data/" + collection + "/" + id, { method: "PUT", body: JSON.stringify({ data }) }),

  deleteDoc: (collection: string, id: string) =>
    req("/api/data/" + collection + "/" + id, { method: "DELETE" }),

  mergeDoc: (collection: string, id: string, patch: Record<string, unknown>) =>
    req("/api/data/rpc/merge", { method: "POST", body: JSON.stringify({ collection, id, patch }) }),

  getMeta: (id: string) =>
    req<{ data: unknown }>("/api/data/meta/" + id),

  callAction: (action: string, body: Record<string, unknown> = {}) =>
    req<{ ok: boolean; [k: string]: unknown }>("/api/ig?action=" + action, {
      method: "POST", body: JSON.stringify(body),
    }),
};
