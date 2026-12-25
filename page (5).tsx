"use client";

import React from "react";
import { CategoryTag, SectionCard } from "@/components/common/TerminalUI";

export default function BacktestingPage() {
  const windows = ["5m", "15m", "30m", "1h", "4h", "1d", "1-5d"];
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl md:text-2xl font-bold text-white">
          Historical Research & Event-Study Backtesting Lab
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Point-in-time ALFRED vintage filtering and strict look-ahead bias prevention across 7 post-release windows.
        </p>
      </div>

      <SectionCard
        title="Supported Event-Study Windows & Metrics"
        subtitle="POST /api/v1/backtesting/event-study evaluates historical OHLCV bars around official UTC release timestamps"
        badge={<CategoryTag kind="FACT" />}
      >
        <div className="flex flex-wrap gap-2 mb-4">
          {windows.map((w) => (
            <span key={w} className="px-2.5 py-1 rounded font-mono text-xs bg-terminal-bg border border-terminal-border text-terminal-accent">
              +{w}
            </span>
          ))}
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
          <div className="p-3 rounded bg-terminal-bg border border-terminal-border">
            <div className="font-semibold text-white">Return & Volatility Metrics</div>
            <p className="text-slate-400 mt-1">Absolute return, percentage return, realized volatility, Maximum Favourable Excursion (MFE), and Maximum Adverse Excursion (MAE).</p>
          </div>
          <div className="p-3 rounded bg-terminal-bg border border-terminal-border">
            <div className="font-semibold text-white">Zero Look-Ahead Guarantee</div>
            <p className="text-slate-400 mt-1">Baseline price is anchored strictly at or before T0; ALFRED vintage filter drops any economic revision published after decision cutoff.</p>
          </div>
          <div className="p-3 rounded bg-terminal-bg border border-terminal-border">
            <div className="font-semibold text-white">Documented Limitations</div>
            <p className="text-slate-400 mt-1">OHLCV event studies do not simulate news-second spread widening, broker slippage, or weekend liquidity gaps.</p>
          </div>
        </div>
      </SectionCard>
    </div>
  );
}
