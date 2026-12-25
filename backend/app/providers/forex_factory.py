"""Resilient Economic Calendar connector: Forex Factory (JSON/XML) + Official FRED Release Calendar Fallback."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List
import xml.etree.ElementTree as ET
import httpx

from app.core.cache import cache_manager
from app.core.config import get_settings
from app.engines.calendar_engine import classify_event_importance
from app.utils.timezone import DEFAULT_DISPLAY_TZ, ensure_utc, format_dual_timestamp, utc_now


FF_JSON_FEEDS = {
    "this_week": "https://nfs.faireconomy.media/ff_calendar_thisweek.json",
    "next_week": "https://nfs.faireconomy.media/ff_calendar_nextweek.json",
}

FF_XML_FEEDS = {
    "this_week": "https://nfs.faireconomy.media/ff_calendar_thisweek.xml",
    "next_week": "https://nfs.faireconomy.media/ff_calendar_nextweek.xml",
}

SUPPORTED_CURRENCIES = ["USD", "EUR", "GBP", "JPY", "AUD", "CAD", "CHF", "NZD", "CNY"]

MAJOR_FRED_KEYWORDS = [
    "consumer price index",
    "employment situation",
    "personal income and outlays",
    "gross domestic product",
    "producer price index",
    "advance monthly sales for retail",
    "fomc",
    "unemployment insurance weekly claims",
    "job openings and labor turnover",
    "industrial production",
    "h.4.1",
    "h.15",
    "university of michigan",
    "durable goods",
    "housing starts",
    "existing home sales",
    "new residential sales",
    "ism",
]


def parse_ff_events(
    raw_items: List[Dict[str, Any]],
    tz_name: str = DEFAULT_DISPLAY_TZ,
) -> List[Dict[str, Any]]:
    parsed: List[Dict[str, Any]] = []
    for idx, item in enumerate(raw_items):
        raw_date = item.get("date")
        if not raw_date:
            continue
        try:
            dt_utc = ensure_utc(datetime.fromisoformat(raw_date))
        except Exception:
            continue

        impact_raw = (item.get("impact") or "Low").strip()
        impact = impact_raw if impact_raw in ("High", "Medium", "Low", "Holiday") else "Low"
        currency = (item.get("country") or "USD").strip().upper()
        title = (item.get("title") or "").strip()
        if not title:
            continue

        dual = format_dual_timestamp(dt_utc, tz_name)
        date_day = dual["local"].split(" ")[0] if dual["local"] else dt_utc.strftime("%Y-%m-%d")
        time_hm = dual["local"].split(" ")[1][:5] if dual["local"] and " " in dual["local"] else ""

        parsed.append(
            {
                "id": f"ff-{currency.lower()}-{idx}-{int(dt_utc.timestamp())}",
                "title": title,
                "currency": currency,
                "impact": impact,
                "date_utc": dt_utc.isoformat(),
                "date_local": dual["local"],
                "day_key": date_day,
                "time_hm": time_hm,
                "timezone": tz_name,
                "actual": item.get("actual") or "",
                "forecast": item.get("forecast") or "",
                "previous": item.get("previous") or "",
                "source": "Forex Factory Calendar Feed",
            }
        )
    parsed.sort(key=lambda x: x["date_utc"])
    return parsed


def _parse_ff_xml(xml_text: str, tz_name: str = DEFAULT_DISPLAY_TZ) -> List[Dict[str, Any]]:
    root = ET.fromstring(xml_text)
    parsed: List[Dict[str, Any]] = []
    for idx, ev in enumerate(root.findall(".//event")):
        title = (ev.findtext("title") or "").strip()
        currency = (ev.findtext("country") or "USD").strip().upper()
        date_str = (ev.findtext("date") or "").strip()
        time_str = (ev.findtext("time") or "12:00pm").strip().lower()
        impact_raw = (ev.findtext("impact") or "Low").strip()
        impact = impact_raw if impact_raw in ("High", "Medium", "Low", "Holiday") else "Low"
        if not title or not date_str:
            continue
        try:
            dt_naive = datetime.strptime(f"{date_str} {time_str}", "%m-%d-%Y %I:%M%p")
            dt_utc = dt_naive.replace(tzinfo=timezone.utc)
        except Exception:
            try:
                dt_utc = datetime.strptime(date_str, "%m-%d-%Y").replace(
                    hour=13, minute=30, tzinfo=timezone.utc
                )
            except Exception:
                continue

        dual = format_dual_timestamp(dt_utc, tz_name)
        date_day = dual["local"].split(" ")[0] if dual["local"] else dt_utc.strftime("%Y-%m-%d")
        time_hm = dual["local"].split(" ")[1][:5] if dual["local"] and " " in dual["local"] else ""
        parsed.append(
            {
                "id": f"ffx-{currency.lower()}-{idx}-{int(dt_utc.timestamp())}",
                "title": title,
                "currency": currency,
                "impact": impact,
                "date_utc": dt_utc.isoformat(),
                "date_local": dual["local"],
                "day_key": date_day,
                "time_hm": time_hm,
                "timezone": tz_name,
                "actual": (ev.findtext("actual") or "").strip(),
                "forecast": (ev.findtext("forecast") or "").strip(),
                "previous": (ev.findtext("previous") or "").strip(),
                "source": "Forex Factory XML Feed",
            }
        )
    parsed.sort(key=lambda x: x["date_utc"])
    return parsed


async def _fetch_fred_release_calendar(
    week: str, tz_name: str
) -> List[Dict[str, Any]]:
    settings = get_settings()
    if not settings.FRED_API_KEY:
        return []

    now = utc_now()
    monday = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    if week == "next_week":
        start_dt = monday + timedelta(days=7)
        end_dt = start_dt + timedelta(days=6)
    else:
        start_dt = monday
        end_dt = monday + timedelta(days=6)

    params = {
        "api_key": settings.FRED_API_KEY,
        "file_type": "json",
        "realtime_start": start_dt.strftime("%Y-%m-%d"),
        "realtime_end": end_dt.strftime("%Y-%m-%d"),
        "include_release_dates_with_no_data": "true",
        "sort_order": "asc",
        "limit": 200,
    }
    async with httpx.AsyncClient(timeout=settings.HTTP_TIMEOUT_SECONDS) as client:
        resp = await client.get(
            "https://api.stlouisfed.org/fred/releases/dates",
            params=params,
            headers={"User-Agent": settings.HTTP_USER_AGENT},
        )
        resp.raise_for_status()
        rows = resp.json().get("release_dates", [])

    events: List[Dict[str, Any]] = []
    seen = set()
    for idx, row in enumerate(rows):
        name = (row.get("release_name") or "").strip()
        date_str = (row.get("date") or "").strip()
        if not name or not date_str:
            continue

        name_l = name.lower()
        is_major = any(k in name_l for k in MAJOR_FRED_KEYWORDS)
        if len(rows) > 40 and not is_major:
            continue

        key = (name, date_str)
        if key in seen:
            continue
        seen.add(key)

        hour_utc = 19 if "fomc" in name_l else 13
        min_utc = 0 if "fomc" in name_l else 30
        dt_utc = datetime.fromisoformat(date_str).replace(
            hour=hour_utc, minute=min_utc, tzinfo=timezone.utc
        )
        impact, _ = classify_event_importance(name)
        if "personal income and outlays" in name_l or "employment situation" in name_l:
            impact = "High"
        elif "producer price index" in name_l or "h.4.1" in name_l or "weekly claims" in name_l:
            impact = "Medium"

        dual = format_dual_timestamp(dt_utc, tz_name)
        date_day = dual["local"].split(" ")[0] if dual["local"] else date_str
        time_hm = dual["local"].split(" ")[1][:5] if dual["local"] and " " in dual["local"] else ""

        events.append(
            {
                "id": f"fred-{row.get('release_id', idx)}-{date_str}",
                "title": name,
                "currency": "USD",
                "impact": impact,
                "date_utc": dt_utc.isoformat(),
                "date_local": dual["local"],
                "day_key": date_day,
                "time_hm": time_hm,
                "timezone": tz_name,
                "actual": "",
                "forecast": "Click Prediction",
                "previous": "",
                "source": "Official FRED Release Calendar (St. Louis Fed)",
            }
        )
    events.sort(key=lambda x: x["date_utc"])
    return events


async def fetch_forex_factory_calendar(
    week: str = "this_week",
    tz_name: str = DEFAULT_DISPLAY_TZ,
) -> Dict[str, Any]:
    feed_key = week if week in FF_JSON_FEEDS else "this_week"
    cache_key = f"econ_calendar_v2:{feed_key}:{tz_name}"

    cached = cache_manager.get(cache_key)
    if cached is not None:
        return {**cached, "cached": True}

    browser_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125.0.0.0 Safari/537.36",
        "Accept": "application/json, application/xml, text/xml, */*",
    }

    errors: List[str] = []

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(FF_JSON_FEEDS[feed_key], headers=browser_headers)
            resp.raise_for_status()
            raw_items = resp.json()
            if isinstance(raw_items, list) and raw_items:
                events = parse_ff_events(raw_items, tz_name=tz_name)
                result = {
                    "status": "OK",
                    "week": feed_key,
                    "cached": False,
                    "source": "Forex Factory Calendar (Live JSON)",
                    "as_of": format_dual_timestamp(utc_now(), tz_name),
                    "currencies": SUPPORTED_CURRENCIES,
                    "events": events,
                }
                cache_manager.set(cache_key, result, ttl_seconds=3600)
                return result
    except Exception as exc:
        errors.append(f"FF JSON: {exc}")

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(FF_XML_FEEDS[feed_key], headers=browser_headers)
            resp.raise_for_status()
            events = _parse_ff_xml(resp.text, tz_name=tz_name)
            if events:
                result = {
                    "status": "OK",
                    "week": feed_key,
                    "cached": False,
                    "source": "Forex Factory Calendar (Live XML)",
                    "as_of": format_dual_timestamp(utc_now(), tz_name),
                    "currencies": SUPPORTED_CURRENCIES,
                    "events": events,
                }
                cache_manager.set(cache_key, result, ttl_seconds=3600)
                return result
    except Exception as exc:
        errors.append(f"FF XML: {exc}")

    try:
        fred_events = await _fetch_fred_release_calendar(feed_key, tz_name=tz_name)
        if fred_events:
            result = {
                "status": "OK",
                "week": feed_key,
                "cached": False,
                "source": "Official FRED Release Calendar (Fallback — Forex Factory rate-limited shared cloud IP)",
                "as_of": format_dual_timestamp(utc_now(), tz_name),
                "currencies": SUPPORTED_CURRENCIES,
                "events": fred_events,
            }
            cache_manager.set(cache_key, result, ttl_seconds=3600)
            return result
    except Exception as exc:
        errors.append(f"FRED Calendar: {exc}")

    return {
        "status": "ERROR",
        "week": feed_key,
        "error_message": "All live calendar feeds temporarily unavailable: " + " | ".join(errors),
        "events": [],
        "currencies": SUPPORTED_CURRENCIES,
        "as_of": format_dual_timestamp(utc_now(), tz_name),
    }
