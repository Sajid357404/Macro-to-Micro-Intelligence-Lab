"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity,
  BookOpen,
  Bot,
  Calendar,
  Compass,
  GraduationCap,
  Menu,
  Settings,
  Sparkles,
  X,
} from "lucide-react";
import { formatDhakaNow } from "@/lib/api";

const NAV_ITEMS = [
  { href: "/", label: "Economic Calendar", icon: Calendar, badge: "LIVE" },
  { href: "/macro", label: "Macro Snapshot", icon: Compass },
  { href: "/assistant", label: "AI Assistant", icon: Bot },
  { href: "/academy", label: "AI Academy", icon: GraduationCap },
  { href: "/journal", label: "Research Journal", icon: BookOpen },
  { href: "/settings", label: "Settings", icon: Settings },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [dhakaTime, setDhakaTime] = useState<string>("");

  useEffect(() => {
    setDhakaTime(formatDhakaNow());
    const timer = setInterval(() => setDhakaTime(formatDhakaNow()), 1000);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="min-h-screen flex text-slate-100">
      {/* Desktop Frosted Sidebar */}
      <aside className="hidden lg:flex lg:flex-col w-64 border-r border-white/[0.07] bg-[#080d17]/80 backdrop-blur-xl shrink-0 sticky top-0 h-screen">
        <div className="p-5 border-b border-white/[0.06]">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-sky-400 via-cyan-400 to-indigo-500 flex items-center justify-center shadow-lg shadow-sky-500/20 shrink-0">
              <Sparkles className="w-4 h-4 text-slate-950" />
            </div>
            <div>
              <div className="text-[10px] font-mono tracking-[0.2em] text-sky-400 uppercase font-semibold">
                Macro Intelligence
              </div>
              <div className="text-sm font-bold text-white tracking-tight">
                Macro-to-Micro Lab
              </div>
            </div>
          </div>
          <p className="text-[11px] text-slate-400 mt-3 leading-relaxed">
            XAUUSD &amp; NAS100 AI research desk powered by live macro evidence.
          </p>
        </div>

        <nav className="flex-1 overflow-y-auto p-3 space-y-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`group relative flex items-center justify-between gap-2.5 px-3 py-2.5 rounded-xl text-xs font-medium transition-all duration-150 ${
                  active
                    ? "bg-gradient-to-r from-sky-500/18 via-cyan-500/10 to-transparent text-white border border-sky-400/25 shadow-sm shadow-sky-500/10"
                    : "text-slate-400 hover:bg-white/[0.04] hover:text-slate-100 border border-transparent"
                }`}
              >
                {active && (
                  <span className="absolute left-0 top-2 bottom-2 w-1 rounded-r-full bg-sky-400 shadow-[0_0_10px_rgba(56,189,248,0.8)]" />
                )}
                <span className="flex items-center gap-2.5">
                  <Icon
                    className={`w-4 h-4 shrink-0 transition-colors ${
                      active ? "text-sky-400" : "text-slate-500 group-hover:text-slate-300"
                    }`}
                  />
                  <span>{item.label}</span>
                </span>
                {item.badge && (
                  <span className="text-[9px] font-mono font-bold tracking-wider px-1.5 py-0.5 rounded-md bg-emerald-500/15 text-emerald-300 border border-emerald-500/25">
                    {item.badge}
                  </span>
                )}
              </Link>
            );
          })}
        </nav>

        <div className="p-4 border-t border-white/[0.06]">
          <div className="rounded-xl bg-white/[0.03] border border-white/[0.07] p-3 space-y-1">
            <div className="flex items-center gap-1.5 text-[10px] font-mono uppercase tracking-wider text-amber-300">
              <span className="w-1.5 h-1.5 rounded-full bg-amber-400" />
              Research Only
            </div>
            <p className="text-[11px] text-slate-400 leading-snug">
              Understand the evidence &amp; risk before taking any position.
            </p>
          </div>
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="w-64 bg-[#080d17]/95 backdrop-blur-xl border-r border-white/[0.08] flex flex-col">
            <div className="p-4 flex items-center justify-between border-b border-white/[0.06]">
              <div className="flex items-center gap-2">
                <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-sky-400 to-indigo-500 flex items-center justify-center">
                  <Sparkles className="w-3.5 h-3.5 text-slate-950" />
                </div>
                <span className="font-bold text-sm text-white">Macro-to-Micro Lab</span>
              </div>
              <button
                onClick={() => setMobileOpen(false)}
                aria-label="Close navigation"
                className="p-1.5 rounded-lg text-slate-300 hover:bg-white/[0.06] hover:text-white"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <nav className="flex-1 overflow-y-auto p-3 space-y-1">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                const active = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => setMobileOpen(false)}
                    className={`flex items-center gap-2.5 px-3 py-2.5 rounded-xl text-xs font-medium ${
                      active
                        ? "bg-sky-500/15 text-sky-300 border border-sky-400/25"
                        : "text-slate-300 hover:bg-white/[0.04]"
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                    <span>{item.label}</span>
                  </Link>
                );
              })}
            </nav>
          </div>
          <div
            className="flex-1 bg-black/70 backdrop-blur-sm"
            onClick={() => setMobileOpen(false)}
          />
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-16 border-b border-white/[0.07] bg-[#080d17]/70 backdrop-blur-xl px-4 md:px-6 flex items-center justify-between gap-3 sticky top-0 z-30">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileOpen(true)}
              aria-label="Open navigation"
              className="lg:hidden p-2 rounded-xl border border-white/[0.1] bg-white/[0.04] text-slate-200 hover:bg-white/[0.08]"
            >
              <Menu className="w-4 h-4" />
            </button>

            <div className="flex items-center gap-2 text-[11px] font-mono">
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-yellow-500/10 text-yellow-300 border border-yellow-400/25 shadow-[0_0_12px_-4px_rgba(234,179,8,0.45)]">
                <span className="w-1.5 h-1.5 rounded-full bg-yellow-400" />
                XAUUSD
              </span>
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-sky-500/10 text-sky-300 border border-sky-400/25 shadow-[0_0_12px_-4px_rgba(56,189,248,0.45)]">
                <span className="w-1.5 h-1.5 rounded-full bg-sky-400" />
                NAS100
              </span>
            </div>
          </div>

          <div className="flex items-center gap-2.5 text-xs">
            <div className="flex items-center gap-2 font-mono text-slate-200 bg-white/[0.04] border border-white/[0.09] px-3 py-1.5 rounded-full tabular-nums">
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
                <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-400" />
              </span>
              <span className="text-sky-400 font-semibold">BDT</span>
              <span className="text-slate-200">{dhakaTime || "Asia/Dhaka"}</span>
            </div>

            <Link
              href="/sources"
              className="hidden sm:inline-flex items-center gap-1.5 text-[11px] font-mono px-3 py-1.5 rounded-full border border-white/[0.09] bg-white/[0.04] text-slate-300 hover:text-white hover:border-sky-400/35 hover:bg-sky-500/10 transition-all"
            >
              <Activity className="w-3.5 h-3.5 text-emerald-400" />
              API Status
            </Link>
          </div>
        </header>

        <main className="flex-1 p-4 md:p-6 lg:p-7 max-w-7xl w-full mx-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
