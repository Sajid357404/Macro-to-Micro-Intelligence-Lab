"use client";

import React, { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";
import { ProviderStatus } from "@/types";
import { CategoryTag, SectionCard } from "@/components/common/TerminalUI";

export default function SourcesHealthPage() {
  const [providers, setProviders] = useState<ProviderStatus[]>([]);
  const [cacheBackend, setCacheBackend] = useState<string>("");

  useEffect(() => {
    apiRequest<{ cache_backend: string; providers: ProviderStatus[] }>("/sources/health")
      .then((res) => {
        setProviders(res.providers);
        setCacheBackend(res.cache_backend);
      })
      .catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl md:text-2xl font-bold text-white">
          Data Sources &amp; System Health
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Transparent provider metadata, update frequencies, licensing boundaries, and API key status. Cache backend: <span className="font-mono text-terminal-accent">{cacheBackend || "checking..."}</span>.
        </p>
      </div>

      <SectionCard title="Configured & Optional Data Providers" badge={<CategoryTag kind="FACT" />}>
        <div className="space-y-3 text-xs">
          {providers.map((p) => (
            <div key={p.id} className="p-4 rounded bg-terminal-bg border border-terminal-border flex flex-col md:flex-row md:items-center justify-between gap-3">
              <div className="space-y-1">
                <div className="font-semibold text-white">{p.provider_name}</div>
                <div className="text-slate-400">{p.data_type} • Frequency: {p.update_frequency}</div>
                <div className="text-[11px] text-slate-500">{p.licensing_limitations}</div>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                {p.env_var_name && (
                  <code className="text-[10px] font-mono bg-terminal-elevated px-2 py-1 rounded text-slate-300">
                    {p.env_var_name}
                  </code>
                )}
                <span className={`px-2.5 py-1 rounded font-mono text-[10px] font-semibold ${
                  p.status === "READY"
                    ? "bg-emerald-500/20 text-emerald-300"
                    : "bg-amber-500/20 text-amber-300"
                }`}>
                  {p.status}
                </span>
              </div>
            </div>
          ))}
        </div>
      </SectionCard>
    </div>
  );
}
