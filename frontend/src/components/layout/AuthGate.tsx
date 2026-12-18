"use client";
import { useState, FormEvent } from "react";
import { supabase } from "@/lib/supabase";

interface AuthGateProps {
  onAuth: () => void;
}

export function AuthGate({ onAuth }: AuthGateProps) {
  const [mode, setMode] = useState<"login" | "reset">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [resetSent, setResetSent] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      if (mode === "reset") {
        const { error: e } = await supabase.auth.resetPasswordForEmail(email, {
          redirectTo: location.origin + "?reset=1",
        });
        if (e) throw e;
        setResetSent(true);
        setLoading(false);
        return;
      }

      const { data, error: e } = await supabase.auth.signInWithPassword({ email, password });
      if (e) throw e;

      // Check team membership
      const { data: row, error: me } = await supabase
        .from("members")
        .select("role,name")
        .eq("email", email.toLowerCase())
        .single();

      if (me || !row) {
        await supabase.auth.signOut();
        throw new Error("You're not on the team list. Contact the owner.");
      }

      onAuth();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Sign in failed");
    } finally {
      setLoading(false);
    }
  };

  if (resetSent) {
    return (
      <div className="gate">
        <div className="gate-box">
          <div className="gate-logo"><b>Control Room</b></div>
          <div className="card" style={{ padding: "20px", textAlign: "center", display: "flex", flexDirection: "column", gap: 12 }}>
            <strong>Check your email</strong>
            <p style={{ color: "var(--ink2)", fontSize: 13.5 }}>Password reset link sent to {email}</p>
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
          <b>Control Room</b>
        </div>
        <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <label>
            Email
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
              autoComplete="email"
              style={{ marginTop: 4 }}
            />
          </label>
          {mode === "login" && (
            <label>
              Password
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                required
                autoComplete="current-password"
                style={{ marginTop: 4 }}
              />
            </label>
          )}
          {error && <p className="gate-error">{error}</p>}
          <button className="btn pri" type="submit" disabled={loading}>
            {loading ? "Signing in…" : mode === "reset" ? "Send reset link" : "Sign in"}
          </button>
          <button
            type="button"
            className="btn quiet"
            style={{ fontSize: 13 }}
            onClick={() => { setMode(mode === "login" ? "reset" : "login"); setError(""); }}
          >
            {mode === "login" ? "Forgot password?" : "Back to sign in"}
          </button>
        </form>
      </div>
    </div>
  );
}
