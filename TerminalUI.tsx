"use client";

import React from "react";
import { AlertTriangle, CheckCircle2, Clock, Info, ShieldAlert } from "lucide-react";

export function SectionCard({
  title,
  subtitle,
  badge,
  children,
}: {
  title: string;
  subtitle?: string;
  badge?: React.ReactNode;
  children: React.ReactNode;
}) {
  return (
    <section className="bg-terminal-surface border border-terminal-border rounded-lg p-4 md:p-5">
      <div className="flex flex-wrap items-start justify-between gap-2 pb-3 mb-4 border-b border-terminal-border/70">
        <div>
          <h2 className="text-sm md:text-base font-semibold text-white tracking-tight">
            {title}
          </h2>
          {subtitle && (
            <p className="text-xs text-slate-400 mt-0.5">{subtitle}</p>
          )}
        </div>
        {badge}
      </div>
      {children}
    </section>
  );
}

export function SetupStateBanner({
  title,
  detail,
  envVar,
}: {
  title: string;
  detail: string;
  envVar?: string;
}) {
  return (
    <div className="rounded-lg border border-amber-500/40 bg-amber-950/25 p-4 flex items-start gap-3">
      <AlertTriangle className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
      <div className="text-xs space-y-1">
        <div className="font-semibold text-amber-200">{title}</div>
        <p className="text-amber-100/80 leading-relaxed">{detail}</p>
        {envVar && (
          <div className="pt-1 font-mono text-[11px] text-amber-300">
            Required backend env var: <code className="bg-black/40 px-1.5 py-0.5 rounded">{envVar}</code>
          </div>
        )}
      </div>
    </div>
  );
}

export function CategoryTag({
  kind,
}: {
  kind: "FACT" | "FORECAST" | "EXPERIMENTAL" | "EXPLANATION" | "DELAYED" | "SETUP_REQUIRED";
}) {
  const styles: Record<string, string> = {
    FACT: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
    FORECAST: "bg-sky-500/15 text-sky-300 border-sky-500/30",
    EXPERIMENTAL: "bg-amber-500/15 text-amber-300 border-amber-500/30",
    EXPLANATION: "bg-purple-500/15 text-purple-300 border-purple-500/30",
    DELAYED: "bg-slate-700/60 text-slate-300 border-slate-600",
    SETUP_REQUIRED: "bg-rose-500/15 text-rose-300 border-rose-500/30",
  };
  return (
    <span
      className={`inline-flex items-center gap-1 px-2 py-0.5 rounded border text-[10px] font-mono font-semibold uppercase tracking-wider ${styles[kind]}`}
    >
      {kind === "FACT" && <CheckCircle2 className="w-3 h-3" />}
      {kind === "EXPERIMENTAL" && <ShieldAlert className="w-3 h-3" />}
      {kind === "DELAYED" && <Clock className="w-3 h-3" />}
      {kind === "EXPLANATION" && <Info className="w-3 h-3" />}
      {kind.replace("_", " ")}
    </span>
  );
}

export function ProbabilityBar({
  distribution,
}: {
  distribution: Record<string, number>;
}) {
  const entries = Object.entries(distribution);
  const colors = ["bg-emerald-500", "bg-rose-500", "bg-slate-400", "bg-sky-500"];
  return (
    <div className="space-y-2">
      <div className="h-3 w-full rounded overflow-hidden flex bg-terminal-bg border border-terminal-border">
        {entries.map(([label, pct], i) => (
          <div
            key={label}
            style={{ width: `${pct}%` }}
            className={`${colors[i % colors.length]} h-full transition-all`}
            title={`${label}: ${pct}%`}
          />
        ))}
      </div>
      <div className="flex flex-wrap gap-3 text-xs font-mono tabular-nums">
        {entries.map(([label, pct], i) => (
          <div key={label} className="flex items-center gap-1.5">
            <span className={`w-2 h-2 rounded-full ${colors[i % colors.length]}`} />
            <span className="text-slate-300">{label}:</span>
            <span className="font-semibold text-white">{pct.toFixed(2)}%</span>
          </div>
        ))}
      </div>
    </div>
  );
}
