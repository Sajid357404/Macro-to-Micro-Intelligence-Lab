"use client";

import React, { useEffect, useMemo, useState } from "react";
import {
  AlertTriangle,
  Clock,
  ExternalLink,
  Loader2,
  RefreshCw,
  Search,
  Sparkles,
  X,
} from "lucide-react";
import { apiRequest } from "@/lib/api";
import {
  CategoryTag,
  ProbabilityBar,
  SetupStateBanner,
} from "@/components/common/TerminalUI";

interface FFEvent {
  id: string;
  title: string;
  currency: string;
  impact: "High" | "Medium" | "Low" | "Holiday";
  date_utc: string;
  date_local: string;
  day_key: string;
  time_hm: string;
  actual: string;
  forecast: string;
  previous: string;
}

interface CalendarResponse {
  status: string;
  week: string;
  source?: string;
  error_message?: string;
  as_of: { local: string; timezone: string };
  currencies: string[];
  events: FFEvent[];
}

interface DeepPredictionPayload {
  status: string;
  model_status?: string;
  model_used?: string;
  web_search_grounded?: boolean;
  message?: string;
  fred_context_used?: Array<{
    series_id: string;
    name: string;
    latest_value: number;
    latest_date: string;
  }>;
  grounding_sources?: Array<{ title: string; url: string }>;
  prediction?: {
    executive_summary: string;
    simple_explanation: string;
    what_is_priced_in: string;
    event_outcome_probabilities: Record<string, number>;
    xauusd_reaction: {
      probabilities: Record<string, number>;
      key_drivers: string[];
      immediate_0_30m: string;
      intraday: string;
      short_term_1_5d: string;
      reversal_risk: string;
    };
    nas100_reaction: {
      probabilities: Record<string, number>;
      key_drivers: string[];
      immediate_0_30m: string;
      intraday: string;
      short_term_1_5d: string;
      reversal_risk: string;
    };
    scenarios: Array<{
      name: string;
      outcome: string;
      usd_and_yields: string;
      gold_response: string;
      nas100_response: string;
      invalidation: string;
    }>;
    supporting_evidence: string[];
    contradictory_evidence: string[];
    analyst_checklist: string[];
    uncertainty_note: string;
  };
}

const CURRENCIES = ["USD", "EUR", "GBP", "JPY", "AUD", "CAD", "CHF", "NZD", "CNY"];
const IMPACTS: Array<{ id: "High" | "Medium" | "Low" | "Holiday"; label: string; dot: string }> = [
  { id: "High", label: "High", dot: "bg-rose-500" },
  { id: "Medium", label: "Medium", dot: "bg-orange-400" },
  { id: "Low", label: "Low", dot: "bg-yellow-400" },
  { id: "Holiday", label: "Holiday", dot: "bg-slate-400" },
];

export default function ForexFactoryCalendarHome() {
  const [week, setWeek] = useState<"this_week" | "next_week">("this_week");
  const [upcomingOnly, setUpcomingOnly] = useState<boolean>(false);
  const [selectedCurrencies, setSelectedCurrencies] = useState<string[]>(["USD"]);
  const [selectedImpacts, setSelectedImpacts] = useState<string[]>(["High", "Medium"]);
  const [searchQuery, setSearchQuery] = useState("");
  const [data, setData] = useState<CalendarResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [activeEvent, setActiveEvent] = useState<FFEvent | null>(null);
  const [predictLoading, setPredictLoading] = useState(false);
  const [prediction, setPrediction] = useState<DeepPredictionPayload | null>(null);

  const loadCalendar = (targetWeek: "this_week" | "next_week") => {
    setLoading(true);
    setError(null);
    apiRequest<CalendarResponse>(`/calendar/forex-factory?week=${targetWeek}`)
      .then((res) => {
        setData(res);
        if (res.status !== "OK" && res.error_message) {
          setError(res.error_message);
        }
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadCalendar(week);
  }, [week]);

  const toggleCurrency = (cur: string) => {
    setSelectedCurrencies((prev) =>
      prev.includes(cur) ? prev.filter((c) => c !== cur) : [...prev, cur]
    );
  };

  const toggleImpact = (imp: string) => {
    setSelectedImpacts((prev) =>
      prev.includes(imp) ? prev.filter((i) => i !== imp) : [...prev, imp]
    );
  };

  const isEventPassed = (dateUtc: string) => {
    const t = Date.parse(dateUtc);
    return !Number.isNaN(t) && t < Date.now();
  };

  const filteredEvents = useMemo(() => {
    if (!data?.events) return [];
    const nowMs = Date.now();
    return data.events.filter((ev) => {
      if (upcomingOnly) {
        const t = Date.parse(ev.date_utc);
        if (!Number.isNaN(t) && t < nowMs) return false;
      }
      if (selectedCurrencies.length > 0 && !selectedCurrencies.includes(ev.currency)) {
        return false;
      }
      if (selectedImpacts.length > 0 && !selectedImpacts.includes(ev.impact)) {
        return false;
      }
      if (
        searchQuery.trim() &&
        !ev.title.toLowerCase().includes(searchQuery.trim().toLowerCase()) &&
        !ev.currency.toLowerCase().includes(searchQuery.trim().toLowerCase())
      ) {
        return false;
      }
      return true;
    });
  }, [data, upcomingOnly, selectedCurrencies, selectedImpacts, searchQuery]);

  const groupedByDay = useMemo(() => {
    const groups: Record<string, FFEvent[]> = {};
    for (const ev of filteredEvents) {
      if (!groups[ev.day_key]) groups[ev.day_key] = [];
      groups[ev.day_key].push(ev);
    }
    return Object.entries(groups);
  }, [filteredEvents]);

  const handlePredict = async (ev: FFEvent) => {
    setActiveEvent(ev);
    setPrediction(null);
    setPredictLoading(true);
    try {
      const res = await apiRequest<DeepPredictionPayload>("/calendar/predict", {
        method: "POST",
        body: JSON.stringify({
          title: ev.title,
          currency: ev.currency,
          impact: ev.impact,
          scheduled_time_local: ev.date_local,
          forecast: ev.forecast,
          previous: ev.previous,
          actual: ev.actual,
        }),
      });
      setPrediction(res);
    } catch (e: unknown) {
      setPrediction({
        status: "ERROR",
        message: e instanceof Error ? e.message : "Deep research request failed.",
      });
    } finally {
      setPredictLoading(false);
    }
  };

  const impactBadge = (impact: FFEvent["impact"]) => {
    const styles: Record<string, string> = {
      High: "bg-rose-500/20 text-rose-300 border-rose-500/40",
      Medium: "bg-orange-500/20 text-orange-300 border-orange-500/40",
      Low: "bg-yellow-500/15 text-yellow-300 border-yellow-500/30",
      Holiday: "bg-slate-600/30 text-slate-300 border-slate-500/40",
    };
    return (
      <span
        className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded border text-[10px] font-mono font-semibold uppercase ${styles[impact]}`}
      >
        <span
          className={`w-2 h-2 rounded-sm ${
            impact === "High"
              ? "bg-rose-500"
              : impact === "Medium"
              ? "bg-orange-400"
              : impact === "Low"
              ? "bg-yellow-400"
              : "bg-slate-400"
          }`}
        />
        {impact}
      </span>
    );
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-xl md:text-2xl font-bold text-white tracking-tight">
            Economic Calendar &amp; Deep News Prediction
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Live schedule in Asia/Dhaka (BDT). Click <strong className="text-terminal-accent">Prediction</strong> on any event for full AI + FRED deep research.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => setUpcomingOnly((v) => !v)}
            className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md border text-xs font-medium transition-colors ${
              upcomingOnly
                ? "bg-emerald-500/20 border-emerald-500/50 text-emerald-300"
                : "bg-terminal-surface border-terminal-border text-slate-300 hover:text-white"
            }`}
          >
            <Clock className="w-3.5 h-3.5" />
            {upcomingOnly ? "Upcoming Only: ON" : "Upcoming Only: OFF"}
          </button>

          <div className="flex rounded-md border border-terminal-border bg-terminal-surface p-0.5 text-xs">
            <button
              onClick={() => setWeek("this_week")}
              className={`px-3 py-1 rounded font-medium ${
                week === "this_week"
                  ? "bg-terminal-accent text-slate-950 font-semibold"
                  : "text-slate-300 hover:text-white"
              }`}
            >
              This Week
            </button>
            <button
              onClick={() => setWeek("next_week")}
              className={`px-3 py-1 rounded font-medium ${
                week === "next_week"
                  ? "bg-terminal-accent text-slate-950 font-semibold"
                  : "text-slate-300 hover:text-white"
              }`}
            >
              Next Week
            </button>
          </div>
          <button
            onClick={() => loadCalendar(week)}
            className="p-2 rounded-md border border-terminal-border bg-terminal-surface text-slate-300 hover:text-white"
            title="Refresh live calendar"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
          </button>
        </div>
      </div>

      <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4 space-y-3">
        <div className="flex flex-wrap items-center gap-3">
          <div className="relative flex-1 min-w-[220px]">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search news (e.g. CPI, NFP, FOMC, Unemployment, Powell)..."
              className="w-full bg-terminal-bg border border-terminal-border rounded-md pl-9 pr-3 py-2 text-xs text-white placeholder:text-slate-500 focus:outline-none focus:border-terminal-accent"
            />
          </div>

          <div className="flex flex-wrap items-center gap-1.5">
            <span className="text-[11px] font-mono text-slate-400 mr-1">IMPACT:</span>
            {IMPACTS.map((imp) => {
              const active = selectedImpacts.includes(imp.id);
              return (
                <button
                  key={imp.id}
                  onClick={() => toggleImpact(imp.id)}
                  className={`flex items-center gap-1.5 px-2.5 py-1.5 rounded text-xs font-medium border transition-colors ${
                    active
                      ? "bg-terminal-elevated border-terminal-accent text-white"
                      : "bg-terminal-bg border-terminal-border text-slate-400 hover:text-slate-200"
                  }`}
                >
                  <span className={`w-2 h-2 rounded-sm ${imp.dot}`} />
                  {imp.label}
                </button>
              );
            })}
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-1.5 pt-2 border-t border-terminal-border/60">
          <span className="text-[11px] font-mono text-slate-400 mr-1">CURRENCY:</span>
          <button
            onClick={() => setSelectedCurrencies([])}
            className={`px-2.5 py-1 rounded text-xs font-mono border ${
              selectedCurrencies.length === 0
                ? "bg-terminal-accent text-slate-950 font-semibold border-terminal-accent"
                : "bg-terminal-bg border-terminal-border text-slate-300 hover:text-white"
            }`}
          >
            ALL
          </button>
          {CURRENCIES.map((cur) => {
            const active = selectedCurrencies.includes(cur);
            return (
              <button
                key={cur}
                onClick={() => toggleCurrency(cur)}
                className={`px-2.5 py-1 rounded text-xs font-mono border transition-colors ${
                  active
                    ? "bg-terminal-accent/20 border-terminal-accent text-terminal-accent font-semibold"
                    : "bg-terminal-bg border-terminal-border text-slate-400 hover:text-white"
                }`}
              >
                {cur}
              </button>
            );
          })}
        </div>
      </div>

      {error && <SetupStateBanner title="Calendar Feed Notice" detail={error} />}

      <div className="bg-terminal-surface border border-terminal-border rounded-lg overflow-hidden">
        {loading ? (
          <div className="p-10 text-center text-xs font-mono text-slate-400 flex items-center justify-center gap-2">
            <Loader2 className="w-4 h-4 animate-spin text-terminal-accent" />
            Loading live economic calendar (Asia/Dhaka)...
          </div>
        ) : groupedByDay.length === 0 ? (
          <div className="p-10 text-center text-xs text-slate-400">
            No matching events for this filter. Try turning off <strong>Upcoming Only</strong>, clicking <strong>ALL</strong> currencies, or switching to <strong>Next Week</strong>.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-terminal-elevated/80 text-[10px] font-mono uppercase text-slate-400 border-b border-terminal-border">
                <tr>
                  <th className="py-2.5 px-3">Time (BDT)</th>
                  <th className="py-2.5 px-3">Cur</th>
                  <th className="py-2.5 px-3">Impact</th>
                  <th className="py-2.5 px-3">News Event</th>
                  <th className="py-2.5 px-3 text-right">Status / Actual</th>
                  <th className="py-2.5 px-3 text-right">Forecast</th>
                  <th className="py-2.5 px-3 text-right">Previous</th>
                  <th className="py-2.5 px-3 text-right">Deep Research</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-terminal-border/50">
                {groupedByDay.map(([dayKey, events]) => (
                  <React.Fragment key={dayKey}>
                    <tr className="bg-terminal-bg/90">
                      <td
                        colSpan={8}
                        className="py-2 px-3 font-mono text-[11px] font-semibold text-terminal-accent"
                      >
                        {dayKey} ({events.length} events)
                      </td>
                    </tr>
                    {events.map((ev) => {
                      const passed = isEventPassed(ev.date_utc);
                      return (
                        <tr
                          key={ev.id}
                          className={`hover:bg-terminal-elevated/40 transition-colors ${
                            passed ? "opacity-80" : ""
                          }`}
                        >
                          <td className="py-2.5 px-3 font-mono text-slate-300 tabular-nums whitespace-nowrap">
                            {ev.time_hm}
                          </td>
                          <td className="py-2.5 px-3 font-mono font-bold text-white">
                            {ev.currency}
                          </td>
                          <td className="py-2.5 px-3 whitespace-nowrap">
                            {impactBadge(ev.impact)}
                          </td>
                          <td className="py-2.5 px-3 font-medium text-slate-100">
                            {ev.title}
                          </td>
                          <td className="py-2.5 px-3 font-mono text-right tabular-nums whitespace-nowrap">
                            {ev.actual ? (
                              <span className="text-emerald-300 font-semibold">{ev.actual}</span>
                            ) : passed ? (
                              <span className="px-2 py-0.5 rounded bg-slate-700/60 text-slate-300 text-[10px]">
                                Released
                              </span>
                            ) : (
                              <span className="px-2 py-0.5 rounded bg-sky-500/15 text-sky-300 text-[10px]">
                                Upcoming
                              </span>
                            )}
                          </td>
                          <td className="py-2.5 px-3 font-mono text-right text-slate-200 tabular-nums">
                            {ev.forecast || "—"}
                          </td>
                          <td className="py-2.5 px-3 font-mono text-right text-slate-400 tabular-nums">
                            {ev.previous || "—"}
                          </td>
                          <td className="py-2.5 px-3 text-right whitespace-nowrap">
                            <button
                              onClick={() => handlePredict(ev)}
                              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-terminal-accent text-slate-950 font-semibold text-[11px] hover:bg-sky-300 transition-colors"
                            >
                              <Sparkles className="w-3.5 h-3.5" />
                              {passed ? "Review / Predict" : "Prediction"}
                            </button>
                          </td>
                        </tr>
                      );
                    })}
                  </React.Fragment>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {activeEvent && (
        <div className="fixed inset-0 z-50 flex justify-end bg-black/70 backdrop-blur-sm">
          <div className="w-full max-w-3xl bg-terminal-bg border-l border-terminal-border h-full overflow-y-auto p-5 md:p-6 space-y-5">
            <div className="flex items-start justify-between gap-4 pb-4 border-b border-terminal-border">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="font-mono text-xs font-bold px-2 py-0.5 rounded bg-terminal-elevated text-white">
                    {activeEvent.currency}
                  </span>
                  {impactBadge(activeEvent.impact)}
                  <CategoryTag kind="EXPERIMENTAL" />
                </div>
                <h2 className="text-lg font-bold text-white">{activeEvent.title}</h2>
                <div className="text-xs font-mono text-slate-400 mt-1">
                  {activeEvent.date_local} • Forecast: {activeEvent.forecast || "—"} • Prev: {activeEvent.previous || "—"}
                </div>
              </div>
              <button
                onClick={() => setActiveEvent(null)}
                className="p-1.5 rounded border border-terminal-border text-slate-300 hover:text-white"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {predictLoading && (
              <div className="p-10 rounded-lg border border-terminal-border bg-terminal-surface text-center space-y-3">
                <Loader2 className="w-8 h-8 animate-spin text-terminal-accent mx-auto" />
                <div className="text-sm font-semibold text-white">
                  Running Deep Macro &amp; Market Research...
                </div>
                <p className="text-xs text-slate-400 max-w-md mx-auto">
                  Pulling live FRED Treasury yields &amp; real rates, researching consensus expectations, priced-in narratives, and modeling XAUUSD &amp; NAS100 reactions. This takes 10–30 seconds.
                </p>
              </div>
            )}

            {!predictLoading && prediction && prediction.status !== "OK" && (
              <div className="p-4 rounded-lg border border-rose-500/40 bg-rose-950/30 flex items-start gap-3 text-xs text-rose-200">
                <AlertTriangle className="w-5 h-5 shrink-0 text-rose-400" />
                <div>
                  <div className="font-semibold">Deep Prediction Error</div>
                  <p className="mt-1 leading-relaxed">{prediction.message}</p>
                </div>
              </div>
            )}

            {!predictLoading && prediction?.status === "OK" && prediction.prediction && (
              <div className="space-y-5 text-xs">
                <div className="p-4 rounded-lg bg-terminal-surface border border-terminal-border space-y-2.5">
                  <div className="font-semibold text-terminal-accent text-sm">
                    Executive Summary
                  </div>
                  <p className="text-slate-200 leading-relaxed">
                    {prediction.prediction.executive_summary}
                  </p>
                  <div className="pt-2 border-t border-terminal-border/60">
                    <span className="font-semibold text-purple-300">Simple Explanation: </span>
                    <span className="text-slate-300">{prediction.prediction.simple_explanation}</span>
                  </div>
                  <div>
                    <span className="font-semibold text-sky-300">What&apos;s Already Priced In: </span>
                    <span className="text-slate-300">{prediction.prediction.what_is_priced_in}</span>
                  </div>
                </div>

                <div className="space-y-3">
                  <div className="p-4 rounded-lg bg-terminal-surface border border-terminal-border space-y-2">
                    <div className="font-semibold text-white">Event Outcome Probabilities</div>
                    <ProbabilityBar distribution={prediction.prediction.event_outcome_probabilities} />
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="p-4 rounded-lg bg-terminal-surface border border-yellow-500/30 space-y-2.5">
                      <div className="font-semibold text-yellow-300 text-sm">XAUUSD (Gold) Reaction</div>
                      <ProbabilityBar distribution={prediction.prediction.xauusd_reaction.probabilities} />
                      <div className="space-y-1 text-slate-300 pt-1">
                        <div><strong>0–30m:</strong> {prediction.prediction.xauusd_reaction.immediate_0_30m}</div>
                        <div><strong>Intraday:</strong> {prediction.prediction.xauusd_reaction.intraday}</div>
                        <div><strong>1–5 Days:</strong> {prediction.prediction.xauusd_reaction.short_term_1_5d}</div>
                        <div className="text-amber-300"><strong>Reversal Risk:</strong> {prediction.prediction.xauusd_reaction.reversal_risk}</div>
                      </div>
                    </div>

                    <div className="p-4 rounded-lg bg-terminal-surface border border-blue-500/30 space-y-2.5">
                      <div className="font-semibold text-blue-300 text-sm">NAS100 Reaction</div>
                      <ProbabilityBar distribution={prediction.prediction.nas100_reaction.probabilities} />
                      <div className="space-y-1 text-slate-300 pt-1">
                        <div><strong>0–30m:</strong> {prediction.prediction.nas100_reaction.immediate_0_30m}</div>
                        <div><strong>Intraday:</strong> {prediction.prediction.nas100_reaction.intraday}</div>
                        <div><strong>1–5 Days:</strong> {prediction.prediction.nas100_reaction.short_term_1_5d}</div>
                        <div className="text-amber-300"><strong>Reversal Risk:</strong> {prediction.prediction.nas100_reaction.reversal_risk}</div>
                      </div>
                    </div>
                  </div>
                </div>

                <div className="space-y-2.5">
                  <div className="font-semibold text-white text-sm">Scenario Playbook</div>
                  <div className="grid grid-cols-1 gap-3">
                    {prediction.prediction.scenarios.map((sc) => (
                      <div key={sc.name} className="p-3.5 rounded-lg bg-terminal-surface border border-terminal-border space-y-1">
                        <div className="font-semibold text-terminal-accent">{sc.name}</div>
                        <div className="text-slate-200">{sc.outcome}</div>
                        <div className="text-slate-400"><strong>USD &amp; Yields:</strong> {sc.usd_and_yields}</div>
                        <div className="text-yellow-300/90"><strong>Gold:</strong> {sc.gold_response}</div>
                        <div className="text-blue-300/90"><strong>NAS100:</strong> {sc.nas100_response}</div>
                        <div className="text-rose-300/90"><strong>Invalidation:</strong> {sc.invalidation}</div>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="p-3.5 rounded-lg bg-terminal-surface border border-emerald-500/30">
                    <div className="font-semibold text-emerald-300 mb-1.5">Supporting Evidence</div>
                    <ul className="list-disc pl-4 space-y-1 text-slate-300">
                      {prediction.prediction.supporting_evidence.map((item, i) => (
                        <li key={i}>{item}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="p-3.5 rounded-lg bg-terminal-surface border border-rose-500/30">
                    <div className="font-semibold text-rose-300 mb-1.5">Contradictory Evidence</div>
                    <ul className="list-disc pl-4 space-y-1 text-slate-300">
                      {prediction.prediction.contradictory_evidence.map((item, i) => (
                        <li key={i}>{item}</li>
                      ))}
                    </ul>
                  </div>
                </div>

                <div className="p-4 rounded-lg bg-terminal-surface border border-terminal-border space-y-2">
                  <div className="font-semibold text-white">Pre-Release Analyst Checklist</div>
                  <ul className="list-disc pl-4 space-y-1 text-slate-300">
                    {prediction.prediction.analyst_checklist.map((c, i) => (
                      <li key={i}>{c}</li>
                    ))}
                  </ul>
                  {prediction.grounding_sources && prediction.grounding_sources.length > 0 && (
                    <div className="pt-2 border-t border-terminal-border/60">
                      <div className="font-semibold text-slate-200 mb-1">Web Research Sources</div>
                      <div className="flex flex-wrap gap-2">
                        {prediction.grounding_sources.map((src, i) => (
                          <a
                            key={i}
                            href={src.url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 px-2 py-1 rounded bg-terminal-bg border border-terminal-border text-sky-300 hover:border-terminal-accent"
                          >
                            <ExternalLink className="w-3 h-3" />
                            <span className="truncate max-w-[200px]">{src.title}</span>
                          </a>
                        ))}
                      </div>
                    </div>
                  )}
                  <p className="text-[11px] text-slate-400 pt-1">
                    <strong>Uncertainty Note:</strong> {prediction.prediction.uncertainty_note}
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
