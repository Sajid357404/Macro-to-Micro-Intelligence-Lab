# Backtesting & Historical Event-Study Guide

## Event-Study Windows
`backend/app/backtesting/event_study.py` evaluates historical market reactions across 7 standardized post-release windows:
- `5m`, `15m`, `30m`, `1h`, `4h`, `1d` (1 session), and `1-5d` (5 sessions).

## Metrics Computed
- Absolute return & percentage return anchored to the **last bar at or strictly before `release_time_utc`**.
- Realized bar-to-bar volatility (%) inside the window.
- **MFE** (Maximum Favourable Excursion %) and **MAE** (Maximum Adverse Excursion %).
- Directional hit rate (when an expected direction is supplied).

## Bias Prevention Controls
- **Look-Ahead Bias Guard (`assert_no_lookahead`)**: Raises `LookAheadBiasError` if any feature timestamp exceeds the decision cutoff.
- **Revision Leakage Guard (`filter_point_in_time`)**: Uses ALFRED `vintage_date_utc` / `publication_time_utc` to exclude economic data revisions published after the historical evaluation timestamp.
- **Documented Limitations**: OHLCV bar studies do not capture sub-second news spread widening, broker slippage, or weekend/holiday liquidity gaps.
