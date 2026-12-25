"""Live Forex Factory Economic Calendar feed connector (This Week & Next Week)."""

from datetime import datetime, timezone
from typing import Any, Dict, List
import httpx

from app.core.cache import cache_manager
from app.core.config import get_settings
from app.utils.timezone import DEFAULT_DISPLAY_TZ, ensure_utc, format_dual_timestamp, utc_now


FF_FEEDS = {
    "this_week": "https://nfs.faireconomy.media/ff_calendar_thisweek.json",
    "next_week": "https://nfs.faireconomy.media/ff_calendar_nextweek.json",
}

SUPPORTED_CURRENCIES = ["USD", "EUR", "GBP", "JPY", "AUD", "CAD", "CHF", "NZD", "CNY"]


def parse_ff_events(
    raw_items: List[Dict[str, Any]],
    tz_name: str = DEFAULT_DISPLAY_TZ,
) -> List[Dict[str, Any]]:
    """Normalize Forex Factory JSON rows with accurate UTC -> Asia/Dhaka conversion."""
    parsed: List[Dict[str, Any]] = []
    for idx, item in enumerate(raw_items):
        raw_date = item.get("date")
        if not raw_date:
            continue
        try:
            dt = datetime.fromisoformat(raw_date)
            dt_utc = ensure_utc(dt)
        except Exception:
            continue

        impact_raw = (item.get("impact") or "Low").strip()
        impact = impact_raw if impact_raw in ("High", "Medium", "Low", "Holiday") else "Low"
        currency = (item.get("country") or "USD").strip().upper()
        title = (item.get("title") or "").strip()
        if not title:
            continue

        dual = format_dual_timestamp(dt_utc, tz_name)
        local_dt = dt_utc.astimezone(
            datetime.fromisoformat(dual["utc"]).tzinfo if False else None
        )
        # Extract clean date grouping key in display timezone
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


async def fetch_forex_factory_calendar(
    week: str = "this_week",
    tz_name: str = DEFAULT_DISPLAY_TZ,
) -> Dict[str, Any]:
    """Fetch live Forex Factory calendar with 15-minute caching and honest error reporting."""
    feed_key = week if week in FF_FEEDS else "this_week"
    url = FF_FEEDS[feed_key]
    cache_key = f"ff_calendar:{feed_key}"

    raw_items = cache_manager.get(cache_key)
    from_cache = raw_items is not None

    if raw_items is None:
        settings = get_settings()
        try:
            async with httpx.AsyncClient(timeout=settings.HTTP_TIMEOUT_SECONDS) as client:
                resp = await client.get(
                    url, headers={"User-Agent": settings.HTTP_USER_AGENT}
                )
                resp.raise_for_status()
                raw_items = resp.json()
            if isinstance(raw_items, list):
                cache_manager.set(cache_key, raw_items, ttl_seconds=900)
            else:
                raw_items = []
        except Exception as exc:
            return {
                "status": "ERROR",
                "week": feed_key,
                "error_message": f"Could not fetch live Forex Factory feed: {exc}",
                "events": [],
                "currencies": SUPPORTED_CURRENCIES,
                "as_of": format_dual_timestamp(utc_now(), tz_name),
            }

    events = parse_ff_events(raw_items, tz_name=tz_name)
    return {
        "status": "OK",
        "week": feed_key,
        "cached": from_cache,
        "source": "Forex Factory (nfs.faireconomy.media)",
        "as_of": format_dual_timestamp(utc_now(), tz_name),
        "currencies": SUPPORTED_CURRENCIES,
        "events": events,
    }
