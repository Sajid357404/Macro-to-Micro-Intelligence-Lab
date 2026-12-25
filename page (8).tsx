"use client";

import React, { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";
import { CategoryTag, SectionCard, SetupStateBanner } from "@/components/common/TerminalUI";

interface Disclosure {
  market_type: string;
  centralized_order_book: boolean;
  disclosure: string;
}

export default function MicrostructurePage() {
  const [disclosures, setDisclosures] = useState<Record<string, Disclosure>>({});

  useEffect(() => {
    apiRequest<{ disclosures: Record<string, Disclosure> }>("/microstructure/disclosures")
      .then((res) => setDisclosures(res.disclosures))
      .catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl md:text-2xl font-bold text-white">
          Microstructure & Order Flow Terminal
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          VWAP, Volume Profile (POC / VAH / VAL), Volume Delta, CVD, and Absorption analytics — with strict OTC Spot vs Exchange Futures separation.
        </p>
      </div>

      <SetupStateBanner
        title="Licensed Exchange Order-Flow Feed Required for Live Depth"
        detail="Live COMEX GC (Gold Futures) and CME NQ (E-mini Nasdaq-100) Level-1/Level-2 order-book depth requires a commercial exchange data license (e.g. CME / Rithmic / Databento). This platform never misrepresents broker OTC tick volume as exchange depth. Use POST /api/v1/microstructure/analyze with exported historical OHLCV or bid/ask bar JSON to run full Volume Profile and CVD calculations."
        envVar="CME_API_KEY"
      />

      <SectionCard
        title="Market Structure Integrity Disclosures (OTC Spot vs Exchange Futures)"
        subtitle="Always verify contract expiry, rollover dates, and spot-futures basis before mapping levels"
        badge={<CategoryTag kind="FACT" />}
      >
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
          {Object.entries(disclosures).map(([sym, d]) => (
            <div key={sym} className="p-4 rounded bg-terminal-bg border border-terminal-border space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-mono font-bold text-sm text-white">{sym}</span>
                <span className="font-mono text-[10px] px-2 py-0.5 rounded bg-terminal-elevated text-terminal-accent">
                  {d.market_type} • {d.centralized_order_book ? "Centralized Exchange" : "No Central Book"}
                </span>
              </div>
              <p className="text-slate-300 leading-relaxed">{d.disclosure}</p>
            </div>
          ))}
        </div>
      </SectionCard>
    </div>
  );
}
