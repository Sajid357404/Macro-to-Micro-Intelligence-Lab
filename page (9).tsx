"use client";

import React, { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";
import { CategoryTag, SectionCard, SetupStateBanner } from "@/components/common/TerminalUI";

interface TerminalPayload {
  instrument: string;
  market_structure: { market_type: string; centralized_order_book: boolean; disclosure: string };
  quote: { status: string; data: Record<string, unknown> | null; setup_instructions?: string };
  core_macro_drivers: string[];
  related_futures_contract: string;
}

export default function Nas100TerminalPage() {
  const [data, setData] = useState<TerminalPayload | null>(null);

  useEffect(() => {
    apiRequest<TerminalPayload>("/instruments/NAS100/terminal").then(setData).catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl md:text-2xl font-bold text-blue-300">
          NAS100 — Nasdaq-100 Intelligence Terminal
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Dedicated duration, real-yield, liquidity, and CME NQ futures research terminal for Nasdaq-100.
        </p>
      </div>

      {data && (
        <>
          <SectionCard
            title="Index Reference Quote & Provenance"
            subtitle={`Related exchange contract: ${data.related_futures_contract}`}
            badge={<CategoryTag kind={data.quote.status === "OK" ? "DELAYED" : "SETUP_REQUIRED"} />}
          >
            {data.quote.status === "OK" && data.quote.data ? (
              <div className="font-mono text-2xl text-blue-300 tabular-nums">
                {String(data.quote.data.price)}
              </div>
            ) : (
              <SetupStateBanner
                title="Live NAS100 Feed Not Configured"
                detail={data.quote.setup_instructions || "Configure TWELVE_DATA_API_KEY in backend .env to retrieve reference NAS100 index quotes."}
                envVar="TWELVE_DATA_API_KEY"
              />
            )}
            <p className="text-xs text-slate-400 mt-3 leading-relaxed">
              <strong className="text-slate-200">Market Structure Disclosure:</strong> {data.market_structure.disclosure}
            </p>
          </SectionCard>

          <SectionCard title="Primary NAS100 Macro Transmission Drivers" badge={<CategoryTag kind="EXPLANATION" />}>
            <ul className="grid grid-cols-1 md:grid-cols-2 gap-2.5 text-xs">
              {data.core_macro_drivers.map((d) => (
                <li key={d} className="p-3 rounded bg-terminal-bg border border-terminal-border text-slate-200">
                  {d}
                </li>
              ))}
            </ul>
          </SectionCard>
        </>
      )}
    </div>
  );
}
