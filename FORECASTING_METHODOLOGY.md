# Forecasting & Probability Calibration Methodology

## 10-Component Architecture (A through J)
- **A. Event Discovery** & **C. Market Expectations**: Grounded in official release calendars, consensus summaries, and priced-in yield/rate expectations.
- **B. Event Outcome Probability Model**: Adapts mutually exclusive outcome sets per event type (e.g., Above / In Line / Below for CPI/NFP/PCE; Hike / Hold / Cut for FOMC) via Bayesian updating.
- **D. Macro Transmission** → **E. Gold (XAUUSD) Reaction Model** & **F. NAS100 Reaction Model**: Strictly separate models reflecting distinct factor weights (Gold: TIPS real yields, DXY, safe-haven risk, central-bank demand; NAS100: long-duration real yields, liquidity, VIX, tech valuation sensitivity).
- **G. Scenario Simulation**: Most Likely, Alternative, Surprise, and Extreme-Risk scenarios with explicit invalidation conditions and zero invented price targets.
- **H. Historical Comparison**, **I. Calibration**, & **J. Immutable Forecast Tracking**: Every forecast is saved as an immutable `ForecastVersion` row so historical accuracy can never be retroactively altered.

## Mathematical Guardrails
1. **Exact 100.00% Normalization**: Largest-remainder rounding guarantees every displayed probability distribution sums strictly to `100.00%`.
2. **Insufficient-Evidence Refusal**: Fewer than 2 verified evidence items raises `InsufficientEvidenceError` and returns `UNAVAILABLE` rather than fabricating percentages.
3. **Proper Scoring Rules**: Evaluated strictly out-of-sample via chronological walk-forward **Multiclass Brier Score**, **Log Loss**, **Calibration Curve Bins**, and **Skill Score vs Expanding-Window Empirical Baseline**.
4. **Honest Status Labeling**: Until >= 30 resolved out-of-sample forecasts exist with positive skill over baseline, models remain labeled **EXPERIMENTAL**.
