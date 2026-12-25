"""Pydantic v2 request and response validation schemas."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ForecastGenerateRequest(BaseModel):
    event_name: str = Field(..., min_length=2, max_length=200)
    event_type: str = Field(default="CPI", max_length=32)
    consensus_summary: str = Field(..., min_length=2)
    priced_in_summary: str = Field(default="Market pricing reflects recent consensus range.")
    supporting_evidence: List[str] = Field(default_factory=list)
    contradictory_evidence: List[str] = Field(default_factory=list)
    source_urls: List[str] = Field(default_factory=list)
    usd_pressure: float = Field(default=0.0, ge=-1.0, le=1.0)
    real_yield_pressure: float = Field(default=0.0, ge=-1.0, le=1.0)
    inflation_surprise_bias: float = Field(default=0.0, ge=-1.0, le=1.0)
    safe_haven_geopolitical_risk: float = Field(default=0.0, ge=-1.0, le=1.0)
    central_bank_gold_demand: float = Field(default=0.2, ge=-1.0, le=1.0)
    tech_valuation_sensitivity: float = Field(default=0.0, ge=-1.0, le=1.0)
    vix_risk_stress: float = Field(default=0.0, ge=-1.0, le=1.0)
    liquidity_conditions: float = Field(default=0.0, ge=-1.0, le=1.0)
    persist: bool = Field(default=True)
    forecast_uid: Optional[str] = Field(default=None)


class ForecastResolveRequest(BaseModel):
    realized_outcome: str = Field(..., min_length=1, max_length=64)


class CalendarReleaseCreate(BaseModel):
    event_code: str = Field(..., min_length=2, max_length=64)
    event_name: str = Field(..., min_length=2, max_length=200)
    category: str = Field(default="inflation")
    country: str = Field(default="US")
    institution: str = Field(..., min_length=2)
    scheduled_time_utc: datetime
    publication_time_utc: Optional[datetime] = None
    status: str = Field(default="SCHEDULED")
    previous_value: Optional[float] = None
    revised_previous_value: Optional[float] = None
    consensus_value: Optional[float] = None
    actual_value: Optional[float] = None
    unit: str = Field(default="%")
    source_name: str = Field(..., min_length=2)
    source_url: Optional[str] = None
    asset_relevance: List[str] = Field(default_factory=lambda: ["XAUUSD", "NAS100", "DXY"])


class MicrostructureAnalyzeRequest(BaseModel):
    instrument: str = Field(default="GC")
    bars: List[Dict[str, Any]] = Field(default_factory=list)
    price_bins: int = Field(default=24, ge=5, le=100)


class CrossMarketAnalyzeRequest(BaseModel):
    symbol_a: str = Field(default="XAUUSD")
    symbol_b: str = Field(default="DFII10")
    series_a: List[Dict[str, Any]] = Field(default_factory=list)
    series_b: List[Dict[str, Any]] = Field(default_factory=list)
    rolling_window: int = Field(default=20, ge=3, le=250)


class EventStudyRequest(BaseModel):
    event_code: str = Field(default="CPI")
    instrument: str = Field(default="XAUUSD")
    release_time_utc: datetime
    expected_direction: Optional[str] = None
    bars: List[Dict[str, Any]] = Field(default_factory=list)


class AIAssistantRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=2000)
    instrument: str = Field(default="XAUUSD")


class HideAIHypothesisRequest(BaseModel):
    module_slug: str = Field(..., min_length=2)
    user_hypothesis: str = Field(..., min_length=15, max_length=4000)


class JournalEntryCreate(BaseModel):
    instrument: str = Field(..., min_length=2, max_length=32)
    market_conditions: str = Field(..., min_length=3)
    macro_thesis: str = Field(..., min_length=3)
    microstructure_thesis: Optional[str] = None
    expected_scenario: str = Field(..., min_length=3)
    supporting_evidence: List[str] = Field(default_factory=list)
    contradictory_evidence: List[str] = Field(default_factory=list)
    user_probabilities: Dict[str, float] = Field(
        default_factory=lambda: {"Bullish": 34.0, "Bearish": 33.0, "Neutral/Mixed": 33.0}
    )
    ai_probabilities: Optional[Dict[str, float]] = None
    what_happened: Optional[str] = None
    what_i_learned: Optional[str] = None


class JournalEntryUpdate(BaseModel):
    market_conditions: Optional[str] = None
    macro_thesis: Optional[str] = None
    microstructure_thesis: Optional[str] = None
    expected_scenario: Optional[str] = None
    supporting_evidence: Optional[List[str]] = None
    contradictory_evidence: Optional[List[str]] = None
    user_probabilities: Optional[Dict[str, float]] = None
    what_happened: Optional[str] = None
    what_i_learned: Optional[str] = None


class SettingsUpdateRequest(BaseModel):
    timezone: str = Field(default="Asia/Dhaka")
    default_instrument: str = Field(default="XAUUSD")
    hide_ai_conclusion_default: bool = Field(default=True)
