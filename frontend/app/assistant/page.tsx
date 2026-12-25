"use client";

import React, { useState } from "react";
import { apiRequest } from "@/lib/api";
import { CategoryTag, SectionCard, SetupStateBanner } from "@/components/common/TerminalUI";

const EXAMPLE_QUESTIONS = [
  "Why is gold rising despite stronger US data?",
  "What does a rising 2-year yield indicate for XAUUSD and NAS100?",
  "Why did the market reverse after CPI?",
  "What should I monitor before NFP?",
];

export default function AIAssistantPage() {
  const [question, setQuestion] = useState(EXAMPLE_QUESTIONS[0]);
  const [instrument, setInstrument] = useState("XAUUSD");
  const [response, setResponse] = useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = useState(false);

  const askAssistant = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await apiRequest<Record<string, unknown>>("/assistant/ask", {
        method: "POST",
        body: JSON.stringify({ question, instrument }),
      });
      setResponse(res);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl md:text-2xl font-bold text-white">
          AI Research Assistant (Gemini Backend)
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Grounded in verified database observations and timestamps. Strictly separates Facts from Interpretation and never gives trade signals.
        </p>
      </div>

      <SectionCard title="Ask a Macro or Market-Structure Question" badge={<CategoryTag kind="EXPLANATION" />}>
        <div className="flex flex-wrap gap-2 mb-3">
          {EXAMPLE_QUESTIONS.map((q) => (
            <button
              key={q}
              type="button"
              onClick={() => setQuestion(q)}
              className="text-[11px] px-2.5 py-1 rounded bg-terminal-bg border border-terminal-border text-slate-300 hover:border-terminal-accent"
            >
              {q}
            </button>
          ))}
        </div>

        <form onSubmit={askAssistant} className="space-y-3 text-xs">
          <div className="flex gap-3">
            <select
              value={instrument}
              onChange={(e) => setInstrument(e.target.value)}
              className="bg-terminal-bg border border-terminal-border rounded px-3 py-2 text-white font-mono"
            >
              <option value="XAUUSD">XAUUSD</option>
              <option value="NAS100">NAS100</option>
            </select>
            <input
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              className="flex-1 bg-terminal-bg border border-terminal-border rounded px-3 py-2 text-white"
              placeholder="Ask why a market is moving or what mechanism connects two indicators..."
            />
            <button
              type="submit"
              disabled={loading}
              className="px-4 py-2 rounded bg-terminal-accent text-slate-950 font-semibold"
            >
              {loading ? "Analyzing..." : "Analyze"}
            </button>
          </div>
        </form>
      </SectionCard>

      {response && response.status === "SETUP_REQUIRED" && (
        <SetupStateBanner
          title="Gemini API Key Required"
          detail={String(response.message)}
          envVar="GEMINI_API_KEY"
        />
      )}

      {response && response.status === "OK" && (
        <SectionCard title="Structured Research Output" badge={<CategoryTag kind="EXPLANATION" />}>
          <pre className="text-xs font-mono bg-terminal-bg border border-terminal-border p-4 rounded overflow-x-auto text-slate-200">
            {JSON.stringify(response.result, null, 2)}
          </pre>
        </SectionCard>
      )}
    </div>
  );
}
