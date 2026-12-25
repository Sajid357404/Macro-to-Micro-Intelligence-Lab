"use client";

import React, { useState } from "react";
import { apiRequest } from "@/lib/api";
import {
  CategoryTag,
  ProbabilityBar,
  SectionCard,
} from "@/components/common/TerminalUI";

interface ForecastResult {
  status: string;
  model_status: string;
  event_name: string;
  reason?: string;
  disclaimer?: string;
  event_outcome_model?: { distribution: Record<string, number> };
  gold_reaction_model?: { distribution: Record<string, number>; drivers_evaluated: string[]; note: string };
  nas100_reaction_model?: { distribution: Record<string, number>; drivers_evaluated: string[]; note: string };
  scenarios?: Array<{
    scenario_type: string;
    economic_outcome: string;
    expected_usd_response: string;
    expected_yield_response: string;
    expected_gold_response: string;
    expected_nas100_response: string;
    invalidation_conditions: string[];
  }>;
  persisted_versions?: Array<{ forecast_uid: string; instrument: string; version_number: number }>;
}

export default function ForecastingPage() {
  const [eventName, setEventName] = useState("US Core CPI Monthly Release");
  const [eventType, setEventType] = useState("CPI");
  const [consensus, setConsensus] = useState("0.3% MoM consensus");
  const [supportingText, setSupportingText] = useState(
    "Cleveland Fed Inflation Nowcast near consensus\nPrior BLS services inflation remained elevated"
  );
  const [contradictoryText, setContradictoryText] = useState(
    "Market rent indexes show gradual shelter cooling"
  );
  const [realYieldPressure, setRealYieldPressure] = useState(0.2);
  const [usdPressure, setUsdPressure] = useState(0.1);
  const [safeHavenRisk, setSafeHavenRisk] = useState(0.3);
  const [vixStress, setVixStress] = useState(0.1);
  const [result, setResult] = useState<ForecastResult | null>(null);
  const [loading, setLoading] = useState(false);

  const runForecast = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await apiRequest<ForecastResult>("/forecasting/generate", {
        method: "POST",
        body: JSON.stringify({
          event_name: eventName,
          event_type: eventType,
          consensus_summary: consensus,
          supporting_evidence: supportingText.split("\n").filter((s) => s.trim()),
          contradictory_evidence: contradictoryText.split("\n").filter((s) => s.trim()),
          source_urls: ["https://www.bls.gov/cpi/", "https://www.clevelandfed.org/indicators-and-data/inflation-nowcasting"],
          real_yield_pressure: realYieldPressure,
          usd_pressure: usdPressure,
          safe_haven_geopolitical_risk: safeHavenRisk,
          vix_risk_stress: vixStress,
          persist: true,
        }),
      });
      setResult(res);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl md:text-2xl font-bold text-white">
          News Probability Forecasting Engine
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Separate Bayesian probability models for Event Outcome, XAUUSD, and NAS100. Every distribution sums to 100.00% and is saved immutably.
        </p>
      </div>

      <SectionCard
        title="Configure Event Evidence & Macro Factor Inputs"
        subtitle="Requires at least 2 verified evidence items; otherwise the engine refuses to fabricate probabilities."
        badge={<CategoryTag kind="EXPERIMENTAL" />}
      >
        <form onSubmit={runForecast} className="space-y-4 text-xs">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <div>
              <label className="block text-slate-400 mb-1">Event Name</label>
              <input
                value={eventName}
                onChange={(e) => setEventName(e.target.value)}
                className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-2 text-white"
              />
            </div>
            <div>
              <label className="block text-slate-400 mb-1">Event Type</label>
              <select
                value={eventType}
                onChange={(e) => setEventType(e.target.value)}
                className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-2 text-white"
              >
                <option value="CPI">CPI</option>
                <option value="FOMC">FOMC</option>
                <option value="NFP">NFP</option>
                <option value="PCE">PCE</option>
                <option value="GDP">GDP</option>
              </select>
            </div>
            <div>
              <label className="block text-slate-400 mb-1">Consensus Summary</label>
              <input
                value={consensus}
                onChange={(e) => setConsensus(e.target.value)}
                className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-2 text-white"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-400 mb-1">
                Supporting Evidence (1 per line, min 2 required)
              </label>
              <textarea
                rows={3}
                value={supportingText}
                onChange={(e) => setSupportingText(e.target.value)}
                className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-2 text-white"
              />
            </div>
            <div>
              <label className="block text-slate-400 mb-1">
                Contradictory Evidence (1 per line)
              </label>
              <textarea
                rows={3}
                value={contradictoryText}
                onChange={(e) => setContradictoryText(e.target.value)}
                className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-2 text-white"
              />
            </div>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 font-mono">
            <div>
              <label className="block text-slate-400 mb-1">Real Yield Bias ({realYieldPressure})</label>
              <input type="range" min="-1" max="1" step="0.1" value={realYieldPressure} onChange={(e) => setRealYieldPressure(parseFloat(e.target.value))} className="w-full" />
            </div>
            <div>
              <label className="block text-slate-400 mb-1">USD Pressure ({usdPressure})</label>
              <input type="range" min="-1" max="1" step="0.1" value={usdPressure} onChange={(e) => setUsdPressure(parseFloat(e.target.value))} className="w-full" />
            </div>
            <div>
              <label className="block text-slate-400 mb-1">Safe-Haven Risk ({safeHavenRisk})</label>
              <input type="range" min="-1" max="1" step="0.1" value={safeHavenRisk} onChange={(e) => setSafeHavenRisk(parseFloat(e.target.value))} className="w-full" />
            </div>
            <div>
              <label className="block text-slate-400 mb-1">VIX Stress ({vixStress})</label>
              <input type="range" min="-1" max="1" step="0.1" value={vixStress} onChange={(e) => setVixStress(parseFloat(e.target.value))} className="w-full" />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="px-4 py-2 rounded bg-terminal-accent text-slate-950 font-semibold hover:bg-sky-300"
          >
            {loading ? "Computing Bayesian Models..." : "Run Probability Forecast & Save Immutable Version"}
          </button>
        </form>
      </SectionCard>

      {result && result.status === "INSUFFICIENT_EVIDENCE" && (
        <div className="p-4 rounded border border-rose-500/40 bg-rose-950/30 text-xs text-rose-200">
          <strong>Forecast Refused (UNAVAILABLE):</strong> {result.reason}
        </div>
      )}

      {result && result.status === "OK" && (
        <div className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            <SectionCard title="Event Outcome Distribution" badge={<CategoryTag kind="FORECAST" />}>
              {result.event_outcome_model && (
                <ProbabilityBar distribution={result.event_outcome_model.distribution} />
              )}
            </SectionCard>
            <SectionCard title="XAUUSD Reaction Model" badge={<CategoryTag kind="EXPERIMENTAL" />}>
              {result.gold_reaction_model && (
                <div className="space-y-3">
                  <ProbabilityBar distribution={result.gold_reaction_model.distribution} />
                  <p className="text-[11px] text-slate-400">{result.gold_reaction_model.note}</p>
                </div>
              )}
            </SectionCard>
            <SectionCard title="NAS100 Reaction Model" badge={<CategoryTag kind="EXPERIMENTAL" />}>
              {result.nas100_reaction_model && (
                <div className="space-y-3">
                  <ProbabilityBar distribution={result.nas100_reaction_model.distribution} />
                  <p className="text-[11px] text-slate-400">{result.nas100_reaction_model.note}</p>
                </div>
              )}
            </SectionCard>
          </div>

          <SectionCard title="Scenario Simulation Matrix" subtitle="Hypothetical economic scenarios with explicit invalidation rules" badge={<CategoryTag kind="EXPLANATION" />}>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
              {result.scenarios?.map((sc) => (
                <div key={sc.scenario_type} className="p-3.5 rounded bg-terminal-bg border border-terminal-border space-y-1.5">
                  <div className="font-semibold text-terminal-accent">{sc.scenario_type}</div>
                  <p className="text-slate-200">{sc.economic_outcome}</p>
                  <div className="text-slate-400"><strong>USD:</strong> {sc.expected_usd_response}</div>
                  <div className="text-slate-400"><strong>Yields:</strong> {sc.expected_yield_response}</div>
                  <div className="text-yellow-300/90"><strong>Gold:</strong> {sc.expected_gold_response}</div>
                  <div className="text-blue-300/90"><strong>NAS100:</strong> {sc.expected_nas100_response}</div>
                  <div className="text-rose-300/90 pt-1"><strong>Invalidation:</strong> {sc.invalidation_conditions.join(" ")}</div>
                </div>
              ))}
            </div>
          </SectionCard>
        </div>
      )}
    </div>
  );
}
