# Database & Indicator Data Dictionary

All 17 tables are defined in `backend/app/models/entities.py` and created via `database/migrations/versions/001_initial_schema.py`:

1. `economic_events` — Canonical event definitions, institutions, importance methodology, and beginner explanations.
2. `economic_releases` — Individual scheduled/released prints separating `scheduled_time_utc`, `publication_time_utc`, and `retrieved_at_utc`.
3. `historical_economic_observations` — Point-in-time series values keyed by `(series_id, observation_date_utc, vintage_date_utc)`.
4. `market_prices` — OHLCV bars explicitly tagged with `market_type` (`OTC_SPOT`, `EXCHANGE_FUTURES`, `INDEX`, `CFD`, `ETF`) and delay flags.
5. `market_indicators` — Computed technical/microstructure indicator time series.
6. `news_sources` & 7. `news_articles` — Official RSS and news provenance with publication vs retrieval timestamps.
8. `forecasts`, 9. `forecast_versions`, 10. `probability_distributions` — Immutable versioned forecast history with `CheckConstraint` enforcing `[0, 100]`.
11. `historical_event_studies` — Persisted post-release event study results (5m to 5d).
12. `model_performance_records` — Walk-forward Brier score, log loss, and calibration bins.
13. `ai_explanations` — Grounded Gemini research responses separating facts from interpretation.
14. `research_journal_entries` — Personal trading research theses and probability logs.
15. `user_learning_progress` — Academy progress and Hide-AI-Conclusion reasoning evaluations.
16. `data_provider_health` & 17. `application_settings` — System health and user preferences (default `Asia/Dhaka`).
