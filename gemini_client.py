"""Secure backend-only Gemini API client enforcing structured JSON output and grounding."""

from typing import Any, Dict, List
import json
import httpx

from app.core.config import get_settings
from app.utils.timezone import utc_now


RESEARCH_ASSISTANT_SYSTEM_PROMPT = """You are the Macro-to-Micro Intelligence Lab AI Research Assistant and Teacher.
Your user is an intermediate discretionary trader focused on XAUUSD (Gold) and NAS100 (Nasdaq-100).

STRICT RULES:
1. NEVER make trading decisions, give buy/sell signals, or invent numerical price targets.
2. NEVER invent or fabricate unavailable market prices, economic figures, or timestamps.
3. Rely ONLY on the verified context provided in the prompt; if live data is missing, state that explicitly.
4. Clearly separate VERIFIED FACTS from INTERPRETATION.
5. Always explain the economic transmission mechanism, provide alternative explanations, and highlight uncertainty.
6. Return valid JSON matching the exact requested schema.
"""


class GeminiResearchClient:
    """Backend-only Gemini client. API keys never leave the server."""

    async def _call_gemini_json(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        settings = get_settings()
        if not settings.GEMINI_API_KEY:
            return {
                "status": "SETUP_REQUIRED",
                "message": (
                    "GEMINI_API_KEY is not configured in the backend .env file. "
                    "Add your Gemini API key to enable live AI research synthesis. See docs/API_SETUP.md."
                ),
                "generated_at_utc": utc_now().isoformat(),
            }

        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{settings.GEMINI_MODEL}:generateContent"
        )
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json",
            },
        }
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(
                    url,
                    params={"key": settings.GEMINI_API_KEY},
                    json=payload,
                    headers={"Content-Type": "application/json"},
                )
                resp.raise_for_status()
                body = resp.json()
            raw_text = body["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(raw_text)
            return {
                "status": "OK",
                "model_used": settings.GEMINI_MODEL,
                "generated_at_utc": utc_now().isoformat(),
                "result": parsed,
            }
        except Exception as exc:
            return {
                "status": "ERROR",
                "message": f"Gemini API request failed: {exc}",
                "generated_at_utc": utc_now().isoformat(),
            }

    async def answer_research_question(
        self,
        question: str,
        instrument: str,
        verified_context: Dict[str, Any],
    ) -> Dict[str, Any]:
        prompt = (
            f"User Question: {question}\n"
            f"Primary Instrument Focus: {instrument}\n"
            f"Verified Application Context (JSON with timestamps):\n"
            f"{json.dumps(verified_context, indent=2, default=str)}\n\n"
            "Return JSON with keys:\n"
            "- verified_facts: array of {fact: string, source: string, timestamp_utc: string}\n"
            "- economic_mechanism: string\n"
            "- interpretation: string (explicitly labeled as analytical interpretation, not fact)\n"
            "- alternative_explanations: array of strings\n"
            "- uncertainty_and_data_gaps: string\n"
            "- what_to_monitor_next: array of strings\n"
        )
        return await self._call_gemini_json(RESEARCH_ASSISTANT_SYSTEM_PROMPT, prompt)

    async def evaluate_hide_ai_hypothesis(
        self,
        scenario_title: str,
        evidence_facts: List[str],
        user_hypothesis: str,
    ) -> Dict[str, Any]:
        """Evaluate the user's independent reasoning BEFORE/AFTER revealing AI analysis."""
        settings = get_settings()
        if not settings.GEMINI_API_KEY:
            # Deterministic rubric-based fallback so the Hide-AI-Conclusion learning workflow works even offline
            text_l = user_hypothesis.lower()
            criteria = {
                "mentions_macro_mechanism": any(
                    w in text_l for w in ["yield", "real yield", "dxy", "fed", "inflation", "liquidity", "discount", "rate"]
                ),
                "considers_priced_in_expectations": any(
                    w in text_l for w in ["priced", "consensus", "expectation", "surprise", "revision"]
                ),
                "acknowledges_counter_evidence_or_risk": any(
                    w in text_l for w in ["however", "risk", "invalidation", "reverse", "contradict", "unless", "alternative"]
                ),
                "uses_probabilistic_thinking": any(
                    w in text_l for w in ["probabilit", "scenario", "likely", "%", "uncertain", "if "]
                ),
            }
            score = int((sum(1 for v in criteria.values() if v) / len(criteria)) * 100)
            strengths = [k.replace("_", " ").capitalize() for k, v in criteria.items() if v]
            gaps = [k.replace("_", " ").capitalize() for k, v in criteria.items() if not v]
            return {
                "status": "OK_RUBRIC_FALLBACK",
                "model_used": "deterministic-reasoning-rubric (set GEMINI_API_KEY for full AI coaching)",
                "generated_at_utc": utc_now().isoformat(),
                "result": {
                    "reasoning_quality_score": score,
                    "strengths": strengths or ["Submitted an independent hypothesis before viewing AI analysis."],
                    "blind_spots": gaps,
                    "coaching_feedback": (
                        "Strong institutional reasoning evaluates the transmission mechanism, what is already priced in, "
                        "contradictory evidence, and explicit invalidation conditions — independent of whether a single directional guess wins."
                    ),
                },
            }

        prompt = (
            f"Scenario: {scenario_title}\n"
            f"Verified Evidence:\n{json.dumps(evidence_facts, indent=2)}\n\n"
            f"Trader's Independent Hypothesis:\n{user_hypothesis}\n\n"
            "Evaluate the QUALITY OF REASONING (not just directional correctness). Return JSON:\n"
            "- reasoning_quality_score: integer 0-100\n"
            "- strengths: array of strings\n"
            "- blind_spots: array of strings\n"
            "- evidence_alignment: string\n"
            "- coaching_feedback: string\n"
        )
        return await self._call_gemini_json(RESEARCH_ASSISTANT_SYSTEM_PROMPT, prompt)


gemini_client = GeminiResearchClient()
