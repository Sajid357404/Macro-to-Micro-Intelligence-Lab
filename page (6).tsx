"use client";

import React, { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";
import { JournalEntry } from "@/types";
import { CategoryTag, ProbabilityBar, SectionCard } from "@/components/common/TerminalUI";

export default function JournalPage() {
  const [entries, setEntries] = useState<JournalEntry[]>([]);
  const [filterInstrument, setFilterInstrument] = useState("");
  const [search, setSearch] = useState("");

  const [instrument, setInstrument] = useState("XAUUSD");
  const [marketConditions, setMarketConditions] = useState("");
  const [macroThesis, setMacroThesis] = useState("");
  const [microThesis, setMicroThesis] = useState("");
  const [expectedScenario, setExpectedScenario] = useState("");
  const [bullish, setBullish] = useState(40);
  const [bearish, setBearish] = useState(35);
  const [neutral, setNeutral] = useState(25);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  const loadEntries = () => {
    const params = new URLSearchParams();
    if (filterInstrument) params.set("instrument", filterInstrument);
    if (search) params.set("search", search);
    const qs = params.toString() ? `?${params.toString()}` : "";
    apiRequest<{ entries: JournalEntry[] }>(`/journal/entries${qs}`)
      .then((res) => setEntries(res.entries))
      .catch(() => {});
  };

  useEffect(() => {
    loadEntries();
  }, [filterInstrument, search]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setStatusMsg(null);
    try {
      await apiRequest("/journal/entries", {
        method: "POST",
        body: JSON.stringify({
          instrument,
          market_conditions: marketConditions,
          macro_thesis: macroThesis,
          microstructure_thesis: microThesis || null,
          expected_scenario: expectedScenario,
          user_probabilities: { Bullish: bullish, Bearish: bearish, "Neutral/Mixed": neutral },
        }),
      });
      setMarketConditions("");
      setMacroThesis("");
      setMicroThesis("");
      setExpectedScenario("");
      setStatusMsg("Research journal entry saved.");
      loadEntries();
    } catch (err: unknown) {
      setStatusMsg(err instanceof Error ? err.message : "Failed to save entry");
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl md:text-2xl font-bold text-white">
          Personal Research Journal
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Document macro &amp; microstructure theses, directional probabilities (must total 100%), and post-event lessons. Opinions are never turned into automated trades.
        </p>
      </div>

      <SectionCard title="New Research Entry" badge={<CategoryTag kind="FACT" />}>
        <form onSubmit={handleSubmit} className="space-y-3 text-xs">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-400 mb-1">Instrument</label>
              <select value={instrument} onChange={(e) => setInstrument(e.target.value)} className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-2 text-white font-mono">
                <option value="XAUUSD">XAUUSD</option>
                <option value="NAS100">NAS100</option>
              </select>
            </div>
            <div>
              <label className="block text-slate-400 mb-1">Market Conditions</label>
              <input required value={marketConditions} onChange={(e) => setMarketConditions(e.target.value)} placeholder="e.g., Pre-CPI range compression, US10Y at session high" className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-2 text-white" />
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-400 mb-1">Macro Thesis</label>
              <textarea required rows={2} value={macroThesis} onChange={(e) => setMacroThesis(e.target.value)} className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-2 text-white" />
            </div>
            <div>
              <label className="block text-slate-400 mb-1">Microstructure Thesis (Optional)</label>
              <textarea rows={2} value={microThesis} onChange={(e) => setMicroThesis(e.target.value)} className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-2 text-white" />
            </div>
          </div>

          <div>
            <label className="block text-slate-400 mb-1">Expected Scenario &amp; Invalidation</label>
            <input required value={expectedScenario} onChange={(e) => setExpectedScenario(e.target.value)} className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-2 text-white" />
          </div>

          <div className="grid grid-cols-3 gap-3 font-mono">
            <div>
              <label className="block text-emerald-300 mb-1">Bullish %</label>
              <input type="number" min={0} max={100} value={bullish} onChange={(e) => setBullish(Number(e.target.value))} className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-1.5 text-white" />
            </div>
            <div>
              <label className="block text-rose-300 mb-1">Bearish %</label>
              <input type="number" min={0} max={100} value={bearish} onChange={(e) => setBearish(Number(e.target.value))} className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-1.5 text-white" />
            </div>
            <div>
              <label className="block text-slate-300 mb-1">Neutral %</label>
              <input type="number" min={0} max={100} value={neutral} onChange={(e) => setNeutral(Number(e.target.value))} className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-1.5 text-white" />
            </div>
          </div>

          {statusMsg && <div className="font-mono text-sky-300">{statusMsg}</div>}
          <button type="submit" className="px-4 py-2 rounded bg-terminal-accent text-slate-950 font-semibold">
            Save Research Entry
          </button>
        </form>
      </SectionCard>

      <SectionCard title="Historical Research Log">
        <div className="flex flex-wrap gap-2 mb-4 text-xs">
          <select value={filterInstrument} onChange={(e) => setFilterInstrument(e.target.value)} className="bg-terminal-bg border border-terminal-border rounded px-3 py-1.5 text-white font-mono">
            <option value="">All Instruments</option>
            <option value="XAUUSD">XAUUSD</option>
            <option value="NAS100">NAS100</option>
          </select>
          <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search thesis or lessons..." className="flex-1 min-w-[200px] bg-terminal-bg border border-terminal-border rounded px-3 py-1.5 text-white" />
        </div>

        {entries.length === 0 ? (
          <p className="text-xs text-slate-400">No journal entries yet.</p>
        ) : (
          <div className="space-y-3">
            {entries.map((e) => (
              <div key={e.id} className="p-4 rounded bg-terminal-bg border border-terminal-border space-y-2 text-xs">
                <div className="flex items-center justify-between font-mono">
                  <span className="font-bold text-terminal-accent">{e.instrument}</span>
                  <span className="text-slate-400">{e.entry_date.local}</span>
                </div>
                <div className="text-slate-200"><strong>Conditions:</strong> {e.market_conditions}</div>
                <div className="text-slate-300"><strong>Macro Thesis:</strong> {e.macro_thesis}</div>
                <div className="text-slate-300"><strong>Expected Scenario:</strong> {e.expected_scenario}</div>
                <ProbabilityBar distribution={e.user_probabilities} />
              </div>
            ))}
          </div>
        )}
      </SectionCard>
    </div>
  );
}
