"use client";

import React, { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";
import { SectionCard } from "@/components/common/TerminalUI";

export default function SettingsPage() {
  const [timezone, setTimezone] = useState("Asia/Dhaka");
  const [defaultInstrument, setDefaultInstrument] = useState("XAUUSD");
  const [hideAi, setHideAi] = useState(true);
  const [savedMsg, setSavedMsg] = useState<string | null>(null);

  useEffect(() => {
    apiRequest<{ preferences: { timezone: string; default_instrument: string; hide_ai_conclusion_default: boolean } }>("/settings")
      .then((res) => {
        setTimezone(res.preferences.timezone);
        setDefaultInstrument(res.preferences.default_instrument);
        setHideAi(res.preferences.hide_ai_conclusion_default);
      })
      .catch(() => {});
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavedMsg(null);
    await apiRequest("/settings", {
      method: "PUT",
      body: JSON.stringify({
        timezone,
        default_instrument: defaultInstrument,
        hide_ai_conclusion_default: hideAi,
      }),
    });
    setSavedMsg("Settings saved to database.");
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl md:text-2xl font-bold text-white">Application Settings</h1>
        <p className="text-xs text-slate-400 mt-1">
          Internal storage is always UTC. Choose your display timezone (default Asia/Dhaka) and analyst learning preferences.
        </p>
      </div>

      <SectionCard title="Display & Analyst Preferences">
        <form onSubmit={handleSave} className="space-y-4 text-xs max-w-lg">
          <div>
            <label className="block text-slate-400 mb-1">Display Timezone (IANA)</label>
            <select value={timezone} onChange={(e) => setTimezone(e.target.value)} className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-2 text-white font-mono">
              <option value="Asia/Dhaka">Asia/Dhaka (UTC+6)</option>
              <option value="UTC">UTC</option>
              <option value="America/New_York">America/New_York (ET)</option>
              <option value="Europe/London">Europe/London (GMT/BST)</option>
            </select>
          </div>
          <div>
            <label className="block text-slate-400 mb-1">Primary Focus Instrument</label>
            <select value={defaultInstrument} onChange={(e) => setDefaultInstrument(e.target.value)} className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-2 text-white font-mono">
              <option value="XAUUSD">XAUUSD (Gold)</option>
              <option value="NAS100">NAS100 (Nasdaq-100)</option>
            </select>
          </div>
          <label className="flex items-center gap-2 text-slate-200">
            <input type="checkbox" checked={hideAi} onChange={(e) => setHideAi(e.target.checked)} />
            Enable HIDE AI CONCLUSION mode by default in AI Trading Academy
          </label>
          {savedMsg && <div className="text-emerald-300 font-mono">{savedMsg}</div>}
          <button type="submit" className="px-4 py-2 rounded bg-terminal-accent text-slate-950 font-semibold">
            Save Preferences
          </button>
        </form>
      </SectionCard>
    </div>
  );
}
