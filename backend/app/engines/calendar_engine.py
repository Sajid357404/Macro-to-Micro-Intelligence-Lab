"""Economic Calendar Engine: documented importance methodology and Asia/Dhaka time formatting."""

from datetime import datetime
from typing import Any, Dict, Optional

from app.utils.timezone import DEFAULT_DISPLAY_TZ, format_dual_timestamp


IMPORTANCE_METHODOLOGY = {
    "High": {
        "criteria": (
            "Tier-1 US monetary policy decisions, inflation, or labor releases that historically "
            "reprice US 2-Year Treasury yields by >= 5 bps or move XAUUSD / NAS100 by >= 0.6% within 30 minutes."
        ),
        "examples": ["FOMC Rate Decision", "US CPI / Core CPI", "Nonfarm Payrolls (NFP)", "Core PCE", "US Advance GDP"],
    },
    "Medium": {
        "criteria": (
            "Tier-2 macro releases that shift intraday growth or yield expectations moderately "
            "(typical 30-min move 0.25%–0.60%) or confirm/contradict Tier-1 trends."
        ),
        "examples": ["US PPI", "Retail Sales", "ISM Manufacturing / Services PMI", "JOLTS", "Initial Jobless Claims"],
    },
    "Low": {
        "criteria": (
            "Regional surveys, secondary revisions, or lagging indicators with limited direct "
            "30-minute market repricing unless printing an extreme multi-sigma surprise."
        ),
        "examples": ["Regional Fed Surveys", "Wholesale Inventories", "Final GDP Revisions (when unchanged)"],
    },
}


def classify_event_importance(event_name: str) -> tuple[str, str]:
    """Deterministically assign importance using the documented methodology rather than arbitrary guesses."""
    lower = event_name.lower()
    high_keywords = ["fomc", "federal funds", "cpi", "nonfarm", "nfp", "core pce", "unemployment rate", "advance gdp", "powell"]
    medium_keywords = ["ppi", "retail sales", "ism", "pmi", "jolts", "jobless claims", "consumer confidence", "treasury auction"]

    if any(k in lower for k in high_keywords):
        return "High", IMPORTANCE_METHODOLOGY["High"]["criteria"]
    if any(k in lower for k in medium_keywords):
        return "Medium", IMPORTANCE_METHODOLOGY["Medium"]["criteria"]
    return "Low", IMPORTANCE_METHODOLOGY["Low"]["criteria"]


def format_calendar_release(
    *,
    event_name: str,
    country: str,
    institution: str,
    scheduled_time_utc: datetime,
    status: str,
    previous_value: Optional[float],
    revised_previous_value: Optional[float],
    consensus_value: Optional[float],
    actual_value: Optional[float],
    unit: str,
    source_name: str,
    source_url: Optional[str],
    publication_time_utc: Optional[datetime],
    asset_relevance: list[str],
    tz_name: str = DEFAULT_DISPLAY_TZ,
) -> Dict[str, Any]:
    """Format a calendar release distinguishing scheduled event time from publication time."""
    importance, methodology_note = classify_event_importance(event_name)
    has_revision = (
        revised_previous_value is not None
        and previous_value is not None
        and revised_previous_value != previous_value
    )
    return {
        "event": event_name,
        "country": country,
        "institution": institution,
        "importance": importance,
        "importance_methodology": methodology_note,
        "asset_relevance": asset_relevance,
        "scheduled_time": format_dual_timestamp(scheduled_time_utc, tz_name),
        "publication_time": format_dual_timestamp(publication_time_utc, tz_name),
        "event_status": status,
        "previous": previous_value,
        "consensus": consensus_value,
        "actual": actual_value,
        "revision": revised_previous_value,
        "has_revision": has_revision,
        "unit": unit,
        "source": source_name,
        "source_url": source_url,
    }
