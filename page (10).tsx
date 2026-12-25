"use client";

import React, { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";
import { MacroIndicator } from "@/types";
import {
  CategoryTag,
  SectionCard,
  SetupStateBanner,
} from "@/components/common/TerminalUI";

const CATEGORIES = [
  { id: "", label: "All Pillars" },
  { id: "monetary_policy", label: "Monetary Policy" },
  { id: "inflation", label: "Inflation" },
  { id: "employment", label: "Employment" },
  { id: "growth", label: "Economic Growth" },
  { id: "financial_conditions", label: "Financial Conditions" },
];

export default function MacroTerminalPage() {
  const [category, setCategory] = useState("");
  const [indicators, setIndicators] = useState<MacroIndicator[]>([]);
  const [syncMessage, setSyncMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadIndicators = (cat: string) => {
    const qs = cat ? `?category=${cat}` : "";
    apiRequest<{ indicators: MacroIndicator[] }>(`/macro/indicators${qs}`)
      .then((res) => setIndicators(res.indicators))
      .catch((e) => setError(e.message));
  };

  useEffect(() => {
    loadIndicators(category);
  }, [category]);

  const handleSyncFred = async (seriesId: string) => {
    setSyncMessage(`Syncing ${seriesId} from FRED...`);
    try {
      const res = await apiRequest<Record<string, unknown>>(
        `/macro/sync/fred/${seriesId}`,
        { method: "POST" }
      );
      setSyncMessage(
        res.status === "OK"
          ? `Synced ${seriesId}: inserted ${res.inserted_observations} vintage observations.`
          : String(res.setup_instructions || res.error_message || res.status)
      );
      loadIndicators(category);
    } catch (e: unknown) {
      setSyncMessage(e instanceof Error ? e.message : "Sync failed");
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl md:text-2xl font-bold text-white">
          Macro Intelligence Terminal
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Every indicator includes beginner-friendly interpretation plus monetary policy, XAUUSD, and NAS100 transmission.
        </p>
      </div>

      <div className="flex flex-wrap gap-2">
        {CATEGORIES.map((c) => (
          <button
            key={c.id}
            onClick={() => setCategory(c.id)}
            className={`px-3 py-1.5 rounded text-xs font-medium border transition-colors ${
              category === c.id
                ? "bg-terminal-accent/20 border-terminal-accent text-terminal-accent"
                : "bg-terminal-surface border-terminal-border text-slate-300 hover:text-white"
            }`}
          >
            {c.label}
          </button>
        ))}
      </div>

      {syncMessage && (
        <div className="p-3 rounded border border-sky-500/40 bg-sky-950/30 text-xs font-mono text-sky-200">
          {syncMessage}
        </div>
      )}

      {error && (
        <SetupStateBanner title="Macro API Error" detail={error} />
      )}

      <div className="grid grid-cols-1 gap-4">
        {indicators.map((ind) => (
          <SectionCard
            key={ind.series_id}
            title={`${ind.name} (${ind.series_id})`}
            subtitle={`${ind.source_name} • Frequency: ${ind.frequency} • Unit: ${ind.unit}`}
            badge={
              <div className="flex items-center gap-2">
                <CategoryTag
                  kind={ind.status === "OK" ? "FACT" : "SETUP_REQUIRED"}
                />
                <button
                  onClick={() => handleSyncFred(ind.series_id)}
                  className="px-2.5 py-1 rounded text-[11px] font-mono bg-terminal-elevated border border-terminal-border hover:border-terminal-accent text-slate-200"
                >
                  Sync FRED
                </button>
              </div>
            }
          >
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-4 text-xs font-mono tabular-nums">
              <div className="p-2.5 rounded bg-terminal-bg border border-terminal-border">
                <div className="text-slate-400 text-[10px]">CURRENT</div>
                <div className="text-white font-semibold mt-0.5">
                  {ind.current_value !== null ? `${ind.current_value} ${ind.unit}` : "Not synced"}
                </div>
              </div>
              <div className="p-2.5 rounded bg-terminal-bg border border-terminal-border">
                <div className="text-slate-400 text-[10px]">PREVIOUS</div>
                <div className="text-slate-200 mt-0.5">
                  {ind.previous_value !== null ? `${ind.previous_value} ${ind.unit}` : "—"}
                </div>
              </div>
              <div className="p-2.5 rounded bg-terminal-bg border border-terminal-border">
                <div className="text-slate-400 text-[10px]">TREND</div>
                <div className="text-terminal-accent mt-0.5">{ind.trend}</div>
              </div>
              <div className="p-2.5 rounded bg-terminal-bg border border-terminal-border">
                <div className="text-slate-400 text-[10px]">PUBLISHED (BDT)</div>
                <div className="text-slate-300 mt-0.5 truncate">
                  {ind.publication_timestamp?.local || "Awaiting sync"}
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
              <div className="p-3 rounded bg-terminal-bg/70 border border-terminal-border/70">
                <div className="font-semibold text-purple-300 mb-1">
                  Beginner-Friendly Explanation
                </div>
                <p className="text-slate-300 leading-relaxed">
                  {ind.beginner_explanation}
                </p>
              </div>
              <div className="p-3 rounded bg-terminal-bg/70 border border-terminal-border/70 space-y-1.5">
                <div>
                  <span className="font-semibold text-sky-300">Fed Policy: </span>
                  <span className="text-slate-300">{ind.monetary_policy_effect}</span>
                </div>
                <div>
                  <span className="font-semibold text-yellow-300">XAUUSD: </span>
                  <span className="text-slate-300">{ind.gold_effect}</span>
                </div>
                <div>
                  <span className="font-semibold text-blue-300">NAS100: </span>
                  <span className="text-slate-300">{ind.nas100_effect}</span>
                </div>
              </div>
            </div>
          </SectionCard>
        ))}
      </div>
    </div>
  );
}
