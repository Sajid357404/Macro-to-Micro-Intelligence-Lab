"use client";

import React, { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";
import { CategoryTag, SectionCard } from "@/components/common/TerminalUI";

interface PerfPayload {
  total_resolved_forecasts: number;
  model_maturity_label: string;
  evaluation: {
    status: string;
    sample_size: number;
    model_brier_score: number | null;
    baseline_brier_score: number | null;
    model_log_loss: number | null;
    skill_score_vs_baseline: number | null;
    directional_accuracy_pct?: number | null;
  };
}

export default function PerformancePage() {
  const [data, setData] = useState<PerfPayload | null>(null);

  useEffect(() => {
    apiRequest<PerfPayload>("/performance/calibration").then(setData).catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl md:text-2xl font-bold text-white">
          Forecast Accuracy &amp; Model Performance
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Strict chronological walk-forward Brier score, Log Loss, and empirical climatology baseline comparison on immutable forecast history.
        </p>
      </div>

      {data && (
        <SectionCard
          title="Out-of-Sample Calibration Summary"
          subtitle={`Maturity classification: ${data.model_maturity_label}`}
          badge={<CategoryTag kind="EXPERIMENTAL" />}
        >
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 font-mono text-xs tabular-nums">
            <div className="p-3 rounded bg-terminal-bg border border-terminal-border">
              <div className="text-slate-400 text-[10px]">RESOLVED FORECASTS</div>
              <div className="text-lg font-bold text-white mt-1">{data.total_resolved_forecasts}</div>
            </div>
            <div className="p-3 rounded bg-terminal-bg border border-terminal-border">
              <div className="text-slate-400 text-[10px]">MODEL BRIER SCORE</div>
              <div className="text-lg font-bold text-terminal-accent mt-1">
                {data.evaluation.model_brier_score ?? "Needs >= 6"}
              </div>
            </div>
            <div className="p-3 rounded bg-terminal-bg border border-terminal-border">
              <div className="text-slate-400 text-[10px]">BASELINE BRIER</div>
              <div className="text-lg font-bold text-slate-300 mt-1">
                {data.evaluation.baseline_brier_score ?? "—"}
              </div>
            </div>
            <div className="p-3 rounded bg-terminal-bg border border-terminal-border">
              <div className="text-slate-400 text-[10px]">LOG LOSS</div>
              <div className="text-lg font-bold text-slate-200 mt-1">
                {data.evaluation.model_log_loss ?? "—"}
              </div>
            </div>
          </div>
        </SectionCard>
      )}
    </div>
  );
}
