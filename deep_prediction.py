"""One-Click Deep Research News Prediction Engine powered by Gemini + Live FRED Macro Context."""

from typing import Any, Dict, List, Optional
import json
import re
import httpx

from app.core.config import get_settings
from app.forecasting.probability import normalize_probabilities
from app.providers.registry import provider_registry
from app.utils.timezone import utc_now


DEEP_PREDICTION_SYSTEM_PROMPT = """You are an elite institutional macroeconomic analyst and quantitative researcher specializing in XAUUSD (Gold) and NAS100 (Nasdaq-100).

The trader clicked "Prediction" on an upcoming or recent economic calendar event.
Your job is to perform a thorough, honest, evidence-based deep research briefing so the trader understands:
- WHY this event matters right now.
- WHAT economists, markets, and bond yields have already priced in.
- WHAT the probability distribution of outcomes is (must sum to 100%).
- HOW XAUUSD (Gold) and NAS100 are likely to react across 0-30m, Intraday, and 1-5 days — and WHY an initial spike could reverse.
- WHICH evidence supports vs contradicts the baseline view, plus clear invalidation conditions.

STRICT RULES:
1. Never give buy/sell orders or invent numerical price targets.
2. Clearly separate verified facts from analytical interpretation and mark forecasts as EXPERIMENTAL.
3. All probability objects MUST sum to 100.
4. Output ONLY valid JSON (no markdown fences, no commentary outside JSON) with the exact schema requested.
"""


def _extract_json_block(text: str) -> Dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(cleaned[start : end + 1])
        raise


async def _gather_live_macro_snapshot() -> List[Dict[str, Any]]:
    """Pull key latest FRED macro readings automatically when FRED_API_KEY is configured."""
    if not provider_registry.fred.is_configured():
        return []
    key_series = [
        ("DGS2", "US 2Y Treasury Yield (%)"),
        ("DGS10", "US 10Y Treasury Yield (%)"),
        ("DFII10", "US 10Y Real Yield TIPS (%)"),
        ("CPIAUCSL", "US Headline CPI Index"),
        ("UNRATE", "US Unemployment Rate (%)"),
    ]
    snapshot: List[Dict[str, Any]] = []
    for sid, label in key_series:
        resp = await provider_registry.fred.fetch_series_observations(sid, limit=2)
        if resp.status == "OK" and resp.data and resp.data.get("observations"):
            obs = resp.data["observations"]
            snapshot.append(
                {
                    "series_id": sid,
                    "name": label,
                    "latest_value": obs[0]["value"],
                    "latest_date": obs[0]["date"],
                    "previous_value": obs[1]["value"] if len(obs) > 1 else None,
                    "source": "FRED",
                }
            )
    return snapshot


async def run_deep_event_prediction(
    *,
    title: str,
    currency: str,
    impact: str,
    scheduled_time_local: str,
    forecast: str = "",
    previous: str = "",
    actual: str = "",
) -> Dict[str, Any]:
    """
    Execute a deep research prediction for a clicked Forex Factory calendar event.
    Uses live FRED context + Gemini 3.x (with Google Search grounding if available,
    falling back cleanly to fast structured JSON mode).
    """
    settings = get_settings()
    if not settings.GEMINI_API_KEY:
        return {
            "status": "SETUP_REQUIRED",
            "message": "GEMINI_API_KEY is not configured in backend environment variables.",
            "generated_at_utc": utc_now().isoformat(),
        }

    macro_snapshot = await _gather_live_macro_snapshot()

    user_prompt = f"""Perform a deep macroeconomic and market-reaction research briefing for this economic calendar event:

EVENT: {title}
CURRENCY: {currency}
IMPACT: {impact}
SCHEDULED TIME (Asia/Dhaka): {scheduled_time_local}
CONSENSUS / FORECAST: {forecast or "Not published"}
PREVIOUS: {previous or "Not published"}
ACTUAL (if released): {actual or "Not released yet"}

LIVE VERIFIED FRED MACRO CONTEXT (retrieved right now):
{json.dumps(macro_snapshot, indent=2)}

Return ONLY a single valid JSON object with these exact keys:
{{
  "executive_summary": "2-3 sentence institutional summary of why this release matters right now.",
  "simple_explanation": "Beginner-friendly 2-sentence explanation of what this indicator measures.",
  "what_is_priced_in": "What bond markets, USD, and consensus expectations already reflect.",
  "event_outcome_probabilities": {{
    "Above Expectations": 34,
    "In Line": 33,
    "Below Expectations": 33
  }},
  "xauusd_reaction": {{
    "probabilities": {{"Bullish": 34, "Bearish": 33, "Neutral/Mixed": 33}},
    "key_drivers": ["driver 1", "driver 2", "driver 3"],
    "immediate_0_30m": "Expected 0-30 minute reaction mechanism.",
    "intraday": "Remainder of session dynamics.",
    "short_term_1_5d": "1-5 trading day follow-through considerations.",
    "reversal_risk": "Specific reason the initial move could whip or reverse."
  }},
  "nas100_reaction": {{
    "probabilities": {{"Bullish": 34, "Bearish": 33, "Neutral/Mixed": 33}},
    "key_drivers": ["driver 1", "driver 2", "driver 3"],
    "immediate_0_30m": "Expected 0-30 minute reaction mechanism.",
    "intraday": "Remainder of session dynamics.",
    "short_term_1_5d": "1-5 trading day follow-through considerations.",
    "reversal_risk": "Specific reason the initial move could whip or reverse."
  }},
  "scenarios": [
    {{
      "name": "Most Likely Scenario",
      "outcome": "What prints",
      "usd_and_yields": "Expected DXY and US 2Y/10Y response",
      "gold_response": "Expected XAUUSD behavior",
      "nas100_response": "Expected NAS100 behavior",
      "invalidation": "What invalidates this scenario"
    }},
    {{
      "name": "Hawkish / Hotter Surprise",
      "outcome": "What prints",
      "usd_and_yields": "Expected DXY and US 2Y/10Y response",
      "gold_response": "Expected XAUUSD behavior",
      "nas100_response": "Expected NAS100 behavior",
      "invalidation": "What invalidates this scenario"
    }},
    {{
      "name": "Dovish / Cooler Surprise",
      "outcome": "What prints",
      "usd_and_yields": "Expected DXY and US 2Y/10Y response",
      "gold_response": "Expected XAUUSD behavior",
      "nas100_response": "Expected NAS100 behavior",
      "invalidation": "What invalidates this scenario"
    }}
  ],
  "supporting_evidence": ["evidence 1", "evidence 2"],
  "contradictory_evidence": ["counter-evidence 1", "counter-evidence 2"],
  "analyst_checklist": ["Specific thing to watch right at release 1", "Thing 2", "Thing 3"],
  "uncertainty_note": "Honest note on uncertainty and what data is unavailable."
}}
"""

    model_name = settings.GEMINI_MODEL.strip()
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model_name}:generateContent"
    )

    # Gemini 3.8+ Flash: omit deprecated temperature; use LOW thinking for fast, reliable responses.
    # Attempt 1: Google Search grounding + LOW thinking.
    # Attempt 2: Pure JSON mode + LOW thinking (fallback if Search Grounding is unavailable on plan).
    # Attempt 3: Minimal payload without thinkingConfig (fallback for older/other model IDs).
    payloads = [
        {
            "system_instruction": {"parts": [{"text": DEEP_PREDICTION_SYSTEM_PROMPT}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "tools": [{"google_search": {}}],
            "generationConfig": {"thinkingConfig": {"thinkingLevel": "LOW"}},
        },
        {
            "system_instruction": {"parts": [{"text": DEEP_PREDICTION_SYSTEM_PROMPT}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "thinkingConfig": {"thinkingLevel": "LOW"},
            },
        },
        {
            "system_instruction": {"parts": [{"text": DEEP_PREDICTION_SYSTEM_PROMPT}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"},
        },
    ]

    last_error: Optional[str] = None
    body: Optional[Dict[str, Any]] = None
    used_search_grounding = False

    async with httpx.AsyncClient(timeout=120.0) as client:
        for idx, pl in enumerate(payloads):
            try:
                resp = await client.post(
                    url,
                    params={"key": settings.GEMINI_API_KEY},
                    json=pl,
                    headers={"Content-Type": "application/json"},
                )
                if resp.status_code >= 400:
                    last_error = f"HTTP {resp.status_code}: {resp.text[:300]}"
                    continue
                body = resp.json()
                used_search_grounding = idx == 0
                break
            except Exception as exc:
                last_error = f"{type(exc).__name__}: {exc}"

    if body is None:
        return {
            "status": "ERROR",
            "message": (
                f"Gemini Deep Research request failed ({last_error}). "
                "Verify your GEMINI_API_KEY and GEMINI_MODEL in Render Environment Variables."
            ),
            "generated_at_utc": utc_now().isoformat(),
        }

    try:
        candidate = body["candidates"][0]
        raw_text = "".join(
            part.get("text", "") for part in candidate["content"]["parts"]
        )
        parsed = _extract_json_block(raw_text)

        # Enforce exact 100.00% normalization on every probability block
        if isinstance(parsed.get("event_outcome_probabilities"), dict):
            parsed["event_outcome_probabilities"] = normalize_probabilities(
                parsed["event_outcome_probabilities"], expect_percent_scale=False
            )
        if isinstance(parsed.get("xauusd_reaction", {}).get("probabilities"), dict):
            parsed["xauusd_reaction"]["probabilities"] = normalize_probabilities(
                parsed["xauusd_reaction"]["probabilities"], expect_percent_scale=False
            )
        if isinstance(parsed.get("nas100_reaction", {}).get("probabilities"), dict):
            parsed["nas100_reaction"]["probabilities"] = normalize_probabilities(
                parsed["nas100_reaction"]["probabilities"], expect_percent_scale=False
            )

        # Extract any live web citations from Gemini Search Grounding metadata
        grounding_sources: List[Dict[str, str]] = []
        gm = candidate.get("groundingMetadata", {})
        for chunk in gm.get("groundingChunks", []):
            web = chunk.get("web")
            if web and web.get("uri"):
                grounding_sources.append(
                    {"title": web.get("title") or web["uri"], "url": web["uri"]}
                )

        return {
            "status": "OK",
            "model_status": "EXPERIMENTAL",
            "model_used": model_name,
            "web_search_grounded": used_search_grounding,
            "fred_context_used": macro_snapshot,
            "grounding_sources": grounding_sources,
            "generated_at_utc": utc_now().isoformat(),
            "prediction": parsed,
        }
    except Exception as exc:
        return {
            "status": "ERROR",
            "message": f"Failed to parse structured prediction output: {type(exc).__name__}: {exc}",
            "generated_at_utc": utc_now().isoformat(),
        }
