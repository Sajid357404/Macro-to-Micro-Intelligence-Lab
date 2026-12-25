# Economic Event Importance Classification Methodology

Importance levels (`High`, `Medium`, `Low`) are assigned deterministically in `backend/app/engines/calendar_engine.py` rather than arbitrarily:

- **High**: Tier-1 US monetary policy, inflation, or employment releases historically repricing US 2-Year Treasury yields by >= 5 bps or XAUUSD / NAS100 by >= 0.6% within 30 minutes (FOMC, CPI, Core CPI, NFP, Core PCE, Unemployment Rate, Advance GDP).
- **Medium**: Tier-2 releases shifting intraday yield or growth expectations by 0.25%–0.60% (PPI, Retail Sales, ISM Manufacturing/Services PMI, JOLTS, Initial Jobless Claims).
- **Low**: Regional surveys or secondary revisions with limited direct 30-minute repricing unless printing an extreme surprise.
