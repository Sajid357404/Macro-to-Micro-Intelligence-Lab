"""SQLAlchemy ORM models for Macro-to-Micro Intelligence Lab.

All timestamps are stored internally in UTC. Display conversion (default Asia/Dhaka)
occurs strictly at the presentation/API boundary.
Forecast history is immutable: updates create a new ForecastVersion row.
"""

from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class EconomicEvent(Base):
    __tablename__ = "economic_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_code: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(64), index=True)  # monetary_policy, inflation, employment, growth, financial_conditions
    country: Mapped[str] = mapped_column(String(16), default="US", index=True)
    institution: Mapped[str] = mapped_column(String(120), nullable=False)
    importance: Mapped[str] = mapped_column(String(16), index=True)  # High, Medium, Low
    importance_methodology_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    asset_relevance: Mapped[list] = mapped_column(JSON, default=list)  # ["XAUUSD", "NAS100", "DXY"]
    frequency: Mapped[str] = mapped_column(String(32), default="Monthly")
    source_name: Mapped[str] = mapped_column(String(120), nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    beginner_explanation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)

    releases: Mapped[list["EconomicRelease"]] = relationship(
        back_populates="event", cascade="all, delete-orphan"
    )


class EconomicRelease(Base):
    __tablename__ = "economic_releases"
    __table_args__ = (
        Index("ix_release_scheduled_status", "scheduled_time_utc", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("economic_events.id"), index=True)
    scheduled_time_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    publication_time_utc: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    retrieved_at_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)
    status: Mapped[str] = mapped_column(String(32), default="SCHEDULED")  # SCHEDULED, RELEASED, REVISED, DELAYED
    period_label: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    previous_value: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    revised_previous_value: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    consensus_value: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    actual_value: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    unit: Mapped[str] = mapped_column(String(32), default="%")
    source_name: Mapped[str] = mapped_column(String(120), nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)

    event: Mapped["EconomicEvent"] = relationship(back_populates="releases")


class HistoricalEconomicObservation(Base):
    """Point-in-time macro series observations (supports ALFRED vintages to prevent revision leakage)."""

    __tablename__ = "historical_economic_observations"
    __table_args__ = (
        UniqueConstraint("series_id", "observation_date_utc", "vintage_date_utc", name="uq_series_obs_vintage"),
        Index("ix_hist_obs_series_date", "series_id", "observation_date_utc"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    series_id: Mapped[str] = mapped_column(String(64), index=True)
    indicator_name: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(64), index=True)
    observation_date_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    vintage_date_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    publication_time_utc: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    retrieved_at_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(String(32), nullable=False)
    provider_name: Mapped[str] = mapped_column(String(64), nullable=False)
    is_revised: Mapped[bool] = mapped_column(Boolean, default=False)


class MarketPrice(Base):
    """OHLCV market bars with strict distinction between OTC spot, exchange futures, index, CFD, and ETF."""

    __tablename__ = "market_prices"
    __table_args__ = (
        UniqueConstraint("symbol", "market_type", "timeframe", "timestamp_utc", "provider_name", name="uq_market_bar"),
        Index("ix_market_symbol_tf_ts", "symbol", "timeframe", "timestamp_utc"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(32), index=True)
    market_type: Mapped[str] = mapped_column(String(32), nullable=False)  # OTC_SPOT, EXCHANGE_FUTURES, INDEX, CFD, ETF
    contract_code: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)  # e.g., GCZ26, NQH27
    contract_expiry_utc: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    timeframe: Mapped[str] = mapped_column(String(16), nullable=False)  # 1m, 5m, 15m, 1h, 4h, 1d
    timestamp_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    open: Mapped[float] = mapped_column(Float, nullable=False)
    high: Mapped[float] = mapped_column(Float, nullable=False)
    low: Mapped[float] = mapped_column(Float, nullable=False)
    close: Mapped[float] = mapped_column(Float, nullable=False)
    volume: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    open_interest: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    is_delayed: Mapped[bool] = mapped_column(Boolean, default=True)
    delay_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    provider_name: Mapped[str] = mapped_column(String(64), nullable=False)
    retrieved_at_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)


class MarketIndicator(Base):
    __tablename__ = "market_indicators"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(32), index=True)
    indicator_name: Mapped[str] = mapped_column(String(64), index=True)
    timeframe: Mapped[str] = mapped_column(String(16), nullable=False)
    timestamp_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict)
    provider_name: Mapped[str] = mapped_column(String(64), nullable=False)


class NewsSource(Base):
    __tablename__ = "news_sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    source_type: Mapped[str] = mapped_column(String(32), nullable=False)  # OFFICIAL_GOV, CENTRAL_BANK, RSS, LICENSED_API
    base_url: Mapped[str] = mapped_column(String(512), nullable=False)
    reliability_tier: Mapped[str] = mapped_column(String(32), default="Tier-1 Official")
    update_frequency: Mapped[str] = mapped_column(String(64), default="As published")
    licensing_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class NewsArticle(Base):
    __tablename__ = "news_articles"
    __table_args__ = (Index("ix_news_published", "published_at_utc"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_id: Mapped[Optional[int]] = mapped_column(ForeignKey("news_sources.id"), nullable=True)
    source_name: Mapped[str] = mapped_column(String(120), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    url: Mapped[str] = mapped_column(String(1000), unique=True, nullable=False)
    event_occurred_at_utc: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    published_at_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    retrieved_at_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)
    category: Mapped[str] = mapped_column(String(64), default="macro")
    asset_tags: Mapped[list] = mapped_column(JSON, default=list)
    importance: Mapped[str] = mapped_column(String(16), default="Medium")


class Forecast(Base):
    """Logical forecast container; every revision is stored as an immutable ForecastVersion."""

    __tablename__ = "forecasts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    forecast_uid: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    event_name: Mapped[str] = mapped_column(String(200), nullable=False)
    event_release_id: Mapped[Optional[int]] = mapped_column(ForeignKey("economic_releases.id"), nullable=True)
    instrument: Mapped[str] = mapped_column(String(32), index=True)  # EVENT_OUTCOME, XAUUSD, NAS100
    horizon: Mapped[str] = mapped_column(String(32), nullable=False)  # IMMEDIATE_0_30M, INTRADAY, SHORT_TERM_1_5D
    model_status: Mapped[str] = mapped_column(String(32), default="EXPERIMENTAL")  # EXPERIMENTAL, VALIDATED, UNAVAILABLE
    created_at_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)

    versions: Mapped[list["ForecastVersion"]] = relationship(
        back_populates="forecast", cascade="all, delete-orphan", order_by="ForecastVersion.version_number"
    )


class ForecastVersion(Base):
    """Immutable snapshot of a forecast at a point in time. Never overwrite."""

    __tablename__ = "forecast_versions"
    __table_args__ = (
        UniqueConstraint("forecast_id", "version_number", name="uq_forecast_version_num"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    forecast_id: Mapped[int] = mapped_column(ForeignKey("forecasts.id"), index=True)
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)
    forecast_type: Mapped[str] = mapped_column(String(32), nullable=False)  # STATISTICAL, EXPERT, MARKET_IMPLIED, AI_INTERPRETATION, HYPOTHETICAL
    model_name: Mapped[str] = mapped_column(String(120), nullable=False)
    evidence_summary: Mapped[str] = mapped_column(Text, nullable=False)
    supporting_evidence: Mapped[list] = mapped_column(JSON, default=list)
    contradictory_evidence: Mapped[list] = mapped_column(JSON, default=list)
    invalidation_conditions: Mapped[list] = mapped_column(JSON, default=list)
    scenarios_json: Mapped[list] = mapped_column(JSON, default=list)
    source_urls: Mapped[list] = mapped_column(JSON, default=list)
    data_cutoff_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)
    is_insufficient_evidence: Mapped[bool] = mapped_column(Boolean, default=False)
    realized_outcome: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    resolved_at_utc: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    forecast: Mapped["Forecast"] = relationship(back_populates="versions")
    distributions: Mapped[list["ProbabilityDistribution"]] = relationship(
        back_populates="forecast_version", cascade="all, delete-orphan"
    )


class ProbabilityDistribution(Base):
    """Individual outcome probability belonging to a ForecastVersion. Group sum must equal 100.0."""

    __tablename__ = "probability_distributions"
    __table_args__ = (
        CheckConstraint("probability_pct >= 0.0 AND probability_pct <= 100.0", name="ck_prob_range"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    forecast_version_id: Mapped[int] = mapped_column(ForeignKey("forecast_versions.id"), index=True)
    outcome_label: Mapped[str] = mapped_column(String(64), nullable=False)
    probability_pct: Mapped[float] = mapped_column(Float, nullable=False)
    rationale: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    forecast_version: Mapped["ForecastVersion"] = relationship(back_populates="distributions")


class HistoricalEventStudy(Base):
    __tablename__ = "historical_event_studies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_code: Mapped[str] = mapped_column(String(64), index=True)
    instrument: Mapped[str] = mapped_column(String(32), index=True)
    release_time_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    window_label: Mapped[str] = mapped_column(String(32), nullable=False)  # 5m, 15m, 30m, 1h, 4h, 1d, 1-5d
    surprise_direction: Mapped[str] = mapped_column(String(32), nullable=False)
    absolute_return: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    percentage_return: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    realized_volatility: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    mfe_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    mae_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    data_limitations_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)


class ModelPerformanceRecord(Base):
    __tablename__ = "model_performance_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    model_name: Mapped[str] = mapped_column(String(120), index=True)
    instrument: Mapped[str] = mapped_column(String(32), index=True)
    regime: Mapped[str] = mapped_column(String(64), default="ALL")
    sample_size: Mapped[int] = mapped_column(Integer, default=0)
    brier_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    log_loss: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    baseline_brier_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    directional_accuracy_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    calibration_bins_json: Mapped[list] = mapped_column(JSON, default=list)
    validation_method: Mapped[str] = mapped_column(String(64), default="walk_forward_oos")
    evaluated_at_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)


class AIExplanation(Base):
    __tablename__ = "ai_explanations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    topic: Mapped[str] = mapped_column(String(200), index=True)
    instrument: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    user_query: Mapped[str] = mapped_column(Text, nullable=False)
    verified_facts_json: Mapped[list] = mapped_column(JSON, default=list)
    interpretation: Mapped[str] = mapped_column(Text, nullable=False)
    alternative_explanations: Mapped[list] = mapped_column(JSON, default=list)
    uncertainty_notes: Mapped[str] = mapped_column(Text, nullable=False)
    sources_json: Mapped[list] = mapped_column(JSON, default=list)
    model_used: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)


class ResearchJournalEntry(Base):
    __tablename__ = "research_journal_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entry_date_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now, index=True)
    instrument: Mapped[str] = mapped_column(String(32), index=True)
    market_conditions: Mapped[str] = mapped_column(Text, nullable=False)
    macro_thesis: Mapped[str] = mapped_column(Text, nullable=False)
    microstructure_thesis: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    expected_scenario: Mapped[str] = mapped_column(Text, nullable=False)
    supporting_evidence: Mapped[list] = mapped_column(JSON, default=list)
    contradictory_evidence: Mapped[list] = mapped_column(JSON, default=list)
    user_probabilities: Mapped[dict] = mapped_column(JSON, default=dict)  # {"bullish": 50, "bearish": 30, "neutral": 20}
    ai_probabilities: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    what_happened: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    what_i_learned: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reasoning_quality_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    updated_at_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now, onupdate=_utc_now)


class UserLearningProgress(Base):
    __tablename__ = "user_learning_progress"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    module_slug: Mapped[str] = mapped_column(String(120), index=True)
    activity_type: Mapped[str] = mapped_column(String(32), nullable=False)  # CONCEPT, QUIZ, FLASHCARD, CASE_STUDY, HIDE_AI_HYPOTHESIS
    user_hypothesis: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ai_feedback_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    score_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    mistake_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)


class DataProviderHealth(Base):
    __tablename__ = "data_provider_health"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    provider_name: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    data_type: Mapped[str] = mapped_column(String(64), nullable=False)
    update_frequency: Mapped[str] = mapped_column(String(64), nullable=False)
    licensing_limitations: Mapped[str] = mapped_column(Text, nullable=False)
    is_configured: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[str] = mapped_column(String(32), default="SETUP_REQUIRED")  # HEALTHY, DEGRADED, UNAVAILABLE, SETUP_REQUIRED
    last_success_utc: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    last_checked_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)
    last_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class ApplicationSetting(Base):
    __tablename__ = "application_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    value_json: Mapped[dict] = mapped_column(JSON, default=dict)
    updated_at_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now, onupdate=_utc_now)
