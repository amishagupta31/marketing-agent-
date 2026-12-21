"use client";
import { useState, FormEvent } from "react";
import { api, saveToken } from "@/lib/api";
import { Icon } from "@/lib/icons";

interface AuthGateProps {
  onAuth: (token: string, email: string, member: { role: string; name: string }) => void;
}

export function AuthGate({ onAuth }: AuthGateProps) {
  const [mode, setMode] = useState<"login" | "reset">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [remember, setRemember] = useState(true);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [resetSent, setResetSent] = useState(false);
  const [progress, setProgress] = useState(0);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    setProgress(8);
    const tick = setInterval(() => {
      setProgress((p) => (p >= 90 ? p : p + (90 - p) * 0.15 + 1));
    }, 150);
    try {
      if (mode === "reset") {
        await api.reset(email);
        setResetSent(true);
        return;
      }
      const res = await api.login(email, password);
      saveToken(res.access_token, remember);
      setProgress(100);
      onAuth(res.access_token, res.user.email, res.member);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Sign in failed");
    } finally {
      clearInterval(tick);
      setLoading(false);
      setProgress(0);
    }
  };

  if (resetSent) {
    return (
      <div className="gate">
        <div className="gate-box">
          <div className="gate-logo"><Icon name="lock" size={22} /><b>Control Room</b></div>
          <div className="card gate-done">
            <Icon name="check2" size={32} className="gate-done-icon" />
            <strong>Check your email</strong>
            <p className="muted">Password reset link sent to {email}</p>
            <button className="btn quiet" onClick={() => { setMode("login"); setResetSent(false); }}>Back to sign in</button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="gate">
      <div className="gate-box">
        <div className="gate-logo">
          <Icon name="lock" size={22} />
          <b>Control Room</b>
        </div>
        <form onSubmit={handleSubmit} className="card">
          <label>
            Email
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
              autoComplete="email"
            />
          </label>
          {mode === "login" && (
            <label>
              Password
              <div className="gate-field">
                <input
                  type={showPassword ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  required
                  autoComplete="current-password"
                />
                <button
                  type="button"
                  className="gate-eye"
                  aria-label={showPassword ? "Hide password" : "Show password"}
                  onClick={() => setShowPassword((v) => !v)}
                  tabIndex={-1}
                >
                  <Icon name={showPassword ? "eyeOff" : "eye"} size={17} />
                </button>
              </div>
            </label>
          )}
          {mode === "login" && (
            <label className="gate-remember">
              <input type="checkbox" checked={remember} onChange={(e) => setRemember(e.target.checked)} />
              Stay signed in on this device
            </label>
          )}
          {error && <p className="gate-error">{error}</p>}
          {loading && (
            <div className="gate-progress">
              <div className="bar"><div className="fill" style={{ width: `${Math.min(progress, 100)}%` }} /></div>
              <div className="label">
                <span>Processing…</span>
                <span>{Math.round(Math.min(progress, 100))}%</span>
              </div>
            </div>
          )}
          <button className="btn pri" type="submit" disabled={loading}>
            {loading ? "Signing in…" : mode === "reset" ? "Send reset link" : "Sign in"}
          </button>
          <button
            type="button"
            className="btn quiet gate-switch"
            onClick={() => { setMode(mode === "login" ? "reset" : "login"); setError(""); }}
          >
            {mode === "login" ? "Forgot password?" : "Back to sign in"}
          </button>
        </form>
      </div>
    </div>
  );
}
