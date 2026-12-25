"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity,
  BarChart3,
  BookOpen,
  Bot,
  Calendar,
  Compass,
  Database,
  GitCompare,
  GraduationCap,
  History,
  Layers,
  LayoutDashboard,
  Menu,
  Scale,
  Search,
  Settings,
  Sparkles,
  TrendingUp,
  X,
} from "lucide-react";
import { formatDhakaNow } from "@/lib/api";

const NAV_ITEMS = [
  { href: "/", label: "1. Market Dashboard", icon: LayoutDashboard },
  { href: "/macro", label: "2. Macro Terminal", icon: Compass },
  { href: "/calendar", label: "3. Calendar & News", icon: Calendar },
  { href: "/forecasting", label: "4. Probability Engine", icon: Sparkles },
  { href: "/xauusd", label: "5. XAUUSD Terminal", icon: TrendingUp },
  { href: "/nas100", label: "6. NAS100 Terminal", icon: Activity },
  { href: "/microstructure", label: "7. Microstructure", icon: Layers },
  { href: "/cross-market", label: "8. Cross-Market", icon: GitCompare },
  { href: "/positioning", label: "9. Positioning & COT", icon: Scale },
  { href: "/backtesting", label: "10. Backtesting Lab", icon: History },
  { href: "/assistant", label: "11. AI Assistant", icon: Bot },
  { href: "/academy", label: "12. AI Academy", icon: GraduationCap },
  { href: "/journal", label: "13. Research Journal", icon: BookOpen },
  { href: "/performance", label: "14. Model Accuracy", icon: BarChart3 },
  { href: "/sources", label: "15. Sources & Health", icon: Database },
  { href: "/settings", label: "16. Settings", icon: Settings },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [dhakaTime, setDhakaTime] = useState<string>("");
  const [searchTerm, setSearchTerm] = useState("");
  const [activeAsset, setActiveAsset] = useState<"XAUUSD" | "NAS100">("XAUUSD");

  useEffect(() => {
    setDhakaTime(formatDhakaNow());
    const timer = setInterval(() => setDhakaTime(formatDhakaNow()), 1000);
    return () => clearInterval(timer);
  }, []);

  const filteredNav = NAV_ITEMS.filter((item) =>
    item.label.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="min-h-screen flex bg-terminal-bg text-slate-100">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:flex-col w-64 border-r border-terminal-border bg-terminal-surface shrink-0">
        <div className="p-4 border-b border-terminal-border">
          <div className="text-xs font-mono tracking-widest text-terminal-accent uppercase">
            Institutional Research Lab
          </div>
          <div className="text-base font-bold text-white mt-0.5">
            Macro-to-Micro Lab
          </div>
          <p className="text-[11px] text-slate-400 mt-1">
            Understand the evidence. Become your own analyst.
          </p>
        </div>

        <div className="p-3 border-b border-terminal-border">
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-2.5" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Filter modules..."
              className="w-full bg-terminal-bg border border-terminal-border rounded px-8 py-1.5 text-xs text-slate-200 placeholder:text-slate-500 focus:outline-none focus:border-terminal-accent"
            />
          </div>
        </div>

        <nav className="flex-1 overflow-y-auto p-2 space-y-0.5">
          {filteredNav.map((item) => {
            const Icon = item.icon;
            const active = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-2.5 px-3 py-2 rounded text-xs font-medium transition-colors ${
                  active
                    ? "bg-terminal-elevated text-terminal-accent border border-terminal-border"
                    : "text-slate-300 hover:bg-terminal-elevated/60 hover:text-white"
                }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span className="truncate">{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="p-3 border-t border-terminal-border text-[11px] text-slate-400">
          <div className="font-mono text-slate-300">Research & Education Only</div>
          <div>No automated trade execution.</div>
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="w-72 bg-terminal-surface border-r border-terminal-border flex flex-col">
            <div className="p-4 flex items-center justify-between border-b border-terminal-border">
              <span className="font-bold text-sm text-white">Macro-to-Micro Lab</span>
              <button
                onClick={() => setMobileOpen(false)}
                aria-label="Close navigation"
                className="p-1 text-slate-300 hover:text-white"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <nav className="flex-1 overflow-y-auto p-2 space-y-1">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                const active = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => setMobileOpen(false)}
                    className={`flex items-center gap-2.5 px-3 py-2 rounded text-xs font-medium ${
                      active
                        ? "bg-terminal-elevated text-terminal-accent"
                        : "text-slate-300 hover:bg-terminal-elevated/60"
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
            className="flex-1 bg-black/60"
            onClick={() => setMobileOpen(false)}
          />
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-14 border-b border-terminal-border bg-terminal-surface/90 backdrop-blur px-4 flex items-center justify-between gap-3 sticky top-0 z-30">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileOpen(true)}
              aria-label="Open navigation"
              className="lg:hidden p-1.5 rounded border border-terminal-border text-slate-300"
            >
              <Menu className="w-4 h-4" />
            </button>
            <div className="flex items-center gap-1 bg-terminal-bg border border-terminal-border rounded p-0.5">
              {(["XAUUSD", "NAS100"] as const).map((sym) => (
                <Link
                  key={sym}
                  href={sym === "XAUUSD" ? "/xauusd" : "/nas100"}
                  onClick={() => setActiveAsset(sym)}
                  className={`px-2.5 py-1 rounded text-xs font-mono font-semibold transition-colors ${
                    activeAsset === sym
                      ? sym === "XAUUSD"
                        ? "bg-yellow-500/20 text-yellow-300"
                        : "bg-blue-500/20 text-blue-300"
                      : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  {sym}
                </Link>
              ))}
            </div>
          </div>

          <div className="flex items-center gap-4 text-xs">
            <div className="hidden sm:flex items-center gap-2 font-mono text-slate-300 bg-terminal-bg border border-terminal-border px-2.5 py-1 rounded tabular-nums">
              <span className="text-terminal-accent">BDT</span>
              <span>{dhakaTime || "Loading Asia/Dhaka..."}</span>
            </div>
            <Link
              href="/sources"
              className="text-[11px] font-mono px-2.5 py-1 rounded border border-terminal-border bg-terminal-elevated text-slate-300 hover:text-white"
            >
              Data Health
            </Link>
          </div>
        </header>

        <main className="flex-1 p-4 md:p-6 max-w-7xl w-full mx-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
