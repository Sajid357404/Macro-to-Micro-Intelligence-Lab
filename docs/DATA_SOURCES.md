# Data Sources, Frequency & Licensing Disclosures

## Legitimate Free & Public Sources
- **FRED / ALFRED**: Federal Reserve Bank of St. Louis. Supports `realtime_start`/`realtime_end` vintage queries so backtests use point-in-time numbers rather than retroactively revised series.
- **BLS & BEA**: Primary US government sources for CPI, Core CPI, NFP, Unemployment, PPI, GDP, and Core PCE.
- **US Treasury Fiscal Data**: Public API with no API key required.
- **CFTC Commitment of Traders (COT)**: Public Socrata API (`088691` for COMEX Gold, `209742` for CME Nasdaq-100). Structural 3-day lag (Tuesday positions published Friday 15:30 ET).
- **Official Institutional RSS**: Federal Reserve press releases, Fed speeches, and BLS announcements.

## Market Data & Exchange Order Flow Boundaries
- **XAUUSD vs COMEX GC**: XAUUSD is a decentralized OTC spot market with no central order book. COMEX GC is an exchange-traded futures contract with official volume, open interest, expiry, and rollover basis. Never represent COMEX order-book liquidity as the XAUUSD spot order book.
- **NAS100 vs CME NQ**: Distinguish between the NDX cash index, broker CFDs, QQQ ETF, and CME E-mini Nasdaq-100 futures (NQ).
- **Paid / Licensed Feeds**: Real-time CME Level-2 order book, OPRA/CME options implied volatility, and dealer gamma exposure require paid institutional licenses. Where unconfigured, this application explicitly marks them `UNAVAILABLE` or `LICENSED_FEED_REQUIRED` and never fabricates data.
