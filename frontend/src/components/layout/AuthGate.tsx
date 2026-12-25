"use client";
/* Sign in, forgot password, and the invitation / recovery link.
 *
 * There is one sign-in path in the product and this is it. The one-time token
 * Supabase puts in the link is read from the URL hash, sent straight to the
 * backend, and never stored anywhere.
 */
import { useEffect, useState, FormEvent } from "react";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { Icon } from "@/lib/icons";

type Mode = "login" | "reset" | "set-password";
type LinkKind = "invite" | "recovery";

function linkTokenFromUrl(): { token: string; kind: LinkKind } | null {
  if (typeof window === "undefined") return null;
  const hash = new URLSearchParams(window.location.hash.replace(/^#/, ""));
  const type = hash.get("type");
  if (type !== "recovery" && type !== "invite") return null;
  const token = hash.get("access_token");
  return token ? { token, kind: type } : null;
}

function linkErrorFromUrl(): string | null {
  if (typeof window === "undefined") return null;
  const hash = new URLSearchParams(window.location.hash.replace(/^#/, ""));
  if (!hash.get("error")) return null;
  const description = hash.get("error_description") ?? "";
  if (/expired/i.test(description)) return "This link has expired. Ask the owner to send a new one.";
  return "This link can't be used any more. Ask the owner to send a new one.";
}

export function AuthGate() {
  const { signIn } = useAuth();
  const [mode, setMode] = useState<Mode>("login");
  const [linkKind, setLinkKind] = useState<LinkKind>("recovery");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [password2, setPassword2] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [resetSent, setResetSent] = useState(false);
  const [passwordSet, setPasswordSet] = useState(false);
  const [progress, setProgress] = useState(0);
  const [linkToken, setLinkToken] = useState<string | null>(null);

  useEffect(() => {
    const dead = linkErrorFromUrl();
    if (dead) {
      setError(dead);
      history.replaceState(null, "", window.location.pathname + window.location.search);
      return;
    }
    const link = linkTokenFromUrl();
    if (link) {
      setLinkToken(link.token);
      setLinkKind(link.kind);
      setMode("set-password");
      // Take the one-time token out of the address bar straight away.
      history.replaceState(null, "", window.location.pathname + window.location.search);
    }
  }, []);

  const withProgress = async (fn: () => Promise<void>) => {
    setError("");
    setLoading(true);
    setProgress(8);
    const tick = setInterval(() => {
      setProgress((p) => (p >= 90 ? p : p + (90 - p) * 0.15 + 1));
    }, 150);
    try {
      await fn();
      setProgress(100);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      clearInterval(tick);
      setLoading(false);
      setProgress(0);
    }
  };

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (mode === "set-password") {
      if (password !== password2) { setError("Passwords don't match"); return; }
      withProgress(async () => {
        const res = await api.setPassword(linkToken!, password);
        setPasswordSet(true);
        setEmail(res.email);
        setPassword("");
        setPassword2("");
      });
      return;
    }
    withProgress(async () => {
      if (mode === "reset") {
        await api.reset(email);
        setResetSent(true);
        return;
      }
      await signIn(email, password);
    });
  };

  const shell = (children: React.ReactNode) => (
    <div className="gate">
      <div className="gate-box">
        <div className="gate-logo">
          <img src="/logo.png" alt="" height={26} />
          <b>Control Room</b>
        </div>
        {children}
      </div>
    </div>
  );

  const bar = loading && (
    <div className="gate-progress">
      <div className="bar"><div className="fill" style={{ width: `${Math.min(progress, 100)}%` }} /></div>
      <div className="label">
        <span>Processing…</span>
        <span>{Math.round(Math.min(progress, 100))}%</span>
      </div>
    </div>
  );

  if (mode === "set-password" && passwordSet) {
    return shell(
      <div className="card gate-done">
        <Icon name="check2" size={32} className="gate-done-icon" />
        <strong>Password set</strong>
        <p className="muted">You&rsquo;re signed in as {email}.</p>
        <button className="btn pri" onClick={() => location.reload()}>Open the Control Room</button>
      </div>,
    );
  }

  if (mode === "set-password") {
    return shell(
      <form onSubmit={handleSubmit} className="card">
        <p className="muted" style={{ margin: 0 }}>
          {linkKind === "invite"
            ? "Welcome. Choose a password for your Control Room login."
            : "Choose a new password for your Control Room login."}
        </p>
        <label>
          New password
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)}
                 placeholder="At least 6 characters" required minLength={6}
                 autoComplete="new-password" autoFocus />
        </label>
        <label>
          Confirm password
          <input type="password" value={password2} onChange={(e) => setPassword2(e.target.value)}
                 placeholder="Same password again" required minLength={6} autoComplete="new-password" />
        </label>
        {error && <p className="gate-error">{error}</p>}
        {bar}
        <button className="btn pri" type="submit" disabled={loading}>
          {loading ? "Saving…" : "Save password"}
        </button>
        <button type="button" className="btn quiet gate-switch"
                onClick={() => { setMode("login"); setError(""); setLinkToken(null); }}>
          Back to sign in
        </button>
      </form>,
    );
  }

  if (resetSent) {
    return shell(
      <div className="card gate-done">
        <Icon name="check2" size={32} className="gate-done-icon" />
        <strong>Check your email</strong>
        <p className="muted">
          If {email} has a Control Room login, a link to set a new password is on its way.
          It works once and expires in an hour.
        </p>
        <button className="btn quiet" onClick={() => { setMode("login"); setResetSent(false); }}>
          Back to sign in
        </button>
      </div>,
    );
  }

  return shell(
    <form onSubmit={handleSubmit} className="card">
      <label>
        Email
        <input type="email" value={email} onChange={(e) => setEmail(e.target.value)}
               placeholder="you@example.com" required autoComplete="email" />
      </label>
      {mode === "login" && (
        <label>
          Password
          <div className="gate-field">
            <input type={showPassword ? "text" : "password"} value={password}
                   onChange={(e) => setPassword(e.target.value)} placeholder="••••••••"
                   required autoComplete="current-password" />
            <button type="button" className="gate-eye"
                    aria-label={showPassword ? "Hide password" : "Show password"}
                    onClick={() => setShowPassword((v) => !v)} tabIndex={-1}>
              <Icon name={showPassword ? "eyeOff" : "eye"} size={17} />
            </button>
          </div>
        </label>
      )}
      {error && <p className="gate-error">{error}</p>}
      {bar}
      <button className="btn pri" type="submit" disabled={loading}>
        {loading ? "Signing in…" : mode === "reset" ? "Send reset link" : "Sign in"}
      </button>
      <button type="button" className="btn quiet gate-switch"
              onClick={() => { setMode(mode === "login" ? "reset" : "login"); setError(""); }}>
        {mode === "login" ? "Forgot password?" : "Back to sign in"}
      </button>
    </form>,
  );
}
