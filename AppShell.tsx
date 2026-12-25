"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BookOpen,
  Bot,
  Calendar,
  Compass,
  GraduationCap,
  Menu,
  Settings,
  X,
} from "lucide-react";
import { formatDhakaNow } from "@/lib/api";

const NAV_ITEMS = [
  { href: "/", label: "Economic Calendar", icon: Calendar },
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
    <div className="min-h-screen flex bg-terminal-bg text-slate-100">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:flex-col w-60 border-r border-terminal-border bg-terminal-surface shrink-0">
        <div className="p-4 border-b border-terminal-border">
          <div className="text-[11px] font-mono tracking-widest text-terminal-accent uppercase">
            Macro News &amp; AI Research
          </div>
          <div className="text-base font-bold text-white mt-0.5">
            Macro-to-Micro Lab
          </div>
          <p className="text-[11px] text-slate-400 mt-1">
            XAUUSD &amp; NAS100 Research Desk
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
                className={`flex items-center gap-2.5 px-3 py-2.5 rounded-md text-xs font-medium transition-colors ${
                  active
                    ? "bg-terminal-elevated text-terminal-accent border border-terminal-border"
                    : "text-slate-300 hover:bg-terminal-elevated/60 hover:text-white"
                }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="p-3 border-t border-terminal-border text-[11px] text-slate-400">
          <div className="font-mono text-slate-300">Research Only</div>
          <div>Understand the evidence before trading.</div>
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="w-64 bg-terminal-surface border-r border-terminal-border flex flex-col">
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
            <nav className="flex-1 overflow-y-auto p-3 space-y-1">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                const active = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => setMobileOpen(false)}
                    className={`flex items-center gap-2.5 px-3 py-2.5 rounded-md text-xs font-medium ${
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
          <div className="flex-1 bg-black/60" onClick={() => setMobileOpen(false)} />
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
            <div className="flex items-center gap-2 text-xs font-mono">
              <span className="px-2 py-0.5 rounded bg-yellow-500/15 text-yellow-300 border border-yellow-500/30">
                XAUUSD
              </span>
              <span className="px-2 py-0.5 rounded bg-blue-500/15 text-blue-300 border border-blue-500/30">
                NAS100
              </span>
            </div>
          </div>

          <div className="flex items-center gap-3 text-xs">
            <div className="flex items-center gap-2 font-mono text-slate-300 bg-terminal-bg border border-terminal-border px-2.5 py-1 rounded tabular-nums">
              <span className="text-terminal-accent">BDT</span>
              <span>{dhakaTime || "Asia/Dhaka"}</span>
            </div>
            <Link
              href="/sources"
              className="hidden sm:inline-block text-[11px] font-mono px-2.5 py-1 rounded border border-terminal-border bg-terminal-elevated text-slate-300 hover:text-white"
            >
              API Status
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
