"""Historical Event Study & Backtesting Engine with strict look-ahead bias protections."""

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
import numpy as np

from app.utils.timezone import ensure_utc


EVENT_STUDY_WINDOWS: Dict[str, timedelta] = {
    "5m": timedelta(minutes=5),
    "15m": timedelta(minutes=15),
    "30m": timedelta(minutes=30),
    "1h": timedelta(hours=1),
    "4h": timedelta(hours=4),
    "1d": timedelta(days=1),
    "1-5d": timedelta(days=5),
}


class LookAheadBiasError(ValueError):
    """Raised when a backtest attempts to use data timestamped after the decision cutoff."""


def assert_no_lookahead(
    feature_timestamps_utc: List[datetime],
    decision_time_utc: datetime,
) -> None:
    """Guarantee that no input feature or economic vintage occurs after decision_time_utc."""
    cutoff = ensure_utc(decision_time_utc)
    for ts in feature_timestamps_utc:
        if ensure_utc(ts) > cutoff:
            raise LookAheadBiasError(
                f"Look-ahead bias detected: feature timestamp {ensure_utc(ts).isoformat()} "
                f"is strictly after decision cutoff {cutoff.isoformat()}."
            )


def filter_point_in_time(
    observations: List[Dict[str, Any]],
    as_of_utc: datetime,
) -> List[Dict[str, Any]]:
    """
    Filter historical economic observations to strictly those published/vintaged on or before as_of_utc.
    Prevents historical revision leakage.
    """
    cutoff = ensure_utc(as_of_utc)
    valid = []
    for obs in observations:
        vintage_raw = obs.get("vintage_date_utc") or obs.get("publication_time_utc")
        if not vintage_raw:
            continue
        vintage_dt = (
            datetime.fromisoformat(vintage_raw)
            if isinstance(vintage_raw, str)
            else vintage_raw
        )
        if ensure_utc(vintage_dt) <= cutoff:
            valid.append(obs)
    return valid


def run_event_study(
    bars: List[Dict[str, Any]],
    release_time_utc: datetime,
    expected_direction: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Compute event-study metrics across standard windows (5m, 15m, 30m, 1h, 4h, 1d, 1-5d).

    Each bar must have: {"timestamp_utc": datetime|str, "open": float, "high": float, "low": float, "close": float}.
    Handles missing bars and session gaps transparently without inventing prices.
    """
    if not bars:
        return {
            "status": "NO_MARKET_DATA",
            "release_time_utc": ensure_utc(release_time_utc).isoformat(),
            "windows": {},
            "limitations": "No historical OHLCV bars loaded for this instrument and event window.",
        }

    t0 = ensure_utc(release_time_utc)
    parsed = []
    for b in bars:
        ts = (
            datetime.fromisoformat(b["timestamp_utc"])
            if isinstance(b["timestamp_utc"], str)
            else b["timestamp_utc"]
        )
        parsed.append({**b, "dt": ensure_utc(ts)})
    parsed.sort(key=lambda x: x["dt"])

    # Anchor baseline price at the last bar at or immediately before release_time_utc
    pre_bars = [b for b in parsed if b["dt"] <= t0]
    if not pre_bars:
        return {
            "status": "MISSING_PRE_EVENT_ANCHOR",
            "release_time_utc": t0.isoformat(),
            "windows": {},
            "limitations": "No pre-release bar available to anchor baseline price without look-ahead bias.",
        }

    anchor_bar = pre_bars[-1]
    anchor_price = float(anchor_bar["close"])
    results: Dict[str, Any] = {}

    for label, delta in EVENT_STUDY_WINDOWS.items():
        end_time = t0 + delta
        window_bars = [b for b in parsed if t0 < b["dt"] <= end_time]
        if not window_bars:
            results[label] = {
                "status": "MISSING_DATA",
                "bar_count": 0,
                "absolute_return": None,
                "percentage_return": None,
                "realized_volatility_pct": None,
                "mfe_pct": None,
                "mae_pct": None,
                "directional_hit": None,
            }
            continue

        closes = np.array([float(b["close"]) for b in window_bars], dtype=float)
        highs = np.array([float(b["high"]) for b in window_bars], dtype=float)
        lows = np.array([float(b["low"]) for b in window_bars], dtype=float)

        end_price = float(closes[-1])
        abs_ret = end_price - anchor_price
        pct_ret = (abs_ret / anchor_price) * 100.0 if anchor_price != 0 else 0.0

        # Volatility of bar-to-bar returns in window
        series_for_vol = np.concatenate(([anchor_price], closes))
        bar_rets = np.diff(series_for_vol) / series_for_vol[:-1]
        realized_vol = float(np.std(bar_rets, ddof=1) * 100.0) if len(bar_rets) > 1 else 0.0

        max_up_pct = ((float(np.max(highs)) - anchor_price) / anchor_price) * 100.0
        max_down_pct = ((float(np.min(lows)) - anchor_price) / anchor_price) * 100.0

        if expected_direction and expected_direction.lower() == "bearish":
            mfe = -max_down_pct
            mae = -max_up_pct
            hit = pct_ret < 0
        elif expected_direction and expected_direction.lower() == "bullish":
            mfe = max_up_pct
            mae = max_down_pct
            hit = pct_ret > 0
        else:
            mfe = max_up_pct
            mae = max_down_pct
            hit = None

        results[label] = {
            "status": "OK",
            "bar_count": len(window_bars),
            "anchor_price": round(anchor_price, 4),
            "end_price": round(end_price, 4),
            "absolute_return": round(abs_ret, 4),
            "percentage_return": round(pct_ret, 4),
            "realized_volatility_pct": round(realized_vol, 4),
            "mfe_pct": round(mfe, 4),
            "mae_pct": round(mae, 4),
            "directional_hit": hit,
        }

    return {
        "status": "OK",
        "release_time_utc": t0.isoformat(),
        "anchor_bar_time_utc": anchor_bar["dt"].isoformat(),
        "anchor_price": anchor_price,
        "windows": results,
        "limitations": (
            "Event study reflects available OHLCV bar granularity and does not model "
            "news-release spread widening, slippage, or weekend/holiday session gaps."
        ),
    }
