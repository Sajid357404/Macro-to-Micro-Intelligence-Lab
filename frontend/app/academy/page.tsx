"use client";

import React, { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";
import { AcademyModule } from "@/types";
import { CategoryTag, SectionCard } from "@/components/common/TerminalUI";

export default function AcademyPage() {
  const [modules, setModules] = useState<AcademyModule[]>([]);
  const [activeSlug, setActiveSlug] = useState<string>("");
  const [hypothesis, setHypothesis] = useState("");
  const [evalResult, setEvalResult] = useState<{
    evaluation: { result?: { reasoning_quality_score?: number; strengths?: string[]; blind_spots?: string[]; coaching_feedback?: string } };
    unlocked_reference_ai_conclusion: string;
  } | null>(null);
  const [quizAnswers, setQuizAnswers] = useState<Record<string, number>>({});

  useEffect(() => {
    apiRequest<{ modules: AcademyModule[] }>("/academy/modules").then((res) => {
      setModules(res.modules);
      if (res.modules.length > 0) setActiveSlug(res.modules[0].slug);
    });
  }, []);

  const current = modules.find((m) => m.slug === activeSlug);

  const submitHideAI = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!current) return;
    const res = await apiRequest<typeof evalResult>("/academy/hide-ai-evaluate", {
      method: "POST",
      body: JSON.stringify({
        module_slug: current.slug,
        user_hypothesis: hypothesis,
      }),
    });
    setEvalResult(res);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl md:text-2xl font-bold text-white">
          AI Trading Academy — Become Your Own Analyst
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          3-Level explanations, interactive quizzes, flashcards, and the HIDE AI CONCLUSION reasoning trainer.
        </p>
      </div>

      <div className="flex flex-wrap gap-2">
        {modules.map((m) => (
          <button
            key={m.slug}
            onClick={() => {
              setActiveSlug(m.slug);
              setEvalResult(null);
              setHypothesis("");
            }}
            className={`px-3 py-1.5 rounded text-xs border ${
              activeSlug === m.slug
                ? "bg-terminal-accent/20 border-terminal-accent text-terminal-accent"
                : "bg-terminal-surface border-terminal-border text-slate-300"
            }`}
          >
            {m.title}
          </button>
        ))}
      </div>

      {current && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 text-xs">
            <SectionCard title="Level 1 — Simple Explanation" badge={<CategoryTag kind="EXPLANATION" />}>
              <p className="text-slate-300 leading-relaxed">{current.level_1_simple}</p>
            </SectionCard>
            <SectionCard title="Level 2 — Professional Explanation" badge={<CategoryTag kind="EXPLANATION" />}>
              <p className="text-slate-300 leading-relaxed">{current.level_2_professional}</p>
            </SectionCard>
            <SectionCard title="Level 3 — Analyst Thinking" badge={<CategoryTag kind="FACT" />}>
              <p className="text-slate-200 leading-relaxed">{current.level_3_analyst_thinking}</p>
            </SectionCard>
          </div>

          {/* HIDE AI CONCLUSION */}
          <SectionCard
            title="HIDE AI CONCLUSION — Independent Hypothesis Trainer"
            subtitle="Write your own reasoning first. The AI conclusion stays hidden until you submit, and your reasoning quality is graded against evidence."
            badge={<CategoryTag kind="EXPERIMENTAL" />}
          >
            <div className="p-3 rounded bg-terminal-bg border border-terminal-border text-xs text-slate-200 mb-3">
              {current.hide_ai_exercise.prompt}
            </div>
            <form onSubmit={submitHideAI} className="space-y-3 text-xs">
              <textarea
                rows={4}
                required
                minLength={15}
                value={hypothesis}
                onChange={(e) => setHypothesis(e.target.value)}
                placeholder="Explain the transmission mechanism, what may already be priced in, contradictory evidence, and invalidation..."
                className="w-full bg-terminal-bg border border-terminal-border rounded p-3 text-white"
              />
              <button
                type="submit"
                className="px-4 py-2 rounded bg-terminal-accent text-slate-950 font-semibold"
              >
                Submit Hypothesis &amp; Reveal AI Comparison
              </button>
            </form>

            {evalResult && (
              <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                <div className="p-3.5 rounded bg-emerald-950/25 border border-emerald-500/30 space-y-2">
                  <div className="font-mono font-bold text-emerald-300">
                    Reasoning Quality Score: {evalResult.evaluation.result?.reasoning_quality_score ?? "—"} / 100
                  </div>
                  <p className="text-slate-200">{evalResult.evaluation.result?.coaching_feedback}</p>
                  {evalResult.evaluation.result?.blind_spots && evalResult.evaluation.result.blind_spots.length > 0 && (
                    <div className="text-amber-300">
                      <strong>Areas to strengthen:</strong> {evalResult.evaluation.result.blind_spots.join(", ")}
                    </div>
                  )}
                </div>
                <div className="p-3.5 rounded bg-terminal-bg border border-terminal-border space-y-1.5">
                  <div className="font-semibold text-terminal-accent">Unlocked Reference AI Analysis</div>
                  <p className="text-slate-300 leading-relaxed">{evalResult.unlocked_reference_ai_conclusion}</p>
                </div>
              </div>
            )}
          </SectionCard>

          {/* Quiz & Flashcards */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <SectionCard title="Knowledge Check Quiz">
              {current.quiz.map((q) => (
                <div key={q.id} className="space-y-2">
                  <div className="font-medium text-white">{q.question}</div>
                  {q.options.map((opt, idx) => (
                    <button
                      key={opt}
                      onClick={() => setQuizAnswers({ ...quizAnswers, [q.id]: idx })}
                      className={`block w-full text-left p-2 rounded border ${
                        quizAnswers[q.id] === idx
                          ? idx === q.correct_index
                            ? "border-emerald-500 bg-emerald-950/30 text-emerald-200"
                            : "border-rose-500 bg-rose-950/30 text-rose-200"
                          : "border-terminal-border bg-terminal-bg text-slate-300"
                      }`}
                    >
                      {opt}
                    </button>
                  ))}
                  {quizAnswers[q.id] !== undefined && (
                    <p className="text-slate-400 pt-1">{q.explanation}</p>
                  )}
                </div>
              ))}
            </SectionCard>

            <SectionCard title="Analyst Flashcards">
              <div className="space-y-3">
                {current.flashcards.map((fc, i) => (
                  <details key={i} className="p-3 rounded bg-terminal-bg border border-terminal-border">
                    <summary className="cursor-pointer font-medium text-white">{fc.front}</summary>
                    <p className="mt-2 text-slate-300">{fc.back}</p>
                  </details>
                ))}
              </div>
            </SectionCard>
          </div>
        </div>
      )}
    </div>
  );
}
