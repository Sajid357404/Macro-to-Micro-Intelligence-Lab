# System Architecture

## High-Level Topology

```
[Next.js 14 Frontend (App Router, Tailwind, Recharts)]
        │  REST / JSON (NEXT_PUBLIC_API_URL — zero secrets)
        ▼
[FastAPI Backend (Pydantic v2, Security Headers, Rate Limiter)]
  ├── Providers Layer (FRED/ALFRED, BLS, BEA, US Treasury, CFTC, Official RSS, Market Feed)
  ├── Analytical Engines (Macro Regime, Calendar Importance, Microstructure, Cross-Market)
  ├── 10-Component Forecasting Engine (Bayesian + Immutable Versioning + Walk-Forward Brier/LogLoss)
  ├── Backtesting Event-Study Engine (Zero Look-Ahead + Point-in-Time Vintage Filter)
  ├── AI Layer (Backend-Only Gemini Structured JSON + Academy + Hide-AI-Conclusion)
  └── Persistence & Cache
        ├── PostgreSQL (Production) / SQLite (Local Dev) via SQLAlchemy 2.0 + Alembic
        └── Redis (Production) / In-Memory TTL Cache Fallback (Local Dev)
```

## Shared Integrity Guarantees
1. **Single Data Validation Layer**: Every provider returns a standardized `ProviderResponse` carrying `data_timestamp_utc`, `publication_timestamp_utc`, `retrieval_timestamp_utc`, `is_delayed`, and `data_quality_status`.
2. **UTC Canonical Storage**: All SQLAlchemy `DateTime(timezone=True)` columns store UTC; API responses format dual `{utc, local, timezone}` objects defaulting to `Asia/Dhaka`.
3. **Immutable Forecast History**: `Forecast` (logical container) has a 1-to-many relationship with `ForecastVersion`. New evidence creates version `N+1` without mutating version `N`.
4. **Strict Market-Type Separation**: `MarketPrice.market_type` enforces explicit tagging (`OTC_SPOT`, `EXCHANGE_FUTURES`, `INDEX`, `CFD`, `ETF`).
