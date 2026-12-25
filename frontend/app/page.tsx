"use client";

import React, { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";
import { CalendarRelease, MarketCard } from "@/types";
import {
  CategoryTag,
  SectionCard,
  SetupStateBanner,
} from "@/components/common/TerminalUI";

interface DashboardResponse {
  as_of: { utc: string; local: string; timezone: string };
  markets: MarketCard[];
  macro_regime: { status: string; regime: string; summary?: string; explanation?: string };
  upcoming_calendar: CalendarRelease[];
  recent_news: Array<{
    id: number;
    title: string;
    source_name: string;
    url: string;
    published_at: { local: string; utc: string };
    category: string;
  }>;
  active_forecasts_count: number;
}

export default function DashboardPage() {
  const [data, setData] = useState<DashboardResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiRequest<DashboardResponse>("/dashboard/overview")
      .then(setData)
      .catch((e) => setError(e.message));
  }, []);

  if (error) {
    return (
      <SetupStateBanner
        title="Backend API Unreachable"
        detail={`Could not reach the FastAPI backend (${error}). Start the backend server with uvicorn app.main:app --reload or via docker-compose up.`}
      />
    );
  }

  if (!data) {
    return (
      <div className="text-xs font-mono text-slate-400 animate-pulse">
        Loading Market Intelligence Dashboard (Asia/Dhaka)...
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-xl md:text-2xl font-bold text-white tracking-tight">
            Market Intelligence Dashboard
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Verified macro regime, cross-asset status, and upcoming catalysts. No fabricated quotes.
          </p>
        </div>
        <div className="text-[11px] font-mono text-slate-400 tabular-nums">
          As of {data.as_of.local} ({data.as_of.timezone})
        </div>
      </div>

      {/* Macro Regime Banner */}
      <SectionCard
        title="Current Macroeconomic Regime"
        subtitle="Derived strictly from synced FRED & US Treasury observations"
        badge={
          <CategoryTag
            kind={data.macro_regime.status === "OK" ? "FACT" : "SETUP_REQUIRED"}
          />
        }
      >
        {data.macro_regime.status === "OK" ? (
          <div className="space-y-1">
            <div className="text-lg font-semibold text-terminal-accent">
              {data.macro_regime.regime}
            </div>
            <p className="text-xs text-slate-300">{data.macro_regime.summary}</p>
          </div>
        ) : (
          <SetupStateBanner
            title={data.macro_regime.regime}
            detail={
              data.macro_regime.explanation ||
              "Configure FRED_API_KEY in backend .env and sync DGS2, DGS10, and DFII10 from the Macro Terminal."
            }
            envVar="FRED_API_KEY"
          />
        )}
      </SectionCard>

      {/* Monitored Markets Grid */}
      <SectionCard
        title="Watched Instruments & Benchmarks"
        subtitle="Explicit OTC Spot vs Exchange Futures vs Index labeling; delayed data is never marked live"
        badge={<CategoryTag kind="DELAYED" />}
      >
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
          {data.markets.map((m) => (
            <div
              key={m.symbol}
              className="rounded border border-terminal-border bg-terminal-bg p-3 flex flex-col justify-between gap-2"
            >
              <div className="flex items-center justify-between">
                <span className="font-mono text-sm font-bold text-white">
                  {m.symbol}
                </span>
                <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-terminal-elevated text-slate-300">
                  {m.market_type}
                </span>
              </div>
              <div className="text-[11px] text-slate-400 truncate">{m.name}</div>
              {m.latest_value !== null ? (
                <div className="font-mono text-lg font-semibold text-emerald-300 tabular-nums">
                  {m.latest_value} {m.unit || ""}
                </div>
              ) : (
                <div className="text-[11px] font-mono text-amber-300">
                  Setup required ({m.requires})
                </div>
              )}
              <div className="text-[10px] text-slate-500 truncate">
                Source: {m.source}
              </div>
            </div>
          ))}
        </div>
      </SectionCard>

      {/* Upcoming Calendar & Official News */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <SectionCard
          title="Upcoming & Recent Economic Releases"
          subtitle="Displayed in Asia/Dhaka (BDT)"
        >
          {data.upcoming_calendar.length === 0 ? (
            <p className="text-xs text-slate-400">
              No releases logged yet. Add or sync official BLS/BEA/FOMC events in the Economic Calendar module.
            </p>
          ) : (
            <div className="space-y-2">
              {data.upcoming_calendar.map((rel, i) => (
                <div
                  key={`${rel.event}-${i}`}
                  className="flex items-center justify-between gap-2 p-2.5 rounded bg-terminal-bg border border-terminal-border text-xs"
                >
                  <div>
                    <div className="font-semibold text-white">{rel.event}</div>
                    <div className="text-[11px] text-slate-400 font-mono">
                      {rel.scheduled_time.local} • {rel.institution}
                    </div>
                  </div>
                  <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-amber-500/20 text-amber-300">
                    {rel.importance}
                  </span>
                </div>
              ))}
            </div>
          )}
        </SectionCard>

        <SectionCard
          title="Official Institutional News Feed"
          subtitle="Federal Reserve, BLS & Government releases with publication timestamps"
        >
          {data.recent_news.length === 0 ? (
            <p className="text-xs text-slate-400">
              No articles synced yet. Open Calendar & News Terminal and click &quot;Sync Official RSS&quot;.
            </p>
          ) : (
            <div className="space-y-2">
              {data.recent_news.map((n) => (
                <a
                  key={n.id}
                  href={n.url}
                  target="_blank"
                  rel="noreferrer"
                  className="block p-2.5 rounded bg-terminal-bg border border-terminal-border hover:border-terminal-accent transition-colors"
                >
                  <div className="text-xs font-medium text-slate-100">
                    {n.title}
                  </div>
                  <div className="text-[11px] text-slate-400 font-mono mt-1">
                    {n.source_name} • Published {n.published_at.local}
                  </div>
                </a>
              ))}
            </div>
          )}
        </SectionCard>
      </div>
    </div>
  );
}
