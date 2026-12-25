"""Core API routes: Health, Dashboard, Macro Terminal, Economic Calendar & News, Sources, Settings."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.cache import cache_manager
from app.core.config import get_settings
from app.core.security import verify_api_access
from app.database.session import get_db
from app.engines.calendar_engine import (
    IMPORTANCE_METHODOLOGY,
    classify_event_importance,
    format_calendar_release,
)
from app.engines.macro_engine import MACRO_INDICATOR_CATALOG, classify_macro_regime
from app.models.entities import (
    ApplicationSetting,
    EconomicEvent,
    EconomicRelease,
    Forecast,
    HistoricalEconomicObservation,
    NewsArticle,
)
from app.providers.registry import provider_registry
from app.schemas.api_schemas import CalendarReleaseCreate, SettingsUpdateRequest
from app.utils.timezone import DEFAULT_DISPLAY_TZ, ensure_utc, format_dual_timestamp, utc_now

router = APIRouter()


@router.get("/health", tags=["System"])
def health_check():
    settings = get_settings()
    now = utc_now()
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "cache_backend": cache_manager.backend,
        "timestamp": format_dual_timestamp(now, settings.DEFAULT_TIMEZONE),
        "providers_configured": settings.configured_providers(),
    }


@router.get("/dashboard/overview", tags=["Dashboard"])
def dashboard_overview(
    tz: str = Query(default=DEFAULT_DISPLAY_TZ),
    db: Session = Depends(get_db),
):
    """
    Central Market Intelligence Dashboard.
    Returns ONLY verified database/provider observations — never fabricated market prices.
    """
    settings = get_settings()
    latest_obs_map: dict[str, dict] = {}
    obs_rows = (
        db.query(HistoricalEconomicObservation)
        .order_by(HistoricalEconomicObservation.observation_date_utc.desc())
        .limit(100)
        .all()
    )
    for row in obs_rows:
        if row.series_id not in latest_obs_map:
            latest_obs_map[row.series_id] = {
                "value": row.value,
                "unit": row.unit,
                "observation_date": format_dual_timestamp(row.observation_date_utc, tz),
                "provider": row.provider_name,
            }

    regime = classify_macro_regime({k: v["value"] for k, v in latest_obs_map.items()})

    upcoming_releases = (
        db.query(EconomicRelease)
        .join(EconomicEvent)
        .order_by(EconomicRelease.scheduled_time_utc.asc())
        .limit(8)
        .all()
    )
    formatted_releases = [
        format_calendar_release(
            event_name=r.event.name,
            country=r.event.country,
            institution=r.event.institution,
            scheduled_time_utc=r.scheduled_time_utc,
            status=r.status,
            previous_value=r.previous_value,
            revised_previous_value=r.revised_previous_value,
            consensus_value=r.consensus_value,
            actual_value=r.actual_value,
            unit=r.unit,
            source_name=r.source_name,
            source_url=r.source_url,
            publication_time_utc=r.publication_time_utc,
            asset_relevance=r.event.asset_relevance or [],
            tz_name=tz,
        )
        for r in upcoming_releases
    ]

    recent_news = (
        db.query(NewsArticle)
        .order_by(NewsArticle.published_at_utc.desc())
        .limit(8)
        .all()
    )
    active_forecasts = (
        db.query(Forecast).order_by(Forecast.created_at_utc.desc()).limit(5).all()
    )

    watched_markets = [
        {"symbol": "XAUUSD", "name": "Spot Gold", "market_type": "OTC_SPOT", "requires": "TWELVE_DATA_API_KEY"},
        {"symbol": "GC", "name": "COMEX Gold Futures", "market_type": "EXCHANGE_FUTURES", "requires": "CME_API_KEY"},
        {"symbol": "NAS100", "name": "Nasdaq-100 Index", "market_type": "INDEX", "requires": "TWELVE_DATA_API_KEY"},
        {"symbol": "NQ", "name": "CME E-mini Nasdaq-100 Futures", "market_type": "EXCHANGE_FUTURES", "requires": "CME_API_KEY"},
        {"symbol": "DXY", "name": "US Dollar Index", "market_type": "INDEX", "requires": "TWELVE_DATA_API_KEY"},
        {"symbol": "DGS2", "name": "US 2Y Treasury Yield", "market_type": "MACRO_RATE", "requires": "FRED_API_KEY"},
        {"symbol": "DGS10", "name": "US 10Y Treasury Yield", "market_type": "MACRO_RATE", "requires": "FRED_API_KEY"},
        {"symbol": "DFII10", "name": "US 10Y Real Yield (TIPS)", "market_type": "MACRO_RATE", "requires": "FRED_API_KEY"},
        {"symbol": "VIX", "name": "CBOE Volatility Index", "market_type": "INDEX", "requires": "TWELVE_DATA_API_KEY"},
        {"symbol": "SPX", "name": "S&P 500 Index", "market_type": "INDEX", "requires": "TWELVE_DATA_API_KEY"},
    ]

    market_cards = []
    for m in watched_markets:
        obs = latest_obs_map.get(m["symbol"])
        market_cards.append(
            {
                **m,
                "status": "OK" if obs else "SETUP_REQUIRED",
                "latest_value": obs["value"] if obs else None,
                "unit": obs["unit"] if obs else None,
                "timestamp": obs["observation_date"] if obs else None,
                "source": obs["provider"] if obs else f"Configure {m['requires']}",
                "is_delayed": True,
            }
        )

    return {
        "as_of": format_dual_timestamp(utc_now(), tz),
        "markets": market_cards,
        "macro_regime": regime,
        "upcoming_calendar": formatted_releases,
        "recent_news": [
            {
                "id": n.id,
                "title": n.title,
                "source_name": n.source_name,
                "url": n.url,
                "published_at": format_dual_timestamp(n.published_at_utc, tz),
                "category": n.category,
                "asset_tags": n.asset_tags,
            }
            for n in recent_news
        ],
        "active_forecasts_count": len(active_forecasts),
        "providers_summary": settings.configured_providers(),
    }


@router.get("/macro/indicators", tags=["Macro"])
def list_macro_indicators(
    category: Optional[str] = Query(default=None),
    tz: str = Query(default=DEFAULT_DISPLAY_TZ),
    db: Session = Depends(get_db),
):
    """Return full macro indicator catalog enriched with any synced database observations."""
    items = []
    for meta in MACRO_INDICATOR_CATALOG:
        if category and meta["category"] != category:
            continue
        obs = (
            db.query(HistoricalEconomicObservation)
            .filter(HistoricalEconomicObservation.series_id == meta["series_id"])
            .order_by(HistoricalEconomicObservation.observation_date_utc.desc())
            .limit(2)
            .all()
        )
        current_val = obs[0].value if len(obs) >= 1 else None
        prev_val = obs[1].value if len(obs) >= 2 else None
        trend = (
            "RISING"
            if (current_val is not None and prev_val is not None and current_val > prev_val)
            else ("FALLING" if (current_val is not None and prev_val is not None and current_val < prev_val) else "UNAVAILABLE")
        )
        items.append(
            {
                **meta,
                "status": "OK" if current_val is not None else "SETUP_REQUIRED",
                "current_value": current_val,
                "previous_value": prev_val,
                "revised_previous_value": prev_val if (len(obs) >= 2 and obs[1].is_revised) else None,
                "trend": trend,
                "publication_timestamp": format_dual_timestamp(obs[0].publication_time_utc, tz)
                if len(obs) >= 1
                else None,
            }
        )
    return {"as_of": format_dual_timestamp(utc_now(), tz), "indicators": items}


@router.post("/macro/sync/fred/{series_id}", tags=["Macro"], dependencies=[Depends(verify_api_access)])
async def sync_fred_series(series_id: str, db: Session = Depends(get_db)):
    """Fetch real observations from FRED and persist them with vintage timestamps."""
    resp = await provider_registry.fred.fetch_series_observations(series_id.upper(), limit=12)
    if resp.status != "OK":
        return resp.to_dict()

    meta = next((m for m in MACRO_INDICATOR_CATALOG if m["series_id"] == series_id.upper()), None)
    inserted = 0
    for row in resp.data.get("observations", []):
        from datetime import datetime, timezone

        obs_dt = datetime.fromisoformat(row["date"]).replace(tzinfo=timezone.utc)
        vint_dt = (
            datetime.fromisoformat(row["realtime_start"]).replace(tzinfo=timezone.utc)
            if row.get("realtime_start")
            else obs_dt
        )
        exists = (
            db.query(HistoricalEconomicObservation)
            .filter_by(series_id=series_id.upper(), observation_date_utc=obs_dt, vintage_date_utc=vint_dt)
            .first()
        )
        if not exists:
            db.add(
                HistoricalEconomicObservation(
                    series_id=series_id.upper(),
                    indicator_name=meta["name"] if meta else series_id.upper(),
                    category=meta["category"] if meta else "macro",
                    observation_date_utc=obs_dt,
                    vintage_date_utc=vint_dt,
                    publication_time_utc=vint_dt,
                    value=row["value"],
                    unit=meta["unit"] if meta else "units",
                    provider_name=resp.provider_name,
                )
            )
            inserted += 1
    db.commit()
    return {"status": "OK", "series_id": series_id.upper(), "inserted_observations": inserted}


@router.get("/calendar/releases", tags=["Calendar & News"])
def list_calendar_releases(
    importance: Optional[str] = Query(default=None),
    country: Optional[str] = Query(default=None),
    asset: Optional[str] = Query(default=None),
    tz: str = Query(default=DEFAULT_DISPLAY_TZ),
    db: Session = Depends(get_db),
):
    q = db.query(EconomicRelease).join(EconomicEvent)
    if importance:
        q = q.filter(EconomicEvent.importance == importance)
    if country:
        q = q.filter(EconomicEvent.country == country.upper())
    releases = q.order_by(EconomicRelease.scheduled_time_utc.asc()).all()

    formatted = []
    for r in releases:
        if asset and asset.upper() not in (r.event.asset_relevance or []):
            continue
        formatted.append(
            format_calendar_release(
                event_name=r.event.name,
                country=r.event.country,
                institution=r.event.institution,
                scheduled_time_utc=r.scheduled_time_utc,
                status=r.status,
                previous_value=r.previous_value,
                revised_previous_value=r.revised_previous_value,
                consensus_value=r.consensus_value,
                actual_value=r.actual_value,
                unit=r.unit,
                source_name=r.source_name,
                source_url=r.source_url,
                publication_time_utc=r.publication_time_utc,
                asset_relevance=r.event.asset_relevance or [],
                tz_name=tz,
            )
        )
    return {
        "as_of": format_dual_timestamp(utc_now(), tz),
        "importance_methodology": IMPORTANCE_METHODOLOGY,
        "releases": formatted,
    }


@router.post("/calendar/releases", tags=["Calendar & News"], dependencies=[Depends(verify_api_access)])
def create_calendar_release(payload: CalendarReleaseCreate, db: Session = Depends(get_db)):
    importance, methodology_note = classify_event_importance(payload.event_name)
    event = db.query(EconomicEvent).filter(EconomicEvent.event_code == payload.event_code).first()
    if not event:
        event = EconomicEvent(
            event_code=payload.event_code,
            name=payload.event_name,
            category=payload.category,
            country=payload.country.upper(),
            institution=payload.institution,
            importance=importance,
            importance_methodology_note=methodology_note,
            asset_relevance=payload.asset_relevance,
            source_name=payload.source_name,
            source_url=payload.source_url,
        )
        db.add(event)
        db.flush()

    release = EconomicRelease(
        event_id=event.id,
        scheduled_time_utc=ensure_utc(payload.scheduled_time_utc),
        publication_time_utc=ensure_utc(payload.publication_time_utc) if payload.publication_time_utc else None,
        status=payload.status,
        previous_value=payload.previous_value,
        revised_previous_value=payload.revised_previous_value,
        consensus_value=payload.consensus_value,
        actual_value=payload.actual_value,
        unit=payload.unit,
        source_name=payload.source_name,
        source_url=payload.source_url,
    )
    db.add(release)
    db.commit()
    db.refresh(release)
    return {"status": "CREATED", "release_id": release.id, "importance": importance}


@router.get("/news/official", tags=["Calendar & News"])
async def fetch_official_news(
    sync: bool = Query(default=False),
    tz: str = Query(default=DEFAULT_DISPLAY_TZ),
    db: Session = Depends(get_db),
):
    if sync:
        resp = await provider_registry.rss_news.fetch_latest_news()
        if resp.status == "OK" and resp.data:
            from datetime import datetime

            for item in resp.data:
                if not db.query(NewsArticle).filter_by(url=item["url"]).first():
                    db.add(
                        NewsArticle(
                            source_name=item["source_name"],
                            title=item["title"],
                            summary=item["summary"],
                            url=item["url"],
                            published_at_utc=datetime.fromisoformat(item["published_at_utc"]),
                            category=item["category"],
                            asset_tags=item["asset_tags"],
                        )
                    )
            db.commit()

    articles = db.query(NewsArticle).order_by(NewsArticle.published_at_utc.desc()).limit(30).all()
    return {
        "as_of": format_dual_timestamp(utc_now(), tz),
        "articles": [
            {
                "id": a.id,
                "source_name": a.source_name,
                "title": a.title,
                "summary": a.summary,
                "url": a.url,
                "published_at": format_dual_timestamp(a.published_at_utc, tz),
                "retrieved_at": format_dual_timestamp(a.retrieved_at_utc, tz),
                "category": a.category,
                "asset_tags": a.asset_tags,
            }
            for a in articles
        ],
    }


@router.get("/sources/health", tags=["System"])
def get_sources_health():
    return {
        "as_of_utc": utc_now().isoformat(),
        "cache_backend": cache_manager.backend,
        "providers": provider_registry.list_provider_statuses(),
    }


@router.get("/settings", tags=["Settings"])
def get_app_settings(db: Session = Depends(get_db)):
    row = db.query(ApplicationSetting).filter_by(key="user_preferences").first()
    defaults = {
        "timezone": get_settings().DEFAULT_TIMEZONE,
        "default_instrument": "XAUUSD",
        "hide_ai_conclusion_default": True,
    }
    return {"preferences": row.value_json if row else defaults}


@router.put("/settings", tags=["Settings"], dependencies=[Depends(verify_api_access)])
def update_app_settings(payload: SettingsUpdateRequest, db: Session = Depends(get_db)):
    from app.utils.timezone import get_zoneinfo

    # Validate timezone string strictly
    try:
        get_zoneinfo(payload.timezone)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    row = db.query(ApplicationSetting).filter_by(key="user_preferences").first()
    data = payload.model_dump()
    if row:
        row.value_json = data
    else:
        row = ApplicationSetting(key="user_preferences", value_json=data)
        db.add(row)
    db.commit()
    return {"status": "UPDATED", "preferences": data}
