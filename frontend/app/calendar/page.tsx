"use client";

import React, { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";
import { CalendarRelease } from "@/types";
import { CategoryTag, SectionCard } from "@/components/common/TerminalUI";

interface NewsArticle {
  id: number;
  source_name: string;
  title: string;
  summary: string;
  url: string;
  published_at: { local: string; utc: string };
  category: string;
  asset_tags: string[];
}

export default function CalendarAndNewsPage() {
  const [releases, setReleases] = useState<CalendarRelease[]>([]);
  const [news, setNews] = useState<NewsArticle[]>([]);
  const [importanceFilter, setImportanceFilter] = useState("");
  const [syncing, setSyncing] = useState(false);

  const loadData = (imp: string) => {
    const qs = imp ? `?importance=${imp}` : "";
    apiRequest<{ releases: CalendarRelease[] }>(`/calendar/releases${qs}`)
      .then((r) => setReleases(r.releases))
      .catch(() => {});
    apiRequest<{ articles: NewsArticle[] }>("/news/official")
      .then((n) => setNews(n.articles))
      .catch(() => {});
  };

  useEffect(() => {
    loadData(importanceFilter);
  }, [importanceFilter]);

  const syncOfficialRss = async () => {
    setSyncing(true);
    try {
      const res = await apiRequest<{ articles: NewsArticle[] }>(
        "/news/official?sync=true"
      );
      setNews(res.articles);
    } finally {
      setSyncing(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl md:text-2xl font-bold text-white">
            Economic Calendar & Official News Terminal
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            All event times converted to Asia/Dhaka (BDT). Scheduled release time is strictly separated from publication time.
          </p>
        </div>
        <button
          onClick={syncOfficialRss}
          disabled={syncing}
          className="px-3 py-1.5 rounded bg-terminal-accent text-slate-950 font-semibold text-xs hover:bg-sky-300 disabled:opacity-50"
        >
          {syncing ? "Syncing RSS..." : "Sync Official Fed/BLS RSS"}
        </button>
      </div>

      <div className="flex gap-2">
        {["", "High", "Medium", "Low"].map((imp) => (
          <button
            key={imp}
            onClick={() => setImportanceFilter(imp)}
            className={`px-3 py-1 rounded text-xs font-mono border ${
              importanceFilter === imp
                ? "bg-terminal-accent/20 border-terminal-accent text-terminal-accent"
                : "bg-terminal-surface border-terminal-border text-slate-300"
            }`}
          >
            {imp || "All Importance"}
          </button>
        ))}
      </div>

      <SectionCard
        title="Economic Release Schedule"
        subtitle="Documented importance methodology based on historical 30-min US2Y / XAUUSD / NAS100 impact"
        badge={<CategoryTag kind="FACT" />}
      >
        {releases.length === 0 ? (
          <p className="text-xs text-slate-400">
            No calendar releases stored yet. Use POST /api/v1/calendar/releases or a licensed economic calendar connector to populate upcoming BLS/BEA/FOMC dates.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono tabular-nums">
              <thead className="text-[10px] uppercase text-slate-400 border-b border-terminal-border">
                <tr>
                  <th className="py-2 pr-3">Scheduled (BDT)</th>
                  <th className="py-2 pr-3">Event</th>
                  <th className="py-2 pr-3">Imp</th>
                  <th className="py-2 pr-3">Prev / Rev</th>
                  <th className="py-2 pr-3">Consensus</th>
                  <th className="py-2 pr-3">Actual</th>
                  <th className="py-2 pr-3">Status</th>
                  <th className="py-2">Published (BDT)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-terminal-border/60">
                {releases.map((r, i) => (
                  <tr key={`${r.event}-${i}`}>
                    <td className="py-2.5 pr-3 text-slate-300">{r.scheduled_time.local}</td>
                    <td className="py-2.5 pr-3 font-sans font-medium text-white">
                      {r.event}
                      <div className="text-[10px] text-slate-400">
                        {r.country} • {r.institution}
                      </div>
                    </td>
                    <td className="py-2.5 pr-3">{r.importance}</td>
                    <td className="py-2.5 pr-3">
                      {r.previous ?? "—"}
                      {r.has_revision && (
                        <span className="ml-1 text-amber-300">(Rev: {r.revision})</span>
                      )}
                    </td>
                    <td className="py-2.5 pr-3">{r.consensus ?? "—"}</td>
                    <td className="py-2.5 pr-3 text-emerald-300">{r.actual ?? "—"}</td>
                    <td className="py-2.5 pr-3">{r.event_status}</td>
                    <td className="py-2.5 text-slate-400">{r.publication_time.local || "Pending"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </SectionCard>

      <SectionCard
        title="Official Institutional Releases & Central Bank Speeches"
        subtitle="Direct links to Federal Reserve & Bureau of Labor Statistics publications"
      >
        {news.length === 0 ? (
          <p className="text-xs text-slate-400">
            Click &quot;Sync Official Fed/BLS RSS&quot; above to pull the latest official announcements.
          </p>
        ) : (
          <div className="space-y-3">
            {news.map((a) => (
              <a
                key={a.id}
                href={a.url}
                target="_blank"
                rel="noreferrer"
                className="block p-3 rounded bg-terminal-bg border border-terminal-border hover:border-terminal-accent"
              >
                <div className="text-sm font-medium text-white">{a.title}</div>
                <div className="text-[11px] font-mono text-slate-400 mt-1">
                  {a.source_name} • Published {a.published_at.local}
                </div>
              </a>
            ))}
          </div>
        )}
      </SectionCard>
    </div>
  );
}
