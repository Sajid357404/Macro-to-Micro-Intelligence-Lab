"""Forex Factory Live Calendar & One-Click Deep Research Prediction routes."""

from typing import Optional
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field

from app.ai.deep_prediction import run_deep_event_prediction
from app.core.security import verify_api_access
from app.providers.forex_factory import fetch_forex_factory_calendar
from app.utils.timezone import DEFAULT_DISPLAY_TZ

router = APIRouter()


class DeepPredictRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=250)
    currency: str = Field(default="USD", max_length=12)
    impact: str = Field(default="High", max_length=20)
    scheduled_time_local: str = Field(default="")
    forecast: str = Field(default="")
    previous: str = Field(default="")
    actual: str = Field(default="")


@router.get("/calendar/forex-factory", tags=["Forex Factory Calendar"])
async def get_forex_factory_calendar(
    week: str = Query(default="this_week"),
    currency: Optional[str] = Query(default=None),
    impact: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    tz: str = Query(default=DEFAULT_DISPLAY_TZ),
):
    """Fetch live Forex Factory calendar events filtered by currency, impact, and news keyword."""
    result = await fetch_forex_factory_calendar(week=week, tz_name=tz)
    events = result.get("events", [])

    if currency:
        wanted = {c.strip().upper() for c in currency.split(",") if c.strip()}
        events = [e for e in events if e["currency"] in wanted]

    if impact:
        wanted_imp = {i.strip().lower() for i in impact.split(",") if i.strip()}
        events = [e for e in events if e["impact"].lower() in wanted_imp]

    if search:
        q = search.strip().lower()
        events = [
            e
            for e in events
            if q in e["title"].lower() or q in e["currency"].lower()
        ]

    return {**result, "events": events, "total_events": len(events)}


@router.post(
    "/calendar/predict",
    tags=["Forex Factory Calendar"],
    dependencies=[Depends(verify_api_access)],
)
async def predict_calendar_event(payload: DeepPredictRequest):
    """Run one-click deep research & probability prediction for a calendar news event."""
    return await run_deep_event_prediction(
        title=payload.title,
        currency=payload.currency,
        impact=payload.impact,
        scheduled_time_local=payload.scheduled_time_local,
        forecast=payload.forecast,
        previous=payload.previous,
        actual=payload.actual,
    )
