"use client";

import React, { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";
import { CategoryTag, SectionCard } from "@/components/common/TerminalUI";

interface Relationship {
  pair: [string, string];
  historical_tendency: string;
  mechanism: string;
  divergence_explanation: string;
}

export default function CrossMarketPage() {
  const [relationships, setRelationships] = useState<Relationship[]>([]);

  useEffect(() => {
    apiRequest<{ relationships: Relationship[] }>("/cross-market/relationships")
      .then((res) => setRelationships(res.relationships))
      .catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl md:text-2xl font-bold text-white">
          Cross-Market Intelligence Engine
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Synchronized UTC rolling correlations, relative strength, and divergence analysis connecting Gold, USD, Real Yields, NAS100, S&amp;P 500, and VIX.
        </p>
      </div>

      <SectionCard
        title="Core Intermarket Relationships & Divergence Diagnostics"
        subtitle="Correlation measures co-movement over a synchronized window — never interpret correlation as causation."
        badge={<CategoryTag kind="EXPLANATION" />}
      >
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
          {relationships.map((r) => (
            <div key={r.pair.join("-")} className="p-4 rounded bg-terminal-bg border border-terminal-border space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-mono font-bold text-terminal-accent">
                  {r.pair[0]} vs {r.pair[1]}
                </span>
                <span className="text-[11px] font-mono text-slate-300">
                  {r.historical_tendency}
                </span>
              </div>
              <p className="text-slate-300">
                <strong className="text-white">Mechanism:</strong> {r.mechanism}
              </p>
              <p className="text-amber-200/90">
                <strong className="text-amber-300">Why they can diverge:</strong> {r.divergence_explanation}
              </p>
            </div>
          ))}
        </div>
      </SectionCard>
    </div>
  );
}
