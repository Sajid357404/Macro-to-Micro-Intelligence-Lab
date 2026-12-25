"""Tests for timezone conversions, event parsing, look-ahead bias guards, backtesting, microstructure, and cross-market engines."""

from datetime import datetime, timedelta, timezone
import pytest

from app.backtesting.event_study import (
    LookAheadBiasError,
    assert_no_lookahead,
    filter_point_in_time,
    run_event_study,
)
from app.engines.calendar_engine import classify_event_importance, format_calendar_release
from app.engines.cross_market_engine import compute_cross_market_analysis
from app.engines.microstructure_engine import compute_microstructure_metrics
from app.providers.market_and_news import OfficialRSSNewsProvider
from app.utils.timezone import format_dual_timestamp, to_display_timezone


def test_utc_to_asia_dhaka_conversion():
    # 13:30 UTC (US CPI 08:30 EST) must equal 19:30 Asia/Dhaka (UTC+6)
    utc_dt = datetime(2026, 1, 15, 13, 30, 0, tzinfo=timezone.utc)
    dhaka_dt = to_display_timezone(utc_dt, "Asia/Dhaka")
    assert dhaka_dt is not None
    assert dhaka_dt.hour == 19
    assert dhaka_dt.minute == 30
    dual = format_dual_timestamp(utc_dt, "Asia/Dhaka")
    assert dual["timezone"] == "Asia/Dhaka"
    assert "19:30:00" in dual["local"]


def test_event_importance_and_publication_vs_scheduled_time():
    imp, note = classify_event_importance("US Core CPI YoY")
    assert imp == "High"
    assert "2-Year" in note

    sched = datetime(2026, 2, 12, 13, 30, tzinfo=timezone.utc)
    pub = datetime(2026, 2, 12, 13, 30, 4, tzinfo=timezone.utc)
    formatted = format_calendar_release(
        event_name="US Core CPI YoY",
        country="US",
        institution="BLS",
        scheduled_time_utc=sched,
        status="RELEASED",
        previous_value=3.2,
        revised_previous_value=3.3,
        consensus_value=3.1,
        actual_value=3.2,
        unit="%",
        source_name="BLS",
        source_url="https://www.bls.gov/cpi/",
        publication_time_utc=pub,
        asset_relevance=["XAUUSD", "NAS100"],
    )
    assert formatted["has_revision"] is True
    assert formatted["scheduled_time"]["utc"] != formatted["publication_time"]["utc"]


def test_lookahead_bias_protection_and_point_in_time_filter():
    decision = datetime(2026, 3, 1, 13, 30, tzinfo=timezone.utc)
    future_ts = datetime(2026, 3, 1, 14, 0, tzinfo=timezone.utc)
    with pytest.raises(LookAheadBiasError):
        assert_no_lookahead([future_ts], decision)

    observations = [
        {"series_id": "CPI", "value": 3.1, "vintage_date_utc": "2026-02-12T13:30:00+00:00"},
        {"series_id": "CPI", "value": 3.2, "vintage_date_utc": "2026-03-12T13:30:00+00:00"},
    ]
    pit = filter_point_in_time(observations, decision)
    assert len(pit) == 1
    assert pit[0]["value"] == 3.1


def test_event_study_calculations_and_missing_data_handling():
    t0 = datetime(2026, 4, 10, 12, 30, tzinfo=timezone.utc)
    bars = [
        {"timestamp_utc": (t0 - timedelta(minutes=5)).isoformat(), "open": 2300, "high": 2302, "low": 2299, "close": 2300},
        {"timestamp_utc": (t0 + timedelta(minutes=5)).isoformat(), "open": 2300, "high": 2315, "low": 2295, "close": 2310},
        {"timestamp_utc": (t0 + timedelta(minutes=15)).isoformat(), "open": 2310, "high": 2320, "low": 2305, "close": 2318},
    ]
    res = run_event_study(bars, t0, expected_direction="bullish")
    assert res["status"] == "OK"
    assert res["windows"]["5m"]["absolute_return"] == 10.0
    assert res["windows"]["5m"]["directional_hit"] is True
    assert res["windows"]["15m"]["mfe_pct"] > 0

    # Empty data handled honestly
    empty_res = run_event_study([], t0)
    assert empty_res["status"] == "NO_MARKET_DATA"


def test_microstructure_vwap_profile_and_otc_disclosure():
    bars = [
        {"open": 2300, "high": 2305, "low": 2298, "close": 2304, "volume": 1000, "ask_volume": 650, "bid_volume": 350},
        {"open": 2304, "high": 2310, "low": 2302, "close": 2309, "volume": 1500, "ask_volume": 950, "bid_volume": 550},
    ]
    res = compute_microstructure_metrics(bars, instrument="GC", price_bins=10)
    assert res["status"] == "OK"
    assert res["market_structure"]["centralized_order_book"] is True
    assert res["metrics"]["net_volume_delta"] == 700.0
    assert res["metrics"]["val"] <= res["metrics"]["poc"] <= res["metrics"]["vah"]

    xau = compute_microstructure_metrics([], instrument="XAUUSD")
    assert xau["status"] == "NO_DATA"
    assert xau["market_structure"]["centralized_order_book"] is False


def test_cross_market_synchronized_correlation():
    base = datetime(2026, 5, 1, 0, 0, tzinfo=timezone.utc)
    # Realistic oscillating opposite-direction daily return shocks
    gold_closes = [2300, 2323, 2305, 2340, 2315, 2360, 2345, 2380, 2350, 2395]
    real_yields = [2.20, 2.15, 2.19, 2.11, 2.17, 2.07, 2.10, 2.02, 2.09, 1.98]
    s_a = [{"timestamp_utc": (base + timedelta(days=i)).isoformat(), "close": gold_closes[i]} for i in range(10)]
    s_b = [{"timestamp_utc": (base + timedelta(days=i)).isoformat(), "close": real_yields[i]} for i in range(10)]
    res = compute_cross_market_analysis(s_a, s_b, "XAUUSD", "DFII10", rolling_window=5)
    assert res["status"] == "OK"
    assert res["overall_return_correlation"] < -0.9
    assert "causation" in res["causation_caveat"].lower()


def test_rss_xml_parser():
    xml = """<?xml version="1.0"?>
    <rss version="2.0"><channel>
      <item>
        <title>Federal Reserve issues FOMC statement</title>
        <link>https://www.federalreserve.gov/newsevents/pressreleases/monetary20260128a.htm</link>
        <description>Official FOMC release.</description>
        <pubDate>Wed, 28 Jan 2026 19:00:00 +0000</pubDate>
      </item>
    </channel></rss>"""
    items = OfficialRSSNewsProvider.parse_rss_xml(xml, "Federal Reserve", "monetary_policy", ["XAUUSD"])
    assert len(items) == 1
    assert items[0]["published_at_utc"].startswith("2026-01-28T19:00:00")
