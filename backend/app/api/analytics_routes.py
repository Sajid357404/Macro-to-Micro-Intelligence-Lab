"""Analytical API routes: Forecasting, Instruments (XAUUSD & NAS100), Microstructure, Cross-Market, Positioning, Backtesting, Performance."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.backtesting.event_study import run_event_study
from app.core.security import verify_api_access
from app.database.session import get_db
from app.engines.cross_market_engine import (
    CROSS_MARKET_RELATIONSHIPS,
    compute_cross_market_analysis,
)
from app.engines.microstructure_engine import (
    MARKET_STRUCTURE_DISCLOSURES,
    compute_microstructure_metrics,
)
from app.forecasting.calibration import walk_forward_validation
from app.forecasting.engine import ForecastRequestContext, forecasting_engine
from app.models.entities import Forecast, ForecastVersion
from app.providers.registry import provider_registry
from app.schemas.api_schemas import (
    CrossMarketAnalyzeRequest,
    EventStudyRequest,
    ForecastGenerateRequest,
    ForecastResolveRequest,
    MicrostructureAnalyzeRequest,
)
from app.utils.timezone import DEFAULT_DISPLAY_TZ, format_dual_timestamp, utc_now

router = APIRouter()


@router.post("/forecasting/generate", tags=["Forecasting"], dependencies=[Depends(verify_api_access)])
def generate_forecast(payload: ForecastGenerateRequest, db: Session = Depends(get_db)):
    """Run the 10-component News Probability Forecasting Engine and optionally persist immutable versions."""
    ctx = ForecastRequestContext(
        event_name=payload.event_name,
        event_type=payload.event_type,
        consensus_summary=payload.consensus_summary,
        priced_in_summary=payload.priced_in_summary,
        supporting_evidence=payload.supporting_evidence,
        contradictory_evidence=payload.contradictory_evidence,
        source_urls=payload.source_urls,
        usd_pressure=payload.usd_pressure,
        real_yield_pressure=payload.real_yield_pressure,
        inflation_surprise_bias=payload.inflation_surprise_bias,
        safe_haven_geopolitical_risk=payload.safe_haven_geopolitical_risk,
        central_bank_gold_demand=payload.central_bank_gold_demand,
        tech_valuation_sensitivity=payload.tech_valuation_sensitivity,
        vix_risk_stress=payload.vix_risk_stress,
        liquidity_conditions=payload.liquidity_conditions,
    )
    result = forecasting_engine.generate_full_package(ctx)
    if result["status"] != "OK":
        return result

    persisted_records = []
    if payload.persist:
        for key, instrument in [
            ("event_outcome_model", "EVENT_OUTCOME"),
            ("gold_reaction_model", "XAUUSD"),
            ("nas100_reaction_model", "NAS100"),
        ]:
            model_block = result[key]
            uid = f"{payload.forecast_uid}-{instrument.lower()}" if payload.forecast_uid else None
            fc, ver = forecasting_engine.persist_immutable_forecast(
                db,
                event_name=payload.event_name,
                instrument=instrument,
                horizon="IMMEDIATE_0_30M",
                forecast_type=model_block["forecast_type"],
                model_name=model_block["component"],
                distribution=model_block["distribution"],
                evidence_summary=payload.consensus_summary,
                supporting_evidence=payload.supporting_evidence,
                contradictory_evidence=payload.contradictory_evidence,
                invalidation_conditions=result["scenarios"][0]["invalidation_conditions"],
                scenarios=result["scenarios"],
                source_urls=payload.source_urls,
                forecast_uid=uid,
                model_status="EXPERIMENTAL",
            )
            persisted_records.append(
                {"forecast_uid": fc.forecast_uid, "instrument": instrument, "version_number": ver.version_number}
            )
    result["persisted_versions"] = persisted_records
    return result


@router.get("/forecasting/history", tags=["Forecasting"])
def list_forecast_history(
    instrument: str | None = Query(default=None),
    tz: str = Query(default=DEFAULT_DISPLAY_TZ),
    db: Session = Depends(get_db),
):
    q = db.query(Forecast)
    if instrument:
        q = q.filter(Forecast.instrument == instrument.upper())
    forecasts = q.order_by(Forecast.created_at_utc.desc()).limit(50).all()
    items = []
    for fc in forecasts:
        items.append(
            {
                "forecast_uid": fc.forecast_uid,
                "event_name": fc.event_name,
                "instrument": fc.instrument,
                "horizon": fc.horizon,
                "model_status": fc.model_status,
                "created_at": format_dual_timestamp(fc.created_at_utc, tz),
                "version_count": len(fc.versions),
                "versions": [
                    {
                        "id": v.id,
                        "version_number": v.version_number,
                        "forecast_type": v.forecast_type,
                        "model_name": v.model_name,
                        "created_at": format_dual_timestamp(v.created_at_utc, tz),
                        "realized_outcome": v.realized_outcome,
                        "distribution": {d.outcome_label: d.probability_pct for d in v.distributions},
                    }
                    for v in fc.versions
                ],
            }
        )
    return {"forecasts": items}


@router.post("/forecasting/versions/{version_id}/resolve", tags=["Forecasting"], dependencies=[Depends(verify_api_access)])
def resolve_forecast_version(
    version_id: int,
    payload: ForecastResolveRequest,
    db: Session = Depends(get_db),
):
    """Record the realized outcome on an immutable forecast version for Brier/Log-Loss scoring."""
    ver = db.query(ForecastVersion).filter(ForecastVersion.id == version_id).first()
    if not ver:
        raise HTTPException(status_code=404, detail="Forecast version not found.")
    ver.realized_outcome = payload.realized_outcome
    ver.resolved_at_utc = utc_now()
    db.commit()
    return {"status": "RESOLVED", "version_id": ver.id, "realized_outcome": ver.realized_outcome}


@router.get("/performance/calibration", tags=["Performance"])
def get_model_performance(db: Session = Depends(get_db)):
    """Compute walk-forward Brier score, log loss, and baseline comparison from resolved immutable forecasts."""
    resolved = (
        db.query(ForecastVersion)
        .filter(ForecastVersion.realized_outcome.isnot(None))
        .order_by(ForecastVersion.created_at_utc.asc())
        .all()
    )
    records = [
        {
            "timestamp_utc": v.created_at_utc.isoformat(),
            "distribution": {d.outcome_label: d.probability_pct for d in v.distributions},
            "realized_outcome": v.realized_outcome,
        }
        for v in resolved
        if v.distributions
    ]
    evaluation = walk_forward_validation(records, min_train_size=5)
    return {
        "total_resolved_forecasts": len(records),
        "model_maturity_label": "EXPERIMENTAL" if len(records) < 30 else "PROVISIONALLY_EVALUATED",
        "evaluation": evaluation,
    }


@router.get("/instruments/{symbol}/terminal", tags=["Instruments"])
async def instrument_terminal(symbol: str):
    """Dedicated XAUUSD or NAS100 intelligence terminal overview."""
    sym = symbol.upper()
    if sym not in ("XAUUSD", "NAS100"):
        raise HTTPException(status_code=404, detail="Supported dedicated terminals: XAUUSD, NAS100.")
    quote = await provider_registry.market_data.fetch_quote(sym)
    structure = MARKET_STRUCTURE_DISCLOSURES[sym]
    drivers = (
        [
            "US 10Y Real Yields (DFII10)",
            "US Dollar Index (DXY)",
            "Federal Reserve Rate Path & Liquidity",
            "Inflation Expectations & Breakevens",
            "Central-Bank Reserve Demand & Geopolitical Risk",
            "COMEX GC Futures Positioning (CFTC COT)",
        ]
        if sym == "XAUUSD"
        else [
            "US 2Y & 10Y Treasury Yields (Duration Discount Rate)",
            "US Real Yields (DFII10)",
            "Federal Reserve Balance Sheet & Liquidity",
            "CBOE VIX & High-Yield Credit Spreads",
            "Mega-Cap Technology Earnings & Valuation Multiples",
            "CME NQ Futures Positioning (CFTC TFF)",
        ]
    )
    return {
        "instrument": sym,
        "market_structure": structure,
        "quote": quote.to_dict(),
        "core_macro_drivers": drivers,
        "related_futures_contract": "COMEX GC (Gold Futures)" if sym == "XAUUSD" else "CME NQ (E-mini Nasdaq-100 Futures)",
    }


@router.post("/microstructure/analyze", tags=["Microstructure"])
def analyze_microstructure(payload: MicrostructureAnalyzeRequest):
    return compute_microstructure_metrics(
        bars=payload.bars,
        instrument=payload.instrument,
        price_bins=payload.price_bins,
    )


@router.get("/microstructure/disclosures", tags=["Microstructure"])
def microstructure_disclosures():
    return {"disclosures": MARKET_STRUCTURE_DISCLOSURES}


@router.get("/cross-market/relationships", tags=["Cross-Market"])
def list_cross_market_relationships():
    return {"relationships": CROSS_MARKET_RELATIONSHIPS}


@router.post("/cross-market/analyze", tags=["Cross-Market"])
def analyze_cross_market(payload: CrossMarketAnalyzeRequest):
    return compute_cross_market_analysis(
        series_a=payload.series_a,
        series_b=payload.series_b,
        symbol_a=payload.symbol_a,
        symbol_b=payload.symbol_b,
        rolling_window=payload.rolling_window,
    )


@router.get("/positioning/cot/{instrument}", tags=["Positioning"])
async def get_positioning_cot(instrument: str, fetch_live: bool = Query(default=False)):
    """CFTC Commitment of Traders positioning + honest unavailability disclosure for paid options gamma."""
    inst = instrument.upper()
    cftc_code = (
        provider_registry.cftc.GOLD_CFTC_CODE
        if inst in ("XAUUSD", "GC")
        else provider_registry.cftc.NASDAQ_CFTC_CODE
    )
    cot_payload = None
    if fetch_live:
        resp = await provider_registry.cftc.fetch_cot_positions(cftc_code, limit=8)
        cot_payload = resp.to_dict()

    return {
        "instrument": inst,
        "cftc_contract_code": cftc_code,
        "cot_frequency_disclosure": "Published weekly Fridays 15:30 ET reflecting Tuesday settlement positions (3-day structural lag).",
        "cot_data": cot_payload or {"status": "ON_DEMAND", "message": "Pass ?fetch_live=true to query public CFTC Socrata API."},
        "derivatives_availability": {
            "cftc_cot_futures": "AVAILABLE (Public CFTC API)",
            "open_interest": "AVAILABLE_VIA_CFTC_OR_LICENSED_CME",
            "options_implied_volatility": "UNAVAILABLE (Requires licensed options feed such as Polygon Options / CBOE / CME)",
            "put_call_ratio": "UNAVAILABLE (Requires licensed options feed)",
            "gamma_exposure_dealer_positioning": "UNAVAILABLE (Never fabricated — requires licensed OPRA/CME options chain feed)",
        },
    }


@router.post("/backtesting/event-study", tags=["Backtesting"])
def execute_event_study(payload: EventStudyRequest):
    return run_event_study(
        bars=payload.bars,
        release_time_utc=payload.release_time_utc,
        expected_direction=payload.expected_direction,
    )
