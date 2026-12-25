"""UTC storage and user-timezone display utilities (defaulting to Asia/Dhaka)."""

from datetime import datetime, timezone
from typing import Optional
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

DEFAULT_DISPLAY_TZ = "Asia/Dhaka"


def utc_now() -> datetime:
    """Return timezone-aware current UTC datetime."""
    return datetime.now(timezone.utc)


def ensure_utc(dt: datetime) -> datetime:
    """Normalize any naive or aware datetime to timezone-aware UTC."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def get_zoneinfo(tz_name: Optional[str] = None) -> ZoneInfo:
    """Resolve an IANA timezone string, falling back to Asia/Dhaka."""
    target = tz_name or DEFAULT_DISPLAY_TZ
    try:
        return ZoneInfo(target)
    except ZoneInfoNotFoundError as exc:
        raise ValueError(f"Unsupported timezone: {target}") from exc


def to_display_timezone(
    dt: Optional[datetime], tz_name: str = DEFAULT_DISPLAY_TZ
) -> Optional[datetime]:
    """Convert a UTC (or aware) datetime to the requested display timezone."""
    if dt is None:
        return None
    utc_dt = ensure_utc(dt)
    return utc_dt.astimezone(get_zoneinfo(tz_name))


def format_dual_timestamp(
    dt: Optional[datetime], tz_name: str = DEFAULT_DISPLAY_TZ
) -> dict[str, Optional[str]]:
    """Return both canonical UTC ISO string and localized display string."""
    if dt is None:
        return {"utc": None, "local": None, "timezone": tz_name}
    utc_dt = ensure_utc(dt)
    local_dt = utc_dt.astimezone(get_zoneinfo(tz_name))
    return {
        "utc": utc_dt.isoformat(),
        "local": local_dt.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "timezone": tz_name,
    }
