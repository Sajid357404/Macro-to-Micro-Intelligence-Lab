"""Cross-Market Intelligence Engine: synchronized rolling correlation, relative strength, and divergence."""

from typing import Any, Dict, List
import numpy as np
import pandas as pd


CROSS_MARKET_RELATIONSHIPS = [
    {
        "pair": ("XAUUSD", "DFII10"),
        "historical_tendency": "Inverse (Negative)",
        "mechanism": "Higher 10Y US real yields raise the opportunity cost of holding non-yielding gold.",
        "divergence_explanation": "Gold rising alongside higher real yields often reflects central-bank reserve accumulation, sovereign fiscal concerns, or geopolitical risk premia.",
    },
    {
        "pair": ("XAUUSD", "DXY"),
        "historical_tendency": "Inverse (Negative)",
        "mechanism": "Gold is priced in USD globally; a stronger dollar makes gold more expensive in foreign currencies.",
        "divergence_explanation": "Simultaneous gold and USD strength can occur during acute global safe-haven flights to both assets.",
    },
    {
        "pair": ("NAS100", "DGS10"),
        "historical_tendency": "Inverse during inflation scares; Positive during healthy growth",
        "mechanism": "Long-duration tech cash flows are sensitive to the 10Y discount rate.",
        "divergence_explanation": "NAS100 climbing despite rising 10Y yields suggests earnings upgrades or AI/productivity optimism are offsetting discount-rate pressure.",
    },
    {
        "pair": ("NAS100", "VIX"),
        "historical_tendency": "Strong Inverse (Negative)",
        "mechanism": "VIX measures implied S&P 500 volatility and spikes during institutional hedging and risk-off drawdowns.",
        "divergence_explanation": "Rising VIX alongside rising NAS100 can reflect pre-event hedging (e.g., ahead of FOMC/CPI or mega-cap earnings).",
    },
]


def compute_cross_market_analysis(
    series_a: List[Dict[str, Any]],
    series_b: List[Dict[str, Any]],
    symbol_a: str,
    symbol_b: str,
    rolling_window: int = 20,
) -> Dict[str, Any]:
    """
    Align two time series strictly by synchronized UTC timestamps and compute:
    - Pearson correlation on percentage returns
    - Rolling correlation & regime shift flag
    - Relative strength change
    - Divergence detection

    Never interprets correlation as causation.
    """
    if not series_a or not series_b:
        return {
            "status": "NO_DATA",
            "pair": [symbol_a, symbol_b],
            "message": "Synchronized historical series required for both instruments before computing cross-market statistics.",
        }

    df_a = pd.DataFrame(series_a)[["timestamp_utc", "close"]].rename(columns={"close": "a"})
    df_b = pd.DataFrame(series_b)[["timestamp_utc", "close"]].rename(columns={"close": "b"})
    merged = pd.merge(df_a, df_b, on="timestamp_utc", how="inner").sort_values("timestamp_utc")

    if len(merged) < 5:
        return {
            "status": "INSUFFICIENT_OVERLAP",
            "pair": [symbol_a, symbol_b],
            "overlapping_points": len(merged),
            "message": "Fewer than 5 synchronized timestamps overlap between the two series.",
        }

    merged["ret_a"] = merged["a"].pct_change()
    merged["ret_b"] = merged["b"].pct_change()
    rets = merged.dropna()

    overall_corr = float(rets["ret_a"].corr(rets["ret_b"])) if len(rets) >= 2 else 0.0
    eff_window = min(rolling_window, max(3, len(rets)))
    rolling_corr = rets["ret_a"].rolling(eff_window).corr(rets["ret_b"]).dropna()
    latest_rolling = float(rolling_corr.iloc[-1]) if len(rolling_corr) > 0 else overall_corr

    # Relative strength (normalized ratio change over sample)
    rs_start = float(merged["a"].iloc[0] / merged["b"].iloc[0])
    rs_end = float(merged["a"].iloc[-1] / merged["b"].iloc[-1])
    rs_change_pct = ((rs_end - rs_start) / rs_start) * 100.0 if rs_start != 0 else 0.0

    # Divergence check: latest rolling correlation flips sign or deviates > 0.45 from sample baseline
    regime_shift = abs(latest_rolling - overall_corr) > 0.45

    return {
        "status": "OK",
        "pair": [symbol_a, symbol_b],
        "overlapping_points": int(len(merged)),
        "overall_return_correlation": round(overall_corr, 4),
        "rolling_window": eff_window,
        "latest_rolling_correlation": round(latest_rolling, 4),
        "relative_strength_change_pct": round(rs_change_pct, 4),
        "regime_shift_detected": regime_shift,
        "causation_caveat": (
            "Statistical correlation measures co-movement over the aligned window and does NOT "
            "establish causation. Both assets may be reacting to a shared macro factor (e.g., Fed liquidity or geopolitical risk)."
        ),
    }
