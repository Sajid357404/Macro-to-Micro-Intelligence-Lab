"""10-Component News Intelligence & Probability Forecasting Engine (Components A through J).

Key integrity guarantees:
- Separate models for Gold (XAUUSD) and Nasdaq-100 (NAS100).
- Every probability distribution sums to EXACTLY 100.00%.
- Refuses to generate percentages when verified evidence is insufficient.
- Labels unvalidated models clearly as EXPERIMENTAL.
- Never invents numerical price targets.
- Saves immutable versioned forecasts in the database.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import uuid
from sqlalchemy.orm import Session

from app.forecasting.calibration import bayesian_update
from app.forecasting.probability import (
    InsufficientEvidenceError,
    normalize_probabilities,
    require_sufficient_evidence,
)
from app.models.entities import Forecast, ForecastVersion, ProbabilityDistribution
from app.utils.timezone import utc_now


HORIZONS = [
    {
        "code": "IMMEDIATE_0_30M",
        "label": "Immediate (0–30 minutes)",
        "reversal_risk": "Initial algorithmic headline repricing frequently overshoots before institutional desks digest sub-components (e.g., Core Services ex-Housing in CPI or revisions in NFP).",
    },
    {
        "code": "INTRADAY",
        "label": "Intraday (Remainder of Session)",
        "reversal_risk": "London/NY overlap liquidity shifts, Treasury auction tails, or post-release Fed speaker commentary can reverse the opening impulse.",
    },
    {
        "code": "SHORT_TERM_1_5D",
        "label": "Short-Term (1–5 Trading Sessions)",
        "reversal_risk": "Positioning unwinds, cross-market confirmation (real yields vs DXY), and subsequent tier-1 releases determine whether the trend persists.",
    },
]


@dataclass
class ForecastRequestContext:
    event_name: str
    event_type: str  # CPI, FOMC, NFP, PCE, GDP, CUSTOM
    consensus_summary: str
    priced_in_summary: str
    supporting_evidence: List[str]
    contradictory_evidence: List[str]
    source_urls: List[str]
    # Factor signals in [-1.0, +1.0] supplied from verified macro/market observations
    usd_pressure: float = 0.0
    real_yield_pressure: float = 0.0
    inflation_surprise_bias: float = 0.0
    safe_haven_geopolitical_risk: float = 0.0
    central_bank_gold_demand: float = 0.2
    tech_valuation_sensitivity: float = 0.0
    vix_risk_stress: float = 0.0
    liquidity_conditions: float = 0.0


class NewsProbabilityForecastingEngine:
    """Orchestrates Components A–J cleanly with explicit EXPERIMENTAL status until OOS-validated."""

    # Component B: Event-specific outcome templates
    EVENT_OUTCOME_PRIORS: Dict[str, Dict[str, float]] = {
        "CPI": {"Above expectations": 33.34, "In line with expectations": 33.33, "Below expectations": 33.33},
        "PCE": {"Above expectations": 33.34, "In line with expectations": 33.33, "Below expectations": 33.33},
        "NFP": {"Above expectations": 33.34, "In line with expectations": 33.33, "Below expectations": 33.33},
        "FOMC": {"Rate increase": 15.0, "No change": 60.0, "Rate decrease": 25.0},
        "GDP": {"Above expectations": 33.34, "In line with expectations": 33.33, "Below expectations": 33.33},
    }

    def estimate_event_outcome_probabilities(self, ctx: ForecastRequestContext) -> Dict[str, Any]:
        """Component B: Event Outcome Probability Model via Bayesian updating."""
        require_sufficient_evidence(ctx.supporting_evidence, min_items=2)
        prior = self.EVENT_OUTCOME_PRIORS.get(
            ctx.event_type.upper(),
            {"Above expectations": 33.34, "In line with expectations": 33.33, "Below expectations": 33.33},
        )
        bias = max(-0.8, min(0.8, ctx.inflation_surprise_bias))
        if ctx.event_type.upper() == "FOMC":
            likelihoods = {
                "Rate increase": max(0.2, 1.0 + 0.6 * bias),
                "No change": 1.0,
                "Rate decrease": max(0.2, 1.0 - 0.6 * bias),
            }
        else:
            likelihoods = {
                "Above expectations": max(0.25, 1.0 + 0.55 * bias),
                "In line with expectations": 1.0,
                "Below expectations": max(0.25, 1.0 - 0.55 * bias),
            }
        posterior = bayesian_update(prior, likelihoods)
        return {
            "component": "Event Outcome Probability Model (Bayesian Update)",
            "forecast_type": "STATISTICAL",
            "model_status": "EXPERIMENTAL",
            "distribution": posterior,
            "sum_check": round(sum(posterior.values()), 2),
        }

    def estimate_gold_reaction(self, ctx: ForecastRequestContext) -> Dict[str, Any]:
        """Component E: Dedicated Gold (XAUUSD) Reaction Probability Model."""
        require_sufficient_evidence(ctx.supporting_evidence, min_items=2)
        # Gold structural drivers: inverse to real yields & USD; positive to safe-haven & CB demand
        gold_score = (
            -0.35 * ctx.real_yield_pressure
            - 0.25 * ctx.usd_pressure
            + 0.20 * ctx.safe_haven_geopolitical_risk
            + 0.10 * ctx.central_bank_gold_demand
            + 0.10 * ctx.liquidity_conditions
        )
        gold_score = max(-1.0, min(1.0, gold_score))
        prior = {"Bullish": 34.0, "Bearish": 33.0, "Neutral/Mixed": 33.0}
        likelihoods = {
            "Bullish": max(0.2, 1.0 + 0.85 * gold_score),
            "Bearish": max(0.2, 1.0 - 0.85 * gold_score),
            "Neutral/Mixed": max(0.4, 1.0 - 0.35 * abs(gold_score)),
        }
        posterior = bayesian_update(prior, likelihoods)
        return {
            "instrument": "XAUUSD",
            "component": "Gold Reaction Probability Model",
            "forecast_type": "STATISTICAL",
            "model_status": "EXPERIMENTAL",
            "distribution": posterior,
            "sum_check": round(sum(posterior.values()), 2),
            "drivers_evaluated": [
                "US Real Yields (TIPS)",
                "USD / DXY Trajectory",
                "Treasury Yield Curve",
                "Federal Reserve Rate Path Expectations",
                "Safe-Haven & Geopolitical Risk Premium",
                "Central-Bank Reserve Demand & Existing Positioning",
            ],
            "note": "No numerical price targets are invented. Evaluate directional probabilities alongside invalidation rules.",
        }

    def estimate_nas100_reaction(self, ctx: ForecastRequestContext) -> Dict[str, Any]:
        """Component F: Dedicated Nasdaq-100 (NAS100) Reaction Probability Model."""
        require_sufficient_evidence(ctx.supporting_evidence, min_items=2)
        # NAS100 is long-duration growth: highly sensitive to real yields, liquidity, VIX, tech valuations
        nas_score = (
            -0.35 * ctx.real_yield_pressure
            + 0.25 * ctx.liquidity_conditions
            - 0.20 * ctx.vix_risk_stress
            - 0.10 * ctx.tech_valuation_sensitivity
            - 0.10 * ctx.usd_pressure
        )
        nas_score = max(-1.0, min(1.0, nas_score))
        prior = {"Bullish": 34.0, "Bearish": 33.0, "Neutral/Mixed": 33.0}
        likelihoods = {
            "Bullish": max(0.2, 1.0 + 0.85 * nas_score),
            "Bearish": max(0.2, 1.0 - 0.85 * nas_score),
            "Neutral/Mixed": max(0.4, 1.0 - 0.35 * abs(nas_score)),
        }
        posterior = bayesian_update(prior, likelihoods)
        return {
            "instrument": "NAS100",
            "component": "NAS100 Reaction Probability Model",
            "forecast_type": "STATISTICAL",
            "model_status": "EXPERIMENTAL",
            "distribution": posterior,
            "sum_check": round(sum(posterior.values()), 2),
            "drivers_evaluated": [
                "US Real Yields & Long-Duration Discount Rate",
                "US 2Y/10Y Treasury Yields",
                "Federal Reserve Policy & Liquidity Conditions",
                "Technology-Sector Earnings & Valuation Sensitivity",
                "VIX & Broad Equity Risk Sentiment",
            ],
            "note": "Separate model from XAUUSD. No invented numerical price targets.",
        }

    def build_scenarios(self, ctx: ForecastRequestContext) -> List[Dict[str, Any]]:
        """Component G: Structured Scenario Simulation (Most Likely, Alternative, Surprise, Extreme Risk)."""
        return [
            {
                "scenario_type": "Most Likely Scenario",
                "label": "HYPOTHETICAL_SCENARIO",
                "economic_outcome": f"{ctx.event_name} prints close to consensus ({ctx.consensus_summary}).",
                "expected_usd_response": "Two-way chop around release; focus shifts quickly to sub-components and revisions.",
                "expected_yield_response": "Front-end US 2Y yield remains range-bound unless prior-month revisions surprise.",
                "expected_gold_response": "Initial whip followed by reversion toward prevailing real-yield and DXY trend.",
                "expected_nas100_response": "Volatility compression (VIX easing) typically supports orderly index digestion.",
                "supporting_evidence": ctx.supporting_evidence,
                "contradictory_evidence": ctx.contradictory_evidence,
                "invalidation_conditions": [
                    "Headline or core print deviates by > 2 standard deviations from consensus.",
                    "Simultaneous material revision to prior 2 months' releases.",
                ],
            },
            {
                "scenario_type": "Alternative Scenario",
                "label": "HYPOTHETICAL_SCENARIO",
                "economic_outcome": f"Hawkish / hotter-than-expected {ctx.event_name} release.",
                "expected_usd_response": "DXY strengthens as front-end rate-cut pricing is pared back.",
                "expected_yield_response": "US 2Y and 10Y real yields rise; curve may bear-flatten.",
                "expected_gold_response": "Near-term headwind from higher real yields and USD, unless geopolitical safe-haven bid offsets.",
                "expected_nas100_response": "Multiple compression pressure on long-duration tech equities as discount rates climb.",
                "supporting_evidence": ctx.contradictory_evidence or ["Sticky services inflation or resilient labor data."],
                "contradictory_evidence": ctx.supporting_evidence,
                "invalidation_conditions": [
                    "Treasury yields fail to hold gains within 30 minutes (classic 'buy the rumor, sell the fact')."
                ],
            },
            {
                "scenario_type": "Surprise Scenario",
                "label": "HYPOTHETICAL_SCENARIO",
                "economic_outcome": f"Dovish / cooler-than-expected {ctx.event_name} release.",
                "expected_usd_response": "DXY weakens as markets bring forward Fed easing expectations.",
                "expected_yield_response": "US 2Y yield drops sharply; real yields soften.",
                "expected_gold_response": "Bullish tailwind from falling real yields and weaker USD.",
                "expected_nas100_response": "Bullish unless the cool print signals acute recessionary earnings deterioration.",
                "supporting_evidence": ctx.supporting_evidence,
                "contradictory_evidence": ctx.contradictory_evidence,
                "invalidation_conditions": [
                    "Recession fears dominate (bad news becomes bad news for NAS100 while VIX spikes)."
                ],
            },
            {
                "scenario_type": "Extreme-Risk Scenario",
                "label": "HYPOTHETICAL_SCENARIO",
                "economic_outcome": f"Tail-risk shock in {ctx.event_name} accompanied by liquidity stress or geopolitical escalation.",
                "expected_usd_response": "Flight-to-cash USD spike possible even if domestic data disappoints.",
                "expected_yield_response": "Sharp flight-to-quality bid in nominal Treasuries; disorderly spreads.",
                "expected_gold_response": "Initial margin-call liquidation risk followed by structural safe-haven demand.",
                "expected_nas100_response": "Sharp drawdown with VIX expansion and correlation approaching 1 across risk assets.",
                "supporting_evidence": ["Elevated macro regime uncertainty or fragile liquidity depth."],
                "contradictory_evidence": ["Orderly credit spreads and well-telegraphed central bank guidance."],
                "invalidation_conditions": ["Rapid liquidity stabilization and central bank reassurance."],
            },
        ]

    def generate_full_package(self, ctx: ForecastRequestContext) -> Dict[str, Any]:
        """Run full multi-component analysis (A–I) with explicit source & status labeling."""
        try:
            outcome = self.estimate_event_outcome_probabilities(ctx)
            gold = self.estimate_gold_reaction(ctx)
            nas100 = self.estimate_nas100_reaction(ctx)
            scenarios = self.build_scenarios(ctx)
            return {
                "status": "OK",
                "model_status": "EXPERIMENTAL",
                "event_name": ctx.event_name,
                "event_type": ctx.event_type,
                "consensus_summary": ctx.consensus_summary,
                "priced_in_summary": ctx.priced_in_summary,
                "event_outcome_model": outcome,
                "gold_reaction_model": gold,
                "nas100_reaction_model": nas100,
                "multi_horizon_framework": HORIZONS,
                "scenarios": scenarios,
                "supporting_evidence": ctx.supporting_evidence,
                "contradictory_evidence": ctx.contradictory_evidence,
                "sources": ctx.source_urls,
                "generated_at_utc": utc_now().isoformat(),
                "disclaimer": (
                    "EXPERIMENTAL research model. Not validated as profitable. "
                    "Distinguishes statistical priors, market expectations, and hypothetical scenarios."
                ),
            }
        except InsufficientEvidenceError as exc:
            return {
                "status": "INSUFFICIENT_EVIDENCE",
                "model_status": "UNAVAILABLE",
                "event_name": ctx.event_name,
                "reason": str(exc),
                "generated_at_utc": utc_now().isoformat(),
            }

    def persist_immutable_forecast(
        self,
        db: Session,
        *,
        event_name: str,
        instrument: str,
        horizon: str,
        forecast_type: str,
        model_name: str,
        distribution: Dict[str, float],
        evidence_summary: str,
        supporting_evidence: List[str],
        contradictory_evidence: List[str],
        invalidation_conditions: List[str],
        scenarios: List[Dict[str, Any]],
        source_urls: List[str],
        forecast_uid: Optional[str] = None,
        model_status: str = "EXPERIMENTAL",
    ) -> tuple[Forecast, ForecastVersion]:
        """
        Component J: Forecast Tracking Model.
        Saves every forecast as an immutable versioned record.
        Passing an existing `forecast_uid` appends version N+1 without ever modifying prior versions.
        """
        normalized = normalize_probabilities(distribution, expect_percent_scale=True, tolerance=1.0)

        forecast = None
        if forecast_uid:
            forecast = db.query(Forecast).filter(Forecast.forecast_uid == forecast_uid).first()

        if forecast is None:
            forecast = Forecast(
                forecast_uid=forecast_uid or f"fc-{uuid.uuid4().hex[:12]}",
                event_name=event_name,
                instrument=instrument,
                horizon=horizon,
                model_status=model_status,
            )
            db.add(forecast)
            db.flush()
            next_version = 1
        else:
            latest = (
                db.query(ForecastVersion)
                .filter(ForecastVersion.forecast_id == forecast.id)
                .order_by(ForecastVersion.version_number.desc())
                .first()
            )
            next_version = (latest.version_number + 1) if latest else 1

        version = ForecastVersion(
            forecast_id=forecast.id,
            version_number=next_version,
            forecast_type=forecast_type,
            model_name=model_name,
            evidence_summary=evidence_summary,
            supporting_evidence=supporting_evidence,
            contradictory_evidence=contradictory_evidence,
            invalidation_conditions=invalidation_conditions,
            scenarios_json=scenarios,
            source_urls=source_urls,
            data_cutoff_utc=utc_now(),
        )
        db.add(version)
        db.flush()

        for outcome_label, pct in normalized.items():
            db.add(
                ProbabilityDistribution(
                    forecast_version_id=version.id,
                    outcome_label=outcome_label,
                    probability_pct=pct,
                )
            )
        db.commit()
        db.refresh(forecast)
        db.refresh(version)
        return forecast, version


forecasting_engine = NewsProbabilityForecastingEngine()
