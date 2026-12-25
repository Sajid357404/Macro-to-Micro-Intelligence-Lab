# API Setup & Credentials Guide

All API keys are loaded strictly by the **FastAPI backend** from `.env`. Never place API keys in `frontend/` code or `NEXT_PUBLIC_*` variables.

| Provider | Environment Variable | Tier / Cost | Used For | Registration URL |
|---|---|---|---|---|
| FRED & ALFRED | `FRED_API_KEY` | Free | US CPI, Core PCE, NFP, 2Y/10Y/TIPS Real Yields, Fed Balance Sheet, ALFRED point-in-time vintages | https://fred.stlouisfed.org/docs/api/api_key.html |
| BLS Public API | `BLS_API_KEY` | Free (Optional for v2) | Higher daily quota (500/day vs 25/day) for CPI, NFP, PPI, Unemployment | https://data.bls.gov/registrationEngine/ |
| BEA API | `BEA_API_KEY` | Free | Official US GDP & PCE NIPA tables | https://apps.bea.gov/API/signup/ |
| US Treasury Fiscal Data | None required | Public | Average interest rates & Treasury liquidity | https://fiscaldata.treasury.gov/ |
| CFTC COT (Socrata) | None required | Public | Weekly COMEX Gold (088691) & CME Nasdaq-100 (209742) COT positioning | https://publicreporting.cftc.gov/ |
| Official RSS Feeds | None required | Public | Federal Reserve Press Releases, Speeches, BLS Latest | https://www.federalreserve.gov/feeds/feeds.htm |
| Twelve Data | `TWELVE_DATA_API_KEY` | Free tier (delayed) / Paid | Reference quotes for XAUUSD, NDX, DXY, SPX, VIX | https://twelvedata.com/ |
| Google Gemini API | `GEMINI_API_KEY` | Free / Paid tier | AI Research Assistant & Academy reasoning evaluation | https://ai.google.dev/ |
| CME Group Market Data | `CME_API_KEY` | Licensed / Paid | Real-time COMEX GC & CME NQ Level-1/Level-2 order book & tick prints | https://www.cmegroup.com/market-data.html |

## Security Protection
Set `API_ACCESS_KEY` in `.env` when deploying to any shared/cloud server. When set, all mutating endpoints (`POST`/`PUT`/`DELETE`) require the `X-API-Key` HTTP header verified with constant-time comparison (`hmac.compare_digest`).
