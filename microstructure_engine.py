"""Market Microstructure & Order Flow Engine.

Enforces strict market-structure honesty:
- XAUUSD is an OTC spot market (no centralized exchange order book).
- COMEX GC is exchange-traded gold futures (distinct contract, expiry, rollover, basis).
- NAS100 cash index / CFDs / QQQ ETF are distinct from CME E-mini Nasdaq-100 (NQ) futures.
"""

from typing import Any, Dict, List
import numpy as np


MARKET_STRUCTURE_DISCLOSURES = {
    "XAUUSD": {
        "market_type": "OTC_SPOT",
        "centralized_order_book": False,
        "disclosure": (
            "XAUUSD is a decentralized over-the-counter (OTC) spot market. Broker tick volume "
            "reflects single-dealer or liquidity-provider activity, NOT global centralized depth. "
            "COMEX GC futures order flow is related via arbitrage/EFP basis but is NOT the XAUUSD spot order book."
        ),
    },
    "GC": {
        "market_type": "EXCHANGE_FUTURES",
        "centralized_order_book": True,
        "disclosure": (
            "COMEX Gold Futures (GC) trade on a centralized CME Globex order book with official volume, "
            "open interest, and contract expiries. Requires a licensed CME market data feed for live L1/L2 depth."
        ),
    },
    "NAS100": {
        "market_type": "INDEX_REFERENCE",
        "centralized_order_book": False,
        "disclosure": (
            "NAS100 (NDX) is a calculated equity index of 100 Nasdaq-listed non-financial companies. "
            "Distinguish clearly between NDX cash index, broker CFDs, QQQ ETF volume, and CME NQ futures order flow."
        ),
    },
    "NQ": {
        "market_type": "EXCHANGE_FUTURES",
        "centralized_order_book": True,
        "disclosure": (
            "CME E-mini Nasdaq-100 Futures (NQ) trade on a centralized exchange order book with "
            "verifiable bid/ask trade prints, depth, and open interest (licensed feed required for real-time L2)."
        ),
    },
}


def compute_microstructure_metrics(
    bars: List[Dict[str, Any]],
    instrument: str = "GC",
    price_bins: int = 24,
) -> Dict[str, Any]:
    """
    Calculate VWAP, Volume Delta, Cumulative Volume Delta (CVD), Volume Profile (POC, VAH, VAL),
    order-flow imbalance proxy, and absorption candidates from real OHLCV / bid-ask bars.

    Never fabricates metrics when `bars` is empty.
    """
    disclosure = MARKET_STRUCTURE_DISCLOSURES.get(
        instrument.upper(),
        {
            "market_type": "UNKNOWN",
            "centralized_order_book": False,
            "disclosure": "Verify exchange vs OTC data provenance before interpreting order flow.",
        },
    )

    if not bars:
        return {
            "status": "NO_DATA",
            "instrument": instrument.upper(),
            "market_structure": disclosure,
            "metrics": None,
            "message": (
                "No intraday OHLCV or tick/footprint data loaded for this instrument. "
                "Connect a licensed market/futures feed or upload historical session bars to run microstructure analysis."
            ),
        }

    closes = np.array([float(b["close"]) for b in bars], dtype=float)
    highs = np.array([float(b["high"]) for b in bars], dtype=float)
    lows = np.array([float(b["low"]) for b in bars], dtype=float)
    opens = np.array([float(b["open"]) for b in bars], dtype=float)
    volumes = np.array([float(b.get("volume") or 0.0) for b in bars], dtype=float)

    typical_prices = (highs + lows + closes) / 3.0
    total_vol = float(np.sum(volumes))
    vwap = float(np.sum(typical_prices * volumes) / total_vol) if total_vol > 0 else float(np.mean(typical_prices))

    # Bid/Ask volume delta: use exact ask_volume/bid_volume if present, else close-location proxy (clearly labeled)
    has_true_bid_ask = all("ask_volume" in b and "bid_volume" in b for b in bars)
    deltas: list[float] = []
    cvd_series: list[float] = []
    running_cvd = 0.0
    absorption_bars = 0

    for i, b in enumerate(bars):
        vol = float(volumes[i])
        if has_true_bid_ask:
            delta = float(b["ask_volume"]) - float(b["bid_volume"])
        else:
            bar_range = max(highs[i] - lows[i], 1e-9)
            buy_ratio = (closes[i] - lows[i]) / bar_range
            delta = vol * (2.0 * buy_ratio - 1.0)
        deltas.append(delta)
        running_cvd += delta
        cvd_series.append(round(running_cvd, 2))

        # Absorption heuristic: high volume (>1.5x avg) with small body relative to range
        avg_vol = total_vol / max(len(bars), 1)
        body = abs(closes[i] - opens[i])
        rng = max(highs[i] - lows[i], 1e-9)
        if avg_vol > 0 and vol > 1.5 * avg_vol and (body / rng) < 0.25:
            absorption_bars += 1

    # Volume Profile: POC, VAH, VAL (70% Value Area)
    p_min, p_max = float(np.min(lows)), float(np.max(highs))
    if p_max == p_min:
        p_max = p_min + 1.0
    edges = np.linspace(p_min, p_max, price_bins + 1)
    hist_vols = np.zeros(price_bins, dtype=float)
    for tp, vol in zip(typical_prices, volumes):
        idx = min(int(((tp - p_min) / (p_max - p_min)) * price_bins), price_bins - 1)
        hist_vols[idx] += vol

    poc_idx = int(np.argmax(hist_vols))
    poc_price = float((edges[poc_idx] + edges[poc_idx + 1]) / 2.0)

    # Expand outward from POC until 70% of total volume is captured
    va_target = 0.70 * float(np.sum(hist_vols))
    low_i = high_i = poc_idx
    captured = float(hist_vols[poc_idx])
    while captured < va_target and (low_i > 0 or high_i < price_bins - 1):
        left_v = float(hist_vols[low_i - 1]) if low_i > 0 else -1.0
        right_v = float(hist_vols[high_i + 1]) if high_i < price_bins - 1 else -1.0
        if right_v >= left_v and high_i < price_bins - 1:
            high_i += 1
            captured += right_v
        elif low_i > 0:
            low_i -= 1
            captured += left_v
        else:
            break

    vah = float(edges[high_i + 1])
    val = float(edges[low_i])

    # Realized intraday bar volatility
    bar_rets = np.diff(closes) / closes[:-1] if len(closes) > 1 else np.array([0.0])
    volatility_pct = float(np.std(bar_rets) * 100.0)

    imbalance_ratio = (float(np.sum(deltas)) / total_vol) if total_vol > 0 else 0.0

    profile_bins = [
        {
            "price_mid": round(float((edges[i] + edges[i + 1]) / 2.0), 4),
            "volume": round(float(hist_vols[i]), 2),
        }
        for i in range(price_bins)
    ]

    return {
        "status": "OK",
        "instrument": instrument.upper(),
        "market_structure": disclosure,
        "delta_methodology": (
            "EXACT_EXCHANGE_BID_ASK_PRINTS"
            if has_true_bid_ask
            else "OHLC_CLOSE_LOCATION_PROXY (Not true exchange bid/ask footprint)"
        ),
        "metrics": {
            "bar_count": len(bars),
            "total_volume": round(total_vol, 2),
            "session_vwap": round(vwap, 4),
            "poc": round(poc_price, 4),
            "vah": round(vah, 4),
            "val": round(val, 4),
            "net_volume_delta": round(float(np.sum(deltas)), 2),
            "latest_cvd": cvd_series[-1] if cvd_series else 0.0,
            "order_flow_imbalance_ratio": round(imbalance_ratio, 4),
            "absorption_candidate_bars": absorption_bars,
            "realized_volatility_pct": round(volatility_pct, 4),
        },
        "volume_profile": profile_bins,
        "cvd_series": cvd_series,
    }
