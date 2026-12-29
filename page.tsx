"use client";

import React, { useEffect, useMemo, useState } from "react";
import {
  AlertTriangle,
  CalendarClock,
  CheckCircle2,
  Clock,
  ExternalLink,
  Flame,
  Globe2,
  Loader2,
  RefreshCw,
  Search,
  ShieldAlert,
  Sparkles,
  TrendingUp,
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
const IMPACTS: Array<{
  id: "High" | "Medium" | "Low" | "Holiday";
  label: string;
  dot: string;
  activeRing: string;
}> = [
  { id: "High", label: "High", dot: "bg-rose-500", activeRing: "border-rose-400/50 bg-rose-500/15 text-rose-200" },
  { id: "Medium", label: "Medium", dot: "bg-orange-400", activeRing: "border-orange-400/50 bg-orange-500/15 text-orange-200" },
  { id: "Low", label: "Low", dot: "bg-yellow-400", activeRing: "border-yellow-400/45 bg-yellow-500/12 text-yellow-200" },
  { id: "Holiday", label: "Holiday", dot: "bg-slate-400", activeRing: "border-slate-400/45 bg-slate-500/15 text-slate-200" },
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

  // Prediction drawer state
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

  const kpiStats = useMemo(() => {
    const highCount = filteredEvents.filter((e) => e.impact === "High").length;
    const nowMs = Date.now();
    const upcomingEvents = filteredEvents
      .filter((e) => {
        const t = Date.parse(e.date_utc);
        return !Number.isNaN(t) && t >= nowMs;
      })
      .sort((a, b) => Date.parse(a.date_utc) - Date.parse(b.date_utc));

    return {
      total: filteredEvents.length,
      highCount,
      upcomingCount: upcomingEvents.length,
      nextEvent: upcomingEvents[0] || null,
    };
  }, [filteredEvents]);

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

  const impactBadge = (impact: FFEvent["impact"], pulse?: boolean) => {
    const styles: Record<string, string> = {
      High: "bg-rose-500/15 text-rose-300 border-rose-500/35 shadow-[0_0_10px_-3px_rgba(244,63,94,0.45)]",
      Medium: "bg-orange-500/15 text-orange-300 border-orange-500/35",
      Low: "bg-yellow-500/12 text-yellow-300 border-yellow-500/30",
      Holiday: "bg-slate-600/25 text-slate-300 border-slate-500/35",
    };
    const dotColor =
      impact === "High"
        ? "bg-rose-500"
        : impact === "Medium"
        ? "bg-orange-400"
        : impact === "Low"
        ? "bg-yellow-400"
        : "bg-slate-400";

    return (
      <span
        className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full border text-[10px] font-mono font-semibold uppercase tracking-wide ${styles[impact]}`}
      >
        <span className="relative flex h-2 w-2">
          {pulse && impact === "High" && (
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-rose-400 opacity-75" />
          )}
          <span className={`relative inline-flex rounded-full h-2 w-2 ${dotColor}`} />
        </span>
        {impact}
      </span>
    );
  };

  const impactStripe = (impact: FFEvent["impact"]) => {
    if (impact === "High") return "border-l-rose-500";
    if (impact === "Medium") return "border-l-orange-400";
    if (impact === "Low") return "border-l-yellow-400/70";
    return "border-l-slate-600";
  };

  return (
    <div className="space-y-6">
      {/* Hero Header */}
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div className="space-y-1.5">
          <div className="inline-flex items-center gap-1.5 text-[10px] font-mono uppercase tracking-[0.2em] text-sky-400 font-semibold">
            <Sparkles className="w-3 h-3" />
            Live Macro Terminal
          </div>
          <h1 className="text-2xl md:text-3xl font-bold tracking-tight bg-gradient-to-r from-white via-slate-100 to-sky-300 bg-clip-text text-transparent">
            Economic Calendar &amp; AI Predictions
          </h1>
          <p className="text-xs md:text-[13px] text-slate-400">
            Real-time schedule in Asia/Dhaka (BDT). Click{" "}
            <strong className="text-sky-300 font-semibold">Prediction</strong> on any event for instant FRED + Gemini deep research.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => setUpcomingOnly((v) => !v)}
            className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-full border text-xs font-medium transition-all ${
              upcomingOnly
                ? "bg-emerald-500/15 border-emerald-400/45 text-emerald-300 shadow-[0_0_14px_-4px_rgba(16,185,129,0.5)]"
                : "bg-white/[0.04] border-white/[0.1] text-slate-300 hover:bg-white/[0.08] hover:text-white"
            }`}
          >
            <Clock className="w-3.5 h-3.5" />
            {upcomingOnly ? "Upcoming Only" : "All Events"}
          </button>

          <div className="flex rounded-full border border-white/[0.1] bg-white/[0.04] p-1 text-xs">
            <button
              onClick={() => setWeek("this_week")}
              className={`px-3.5 py-1 rounded-full font-medium transition-all ${
                week === "this_week"
                  ? "bg-gradient-to-r from-sky-400 to-cyan-400 text-slate-950 font-semibold shadow-sm"
                  : "text-slate-300 hover:text-white"
              }`}
            >
              This Week
            </button>
            <button
              onClick={() => setWeek("next_week")}
              className={`px-3.5 py-1 rounded-full font-medium transition-all ${
                week === "next_week"
                  ? "bg-gradient-to-r from-sky-400 to-cyan-400 text-slate-950 font-semibold shadow-sm"
                  : "text-slate-300 hover:text-white"
              }`}
            >
              Next Week
            </button>
          </div>

          <button
            onClick={() => loadCalendar(week)}
            className="p-2.5 rounded-full border border-white/[0.1] bg-white/[0.04] text-slate-300 hover:text-white hover:border-sky-400/40 hover:bg-sky-500/10 transition-all"
            title="Refresh live calendar"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin text-sky-400" : ""}`} />
          </button>
        </div>
      </div>

      {/* Live KPI Strip */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
        <div className="glass-panel glass-panel-hover rounded-2xl p-4 flex items-center justify-between gap-3">
          <div>
            <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400">
              Filtered Events
            </div>
            <div className="text-2xl font-bold text-white tabular-nums mt-1">
              {loading ? "—" : kpiStats.total}
            </div>
          </div>
          <div className="w-10 h-10 rounded-xl bg-sky-500/12 border border-sky-400/20 flex items-center justify-center">
            <CalendarClock className="w-5 h-5 text-sky-400" />
          </div>
        </div>

        <div className="glass-panel glass-panel-hover rounded-2xl p-4 flex items-center justify-between gap-3">
          <div>
            <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400">
              High Impact
            </div>
            <div className="text-2xl font-bold text-rose-300 tabular-nums mt-1">
              {loading ? "—" : kpiStats.highCount}
            </div>
          </div>
          <div className="w-10 h-10 rounded-xl bg-rose-500/12 border border-rose-400/25 flex items-center justify-center">
            <Flame className="w-5 h-5 text-rose-400" />
          </div>
        </div>

        <div className="glass-panel glass-panel-hover rounded-2xl p-4 flex items-center justify-between gap-3">
          <div>
            <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400">
              Upcoming
            </div>
            <div className="text-2xl font-bold text-emerald-300 tabular-nums mt-1">
              {loading ? "—" : kpiStats.upcomingCount}
            </div>
          </div>
          <div className="w-10 h-10 rounded-xl bg-emerald-500/12 border border-emerald-400/25 flex items-center justify-center">
            <TrendingUp className="w-5 h-5 text-emerald-400" />
          </div>
        </div>

        <div className="glass-panel glass-panel-hover rounded-2xl p-4 flex items-center justify-between gap-3 col-span-2 lg:col-span-1">
          <div className="min-w-0">
            <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400">
              Next Catalyst
            </div>
            <div className="text-xs font-semibold text-white truncate mt-1.5">
              {loading
                ? "Loading..."
                : kpiStats.nextEvent
                ? kpiStats.nextEvent.title
                : "No upcoming events"}
            </div>
            <div className="text-[11px] font-mono text-sky-400 mt-0.5 tabular-nums">
              {kpiStats.nextEvent
                ? `${kpiStats.nextEvent.currency} • ${kpiStats.nextEvent.time_hm} BDT`
                : "Switch to Next Week"}
            </div>
          </div>
          <div className="w-10 h-10 rounded-xl bg-yellow-500/12 border border-yellow-400/25 flex items-center justify-center shrink-0">
            <Globe2 className="w-5 h-5 text-yellow-400" />
          </div>
        </div>
      </div>

      {/* Filters Glass Bar */}
      <div className="glass-panel rounded-2xl p-4 md:p-5 space-y-3.5">
        <div className="flex flex-wrap items-center gap-3">
          <div className="relative flex-1 min-w-[240px]">
            <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search news (e.g. CPI, NFP, FOMC, GDP, Powell)..."
              className="w-full bg-[#060a13]/80 border border-white/[0.1] rounded-xl pl-10 pr-9 py-2.5 text-xs text-white placeholder:text-slate-500 focus:outline-none focus:border-sky-400/60 focus:ring-2 focus:ring-sky-500/15 transition-all"
            />
            {searchQuery && (
              <button
                onClick={() => setSearchQuery("")}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-white"
                aria-label="Clear search"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-1.5">
            <span className="text-[10px] font-mono uppercase tracking-wider text-slate-500 mr-1">
              Impact
            </span>
            {IMPACTS.map((imp) => {
              const active = selectedImpacts.includes(imp.id);
              return (
                <button
                  key={imp.id}
                  onClick={() => toggleImpact(imp.id)}
                  className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium border transition-all ${
                    active
                      ? imp.activeRing
                      : "bg-white/[0.03] border-white/[0.08] text-slate-400 hover:text-slate-200 hover:bg-white/[0.06]"
                  }`}
                >
                  <span className={`w-2 h-2 rounded-full ${imp.dot}`} />
                  {imp.label}
                </button>
              );
            })}
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-1.5 pt-3 border-t border-white/[0.06]">
          <span className="text-[10px] font-mono uppercase tracking-wider text-slate-500 mr-1">
            Currency
          </span>
          <button
            onClick={() => setSelectedCurrencies([])}
            className={`px-3 py-1 rounded-full text-[11px] font-mono font-semibold border transition-all ${
              selectedCurrencies.length === 0
                ? "bg-gradient-to-r from-sky-400 to-cyan-400 text-slate-950 border-transparent shadow-sm"
                : "bg-white/[0.03] border-white/[0.08] text-slate-300 hover:text-white hover:bg-white/[0.06]"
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
                className={`px-3 py-1 rounded-full text-[11px] font-mono border transition-all ${
                  active
                    ? "bg-sky-500/18 border-sky-400/50 text-sky-300 font-semibold shadow-[0_0_10px_-3px_rgba(56,189,248,0.45)]"
                    : "bg-white/[0.03] border-white/[0.08] text-slate-400 hover:text-white hover:bg-white/[0.06]"
                }`}
              >
                {cur}
              </button>
            );
          })}
        </div>
      </div>

      {error && <SetupStateBanner title="Calendar Feed Notice" detail={error} />}

      {/* Modern Calendar Table */}
      <div className="glass-panel rounded-2xl overflow-hidden">
        {loading ? (
          <div className="p-14 text-center space-y-3">
            <Loader2 className="w-7 h-7 animate-spin text-sky-400 mx-auto" />
            <div className="text-xs font-mono text-slate-400">
              Syncing live economic calendar (Asia/Dhaka)...
            </div>
          </div>
        ) : groupedByDay.length === 0 ? (
          <div className="p-14 text-center space-y-2">
            <CalendarClock className="w-8 h-8 text-slate-600 mx-auto" />
            <div className="text-sm font-medium text-slate-200">No events match your filters</div>
            <p className="text-xs text-slate-400">
              Try turning off <strong>Upcoming Only</strong>, selecting <strong>ALL</strong> currencies, or switching to <strong>Next Week</strong>.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs border-collapse">
              <thead className="bg-white/[0.03] text-[10px] font-mono uppercase tracking-wider text-slate-400 border-b border-white/[0.07]">
                <tr>
                  <th className="py-3 px-4">Time (BDT)</th>
                  <th className="py-3 px-3">Cur</th>
                  <th className="py-3 px-3">Impact</th>
                  <th className="py-3 px-3">News Event</th>
                  <th className="py-3 px-3 text-right">Status / Actual</th>
                  <th className="py-3 px-3 text-right">Forecast</th>
                  <th className="py-3 px-3 text-right">Previous</th>
                  <th className="py-3 px-4 text-right">Deep Research</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/[0.05]">
                {groupedByDay.map(([dayKey, events]) => (
                  <React.Fragment key={dayKey}>
                    <tr className="bg-gradient-to-r from-sky-500/[0.08] via-indigo-500/[0.04] to-transparent">
                      <td
                        colSpan={8}
                        className="py-2.5 px-4 font-mono text-[11px] font-semibold text-sky-300 tracking-wide"
                      >
                        <div className="flex items-center justify-between">
                          <span>{dayKey}</span>
                          <span className="text-[10px] px-2 py-0.5 rounded-full bg-white/[0.05] text-slate-300 border border-white/[0.08]">
                            {events.length} {events.length === 1 ? "event" : "events"}
                          </span>
                        </div>
                      </td>
                    </tr>
                    {events.map((ev) => {
                      const passed = isEventPassed(ev.date_utc);
                      return (
                        <tr
                          key={ev.id}
                          className={`group border-l-2 ${impactStripe(ev.impact)} hover:bg-white/[0.04] transition-colors ${
                            passed ? "opacity-75 hover:opacity-100" : ""
                          }`}
                        >
                          <td className="py-3 px-4 font-mono text-slate-300 tabular-nums whitespace-nowrap">
                            {ev.time_hm}
                          </td>
                          <td className="py-3 px-3 whitespace-nowrap">
                            <span className="font-mono font-bold text-[11px] px-2 py-0.5 rounded-md bg-white/[0.06] text-white border border-white/[0.08]">
                              {ev.currency}
                            </span>
                          </td>
                          <td className="py-3 px-3 whitespace-nowrap">
                            {impactBadge(ev.impact, !passed)}
                          </td>
                          <td className="py-3 px-3 font-medium text-slate-100 group-hover:text-white transition-colors">
                            {ev.title}
                          </td>
                          <td className="py-3 px-3 font-mono text-right tabular-nums whitespace-nowrap">
                            {ev.actual ? (
                              <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-400/25 font-semibold text-[11px]">
                                <CheckCircle2 className="w-3 h-3" />
                                {ev.actual}
                              </span>
                            ) : passed ? (
                              <span className="px-2.5 py-0.5 rounded-full bg-slate-700/50 text-slate-300 border border-white/[0.08] text-[10px]">
                                Released
                              </span>
                            ) : (
                              <span className="px-2.5 py-0.5 rounded-full bg-sky-500/12 text-sky-300 border border-sky-400/25 text-[10px]">
                                Upcoming
                              </span>
                            )}
                          </td>
                          <td className="py-3 px-3 font-mono text-right text-slate-200 tabular-nums">
                            {ev.forecast || "—"}
                          </td>
                          <td className="py-3 px-3 font-mono text-right text-slate-400 tabular-nums">
                            {ev.previous || "—"}
                          </td>
                          <td className="py-3 px-4 text-right whitespace-nowrap">
                            <button
                              onClick={() => handlePredict(ev)}
                              className="btn-predict inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full font-semibold text-[11px]"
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

      {/* Deep Research Prediction Slide-Over Drawer */}
      {activeEvent && (
        <div
          className="fixed inset-0 z-50 flex justify-end bg-black/75 backdrop-blur-md"
          onClick={(e) => {
            if (e.target === e.currentTarget) setActiveEvent(null);
          }}
        >
          <div className="animate-drawer-in w-full max-w-3xl bg-[#070b14]/95 backdrop-blur-2xl border-l border-white/[0.1] h-full overflow-y-auto p-5 md:p-7 space-y-5 shadow-2xl">
            {/* Drawer Header */}
            <div className="flex items-start justify-between gap-4 pb-4 border-b border-white/[0.08]">
              <div className="space-y-2">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="font-mono text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-white/[0.08] text-white border border-white/[0.12]">
                    {activeEvent.currency}
                  </span>
                  {impactBadge(activeEvent.impact, !isEventPassed(activeEvent.date_utc))}
                  <CategoryTag kind="EXPERIMENTAL" />
                </div>
                <h2 className="text-xl font-bold text-white tracking-tight">
                  {activeEvent.title}
                </h2>
                <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs font-mono text-slate-400">
                  <span>{activeEvent.date_local}</span>
                  <span>•</span>
                  <span>Forecast: <strong className="text-slate-200">{activeEvent.forecast || "—"}</strong></span>
                  <span>•</span>
                  <span>Prev: <strong className="text-slate-200">{activeEvent.previous || "—"}</strong></span>
                </div>
              </div>
              <button
                onClick={() => setActiveEvent(null)}
                className="p-2 rounded-full border border-white/[0.1] bg-white/[0.04] text-slate-300 hover:text-white hover:bg-white/[0.1] transition-all"
                aria-label="Close drawer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {predictLoading && (
              <div className="glass-panel rounded-2xl p-12 text-center space-y-4">
                <div className="relative w-14 h-14 mx-auto">
                  <div className="absolute inset-0 rounded-full bg-sky-500/20 animate-ping" />
                  <div className="relative w-14 h-14 rounded-full bg-gradient-to-br from-sky-500/25 to-indigo-500/25 border border-sky-400/40 flex items-center justify-center">
                    <Loader2 className="w-6 h-6 animate-spin text-sky-300" />
                  </div>
                </div>
                <div className="space-y-1.5">
                  <div className="text-sm font-semibold text-white">
                    Running Deep Macro &amp; Market Research...
                  </div>
                  <p className="text-xs text-slate-400 max-w-md mx-auto leading-relaxed">
                    Fetching live FRED Treasury yields &amp; real rates, weighing consensus expectations, and modeling XAUUSD &amp; NAS100 reactions. Usually takes 10–30 seconds.
                  </p>
                </div>
              </div>
            )}

            {!predictLoading && prediction && prediction.status !== "OK" && (
              <div className="p-4 rounded-2xl border border-rose-500/40 bg-rose-950/35 flex items-start gap-3 text-xs text-rose-200">
                <AlertTriangle className="w-5 h-5 shrink-0 text-rose-400 mt-0.5" />
                <div className="space-y-1">
                  <div className="font-semibold text-rose-100">Deep Prediction Notice</div>
                  <p className="leading-relaxed text-rose-200/90">{prediction.message}</p>
                </div>
              </div>
            )}

            {!predictLoading && prediction?.status === "OK" && prediction.prediction && (
              <div className="space-y-5 text-xs">
                {/* Executive Summary */}
                <div className="glass-panel rounded-2xl p-5 space-y-3 border-sky-400/20">
                  <div className="flex items-center justify-between gap-2">
                    <div className="font-semibold text-sky-300 text-sm flex items-center gap-1.5">
                      <Sparkles className="w-4 h-4" />
                      Executive Summary
                    </div>
                    {prediction.model_used && (
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-white/[0.05] text-slate-400 border border-white/[0.08]">
                        {prediction.model_used}
                      </span>
                    )}
                  </div>
                  <p className="text-slate-100 leading-relaxed text-[13px]">
                    {prediction.prediction.executive_summary}
                  </p>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2 border-t border-white/[0.07]">
                    <div className="p-3 rounded-xl bg-purple-500/[0.07] border border-purple-400/20">
                      <div className="text-[10px] font-mono uppercase tracking-wider text-purple-300 font-semibold mb-1">
                        Simple Explanation
                      </div>
                      <p className="text-slate-300 leading-relaxed">
                        {prediction.prediction.simple_explanation}
                      </p>
                    </div>
                    <div className="p-3 rounded-xl bg-sky-500/[0.07] border border-sky-400/20">
                      <div className="text-[10px] font-mono uppercase tracking-wider text-sky-300 font-semibold mb-1">
                        What&apos;s Already Priced In
                      </div>
                      <p className="text-slate-300 leading-relaxed">
                        {prediction.prediction.what_is_priced_in}
                      </p>
                    </div>
                  </div>
                </div>

                {/* Event Probabilities */}
                <div className="glass-panel rounded-2xl p-4 space-y-2.5">
                  <div className="font-semibold text-white text-sm">Event Outcome Probabilities</div>
                  <ProbabilityBar distribution={prediction.prediction.event_outcome_probabilities} />
                </div>

                {/* XAUUSD & NAS100 Cards */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="glass-panel rounded-2xl p-4 border-yellow-400/30 space-y-3">
                    <div className="flex items-center justify-between">
                      <div className="font-bold text-yellow-300 text-sm">XAUUSD (Gold)</div>
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-yellow-500/15 text-yellow-300 border border-yellow-400/25">
                        REACTION
                      </span>
                    </div>
                    <ProbabilityBar distribution={prediction.prediction.xauusd_reaction.probabilities} />
                    <div className="space-y-2 text-slate-300 pt-1 leading-relaxed">
                      <div><strong className="text-slate-100">0–30m:</strong> {prediction.prediction.xauusd_reaction.immediate_0_30m}</div>
                      <div><strong className="text-slate-100">Intraday:</strong> {prediction.prediction.xauusd_reaction.intraday}</div>
                      <div><strong className="text-slate-100">1–5 Days:</strong> {prediction.prediction.xauusd_reaction.short_term_1_5d}</div>
                      <div className="p-2.5 rounded-xl bg-amber-500/10 border border-amber-400/25 text-amber-200">
                        <strong className="text-amber-300">Reversal Risk:</strong> {prediction.prediction.xauusd_reaction.reversal_risk}
                      </div>
                    </div>
                  </div>

                  <div className="glass-panel rounded-2xl p-4 border-sky-400/30 space-y-3">
                    <div className="flex items-center justify-between">
                      <div className="font-bold text-sky-300 text-sm">NAS100 (Nasdaq)</div>
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-sky-500/15 text-sky-300 border border-sky-400/25">
                        REACTION
                      </span>
                    </div>
                    <ProbabilityBar distribution={prediction.prediction.nas100_reaction.probabilities} />
                    <div className="space-y-2 text-slate-300 pt-1 leading-relaxed">
                      <div><strong className="text-slate-100">0–30m:</strong> {prediction.prediction.nas100_reaction.immediate_0_30m}</div>
                      <div><strong className="text-slate-100">Intraday:</strong> {prediction.prediction.nas100_reaction.intraday}</div>
                      <div><strong className="text-slate-100">1–5 Days:</strong> {prediction.prediction.nas100_reaction.short_term_1_5d}</div>
                      <div className="p-2.5 rounded-xl bg-amber-500/10 border border-amber-400/25 text-amber-200">
                        <strong className="text-amber-300">Reversal Risk:</strong> {prediction.prediction.nas100_reaction.reversal_risk}
                      </div>
                    </div>
                  </div>
                </div>

                {/* Scenario Playbook */}
                <div className="space-y-2.5">
                  <div className="font-semibold text-white text-sm">Scenario Playbook</div>
                  <div className="grid grid-cols-1 gap-3">
                    {prediction.prediction.scenarios.map((sc) => (
                      <div key={sc.name} className="glass-panel rounded-2xl p-4 space-y-1.5">
                        <div className="font-semibold text-sky-300 text-[13px]">{sc.name}</div>
                        <div className="text-slate-200 leading-relaxed">{sc.outcome}</div>
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 pt-2 text-[11px]">
                          <div className="text-slate-300"><strong className="text-slate-100">USD &amp; Yields:</strong> {sc.usd_and_yields}</div>
                          <div className="text-yellow-300/95"><strong>Gold:</strong> {sc.gold_response}</div>
                          <div className="text-sky-300/95"><strong>NAS100:</strong> {sc.nas100_response}</div>
                          <div className="text-rose-300/95"><strong>Invalidation:</strong> {sc.invalidation}</div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Evidence Grid */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="glass-panel rounded-2xl p-4 border-emerald-400/25">
                    <div className="font-semibold text-emerald-300 mb-2 flex items-center gap-1.5">
                      <CheckCircle2 className="w-4 h-4" />
                      Supporting Evidence
                    </div>
                    <ul className="space-y-1.5 text-slate-300 list-disc pl-4 leading-relaxed">
                      {prediction.prediction.supporting_evidence.map((item, i) => (
                        <li key={i}>{item}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="glass-panel rounded-2xl p-4 border-rose-400/25">
                    <div className="font-semibold text-rose-300 mb-2 flex items-center gap-1.5">
                      <ShieldAlert className="w-4 h-4" />
                      Contradictory Evidence
                    </div>
                    <ul className="space-y-1.5 text-slate-300 list-disc pl-4 leading-relaxed">
                      {prediction.prediction.contradictory_evidence.map((item, i) => (
                        <li key={i}>{item}</li>
                      ))}
                    </ul>
                  </div>
                </div>

                {/* Checklist & Sources */}
                <div className="glass-panel rounded-2xl p-4 space-y-3">
                  <div className="font-semibold text-white text-sm">Pre-Release Analyst Checklist</div>
                  <ul className="space-y-1.5 text-slate-300 list-disc pl-4 leading-relaxed">
                    {prediction.prediction.analyst_checklist.map((c, i) => (
                      <li key={i}>{c}</li>
                    ))}
                  </ul>
                  {prediction.grounding_sources && prediction.grounding_sources.length > 0 && (
                    <div className="pt-3 border-t border-white/[0.07]">
                      <div className="font-semibold text-slate-200 mb-2">Web Research Sources</div>
                      <div className="flex flex-wrap gap-2">
                        {prediction.grounding_sources.map((src, i) => (
                          <a
                            key={i}
                            href={src.url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-white/[0.04] border border-white/[0.1] text-sky-300 hover:border-sky-400/40 hover:bg-sky-500/10 transition-all"
                          >
                            <ExternalLink className="w-3 h-3" />
                            <span className="truncate max-w-[210px]">{src.title}</span>
                          </a>
                        ))}
                      </div>
                    </div>
                  )}
                  <p className="text-[11px] text-slate-400 pt-1 leading-relaxed">
                    <strong className="text-slate-300">Uncertainty Note:</strong>{" "}
                    {prediction.prediction.uncertainty_note}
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
