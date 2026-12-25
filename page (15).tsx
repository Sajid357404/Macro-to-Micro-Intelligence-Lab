"use client";

import React, { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";
import { CategoryTag, SectionCard } from "@/components/common/TerminalUI";

interface PositioningResponse {
  instrument: string;
  cftc_contract_code: string;
  cot_frequency_disclosure: string;
  cot_data: Record<string, unknown>;
  derivatives_availability: Record<string, string>;
}

export default function PositioningPage() {
  const [instrument, setInstrument] = useState<"XAUUSD" | "NAS100">("XAUUSD");
  const [data, setData] = useState<PositioningResponse | null>(null);
  const [loadingLive, setLoadingLive] = useState(false);

  const fetchPositioning = (inst: string, live = false) => {
    setLoadingLive(live);
    apiRequest<PositioningResponse>(`/positioning/cot/${inst}?fetch_live=${live}`)
      .then(setData)
      .finally(() => setLoadingLive(false));
  };

  useEffect(() => {
    fetchPositioning(instrument, false);
  }, [instrument]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl md:text-2xl font-bold text-white">
            Positioning & Derivatives Intelligence
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Official CFTC Commitment of Traders (COT) public API integration with honest availability boundaries for paid options data.
          </p>
        </div>
        <div className="flex gap-2">
          {(["XAUUSD", "NAS100"] as const).map((sym) => (
            <button
              key={sym}
              onClick={() => setInstrument(sym)}
              className={`px-3 py-1.5 rounded text-xs font-mono border ${
                instrument === sym
                  ? "bg-terminal-accent/20 border-terminal-accent text-terminal-accent"
                  : "bg-terminal-surface border-terminal-border text-slate-300"
              }`}
            >
              {sym}
            </button>
          ))}
          <button
            onClick={() => fetchPositioning(instrument, true)}
            disabled={loadingLive}
            className="px-3 py-1.5 rounded bg-terminal-accent text-slate-950 font-semibold text-xs"
          >
            {loadingLive ? "Querying CFTC..." : "Fetch Live CFTC COT"}
          </button>
        </div>
      </div>

      {data && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <SectionCard
            title={`CFTC Commitment of Traders (${data.instrument})`}
            subtitle={`Contract code: ${data.cftc_contract_code} • ${data.cot_frequency_disclosure}`}
            badge={<CategoryTag kind="DELAYED" />}
          >
            <pre className="text-[11px] font-mono bg-terminal-bg border border-terminal-border p-3 rounded overflow-x-auto max-h-80 text-slate-300">
              {JSON.stringify(data.cot_data, null, 2)}
            </pre>
          </SectionCard>

          <SectionCard
            title="Derivatives & Dealer Positioning Data Availability"
            subtitle="We never fabricate dealer gamma exposure or institutional options flows"
            badge={<CategoryTag kind="FACT" />}
          >
            <div className="space-y-2.5 text-xs">
              {Object.entries(data.derivatives_availability).map(([k, v]) => (
                <div key={k} className="p-3 rounded bg-terminal-bg border border-terminal-border">
                  <div className="font-mono text-slate-200 uppercase text-[11px]">{k.replace(/_/g, " ")}</div>
                  <div className="text-slate-400 mt-0.5">{v}</div>
                </div>
              ))}
            </div>
          </SectionCard>
        </div>
      )}
    </div>
  );
}
