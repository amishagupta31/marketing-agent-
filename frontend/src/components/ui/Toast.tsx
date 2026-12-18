"use client";
import { useEffect, useState, useCallback } from "react";

let _show: ((msg: string) => void) | null = null;

export function toast(msg: string) {
  _show?.(msg);
}

export function Toast() {
  const [msg, setMsg] = useState("");
  const [on, setOn] = useState(false);

  const show = useCallback((m: string) => {
    setMsg(m);
    setOn(true);
    setTimeout(() => setOn(false), 2200);
  }, []);

  useEffect(() => {
    _show = show;
    return () => { _show = null; };
  }, [show]);

  return (
    <div className={`toast${on ? " on" : ""}`} role="status">
      {msg}
    </div>
  );
}
