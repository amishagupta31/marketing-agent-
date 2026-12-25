"use client";
/* The one place the app knows who is signed in.
 *
 * Every component reads the session from here; nothing keeps its own copy and
 * nothing reads a token, because there is none to read — the session is in
 * HttpOnly cookies and the backend is the only thing that can see it.
 */
import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";
import { api, onSessionEnded, type Member, type Session } from "./api";
import { useStore } from "./store";

type Status = "loading" | "signed-in" | "signed-out";

interface AuthValue {
  status: Status;
  session: Session | null;
  email: string;
  name: string;
  role: string | null;
  isOwner: boolean;
  can: (permission: string) => boolean;
  signIn: (email: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
  reload: () => Promise<void>;
}

const AuthContext = createContext<AuthValue | null>(null);

const EMPTY: Session = { id: null, email: null, member: null, role: null, permissions: [] };

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [status, setStatus] = useState<Status>("loading");
  const [session, setSession] = useState<Session | null>(null);
  const mounted = useRef(true);

  const apply = useCallback((next: Session | null) => {
    setSession(next);
    setStatus(next ? "signed-in" : "signed-out");
    // Keep the UI store in step: one source, copied in one place.
    useStore.getState().setAuth(
      next?.email ?? "",
      next?.member?.name ?? next?.email ?? "",
      next?.role ?? null,
      next?.permissions ?? [],
    );
  }, []);

  const reload = useCallback(async () => {
    try {
      const me = await api.me();
      if (!mounted.current) return;
      apply({ id: me.id, email: me.email, member: me.member, role: me.role, permissions: me.permissions });
    } catch {
      if (mounted.current) apply(null);
    }
  }, [apply]);

  /* Boot: ask the backend who we are. An expired access token is refreshed
     inside the client, so a returning tab stays signed in. */
  useEffect(() => {
    mounted.current = true;
    reload();
    const stop = onSessionEnded(() => { if (mounted.current) apply(null); });
    return () => { mounted.current = false; stop(); };
  }, [reload, apply]);

  /* Refresh ahead of the hour-long access token, and whenever the tab
     comes back, so a long-open Control Room never falls over mid-click. */
  useEffect(() => {
    if (status !== "signed-in") return;
    const timer = setInterval(() => { api.refresh().catch(() => {}); }, 45 * 60 * 1000);
    const onVisible = () => { if (document.visibilityState === "visible") api.refresh().catch(() => {}); };
    document.addEventListener("visibilitychange", onVisible);
    return () => { clearInterval(timer); document.removeEventListener("visibilitychange", onVisible); };
  }, [status]);

  const signIn = useCallback(async (email: string, password: string) => {
    const res = await api.login(email, password);
    apply({
      id: res.user.id,
      email: res.user.email,
      member: res.member as Member,
      role: res.role,
      permissions: [],
    });
    await reload();   // get the permission list from the backend, never guessed here
  }, [apply, reload]);

  const signOut = useCallback(async () => {
    await api.logout().catch(() => {});
    apply(null);
  }, [apply]);

  const value = useMemo<AuthValue>(() => {
    const current = session ?? EMPTY;
    return {
      status,
      session,
      email: current.email ?? "",
      name: current.member?.name ?? current.email ?? "",
      role: current.role,
      isOwner: current.role === "owner",
      can: (permission: string) => current.permissions.includes(permission),
      signIn,
      signOut,
      reload,
    };
  }, [status, session, signIn, signOut, reload]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthValue {
  const value = useContext(AuthContext);
  if (!value) throw new Error("useAuth must be used inside <AuthProvider>");
  return value;
}
