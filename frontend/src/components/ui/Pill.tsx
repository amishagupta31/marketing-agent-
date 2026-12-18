"use client";
import { ST } from "@/lib/vocab";

interface PillProps {
  status: string;
  className?: string;
}

export function Pill({ status, className }: PillProps) {
  const [label, cls] = ST[status] ?? ["Unknown", "t-neutral"];
  return (
    <span className={`pill ${cls}${className ? " " + className : ""}`}>
      {label}
    </span>
  );
}

export function PillRaw({ label, cls, className }: { label: string; cls: string; className?: string }) {
  return (
    <span className={`pill ${cls}${className ? " " + className : ""}`}>
      {label}
    </span>
  );
}
