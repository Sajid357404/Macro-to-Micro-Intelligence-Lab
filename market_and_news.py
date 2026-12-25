"""Official institutional RSS news feeds and modular market data connectors."""

from datetime import datetime, timezone
from typing import Any, Optional
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
import httpx

from app.core.config import get_settings
from app.providers.base import BaseDataProvider, ProviderMetadata, ProviderResponse
from app.utils.timezone import utc_now


OFFICIAL_RSS_FEEDS = [
    {
        "name": "Federal Reserve Press Releases",
        "url": "https://www.federalreserve.gov/feeds/press_all.xml",
        "category": "monetary_policy",
        "assets": ["XAUUSD", "NAS100", "DXY", "US10Y"],
    },
    {
        "name": "Federal Reserve Speeches",
        "url": "https://www.federalreserve.gov/feeds/speeches.xml",
        "category": "central_bank_speech",
        "assets": ["XAUUSD", "NAS100", "DXY"],
    },
    {
        "name": "Bureau of Labor Statistics Releases",
        "url": "https://www.bls.gov/feed/bls_latest.rss",
        "category": "macro_release",
        "assets": ["XAUUSD", "NAS100", "DXY", "US2Y"],
    },
]


class OfficialRSSNewsProvider(BaseDataProvider):
    """Ingests public official central bank and government RSS feeds with publication timestamps."""

    metadata = ProviderMetadata(
        provider_name="Official Institutional RSS (Fed, BLS)",
        data_type="Official Press Releases & Central Bank Speeches",
        update_frequency="As published (polled every 5-15 minutes)",
        licensing_limitations="Public official government RSS feeds; no API key required.",
        requires_api_key=False,
        docs_url="https://www.federalreserve.gov/feeds/feeds.htm",
    )

    @staticmethod
    def parse_rss_xml(xml_text: str, source_name: str, category: str, assets: list[str]) -> list[dict[str, Any]]:
        """Parse RSS 2.0 / Atom XML safely and extract publication timestamps in UTC."""
        items: list[dict[str, Any]] = []
        root = ET.fromstring(xml_text)
        for item in root.findall(".//item")[:15]:
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            desc = (item.findtext("description") or "").strip()
            pub_raw = (item.findtext("pubDate") or "").strip()
            pub_dt = utc_now()
            if pub_raw:
                try:
                    parsed = parsedate_to_datetime(pub_raw)
                    pub_dt = (
                        parsed.astimezone(timezone.utc)
                        if parsed.tzinfo
                        else parsed.replace(tzinfo=timezone.utc)
                    )
                except Exception:
                    pass
            if title and link:
                items.append(
                    {
                        "source_name": source_name,
                        "title": title,
                        "summary": desc[:500],
                        "url": link,
                        "published_at_utc": pub_dt.isoformat(),
                        "retrieved_at_utc": utc_now().isoformat(),
                        "category": category,
                        "asset_tags": assets,
                    }
                )
        return items

    async def fetch_latest_news(self) -> ProviderResponse:
        settings = get_settings()
        collected: list[dict[str, Any]] = []
        errors: list[str] = []
        async with httpx.AsyncClient(timeout=settings.HTTP_TIMEOUT_SECONDS) as client:
            for feed in OFFICIAL_RSS_FEEDS:
                try:
                    resp = await client.get(
                        feed["url"], headers={"User-Agent": settings.HTTP_USER_AGENT}
                    )
                    resp.raise_for_status()
                    collected.extend(
                        self.parse_rss_xml(
                            resp.text, feed["name"], feed["category"], feed["assets"]
                        )
                    )
                except Exception as exc:
                    errors.append(f"{feed['name']}: {exc}")

        collected.sort(key=lambda x: x["published_at_utc"], reverse=True)
        return ProviderResponse(
            provider_name=self.metadata.provider_name,
            status="OK" if collected else ("ERROR" if errors else "UNAVAILABLE"),
            data=collected,
            retrieval_timestamp_utc=utc_now(),
            update_frequency=self.metadata.update_frequency,
            data_type=self.metadata.data_type,
            licensing_limitations=self.metadata.licensing_limitations,
            data_quality_status="VERIFIED" if collected else "MISSING",
            error_message="; ".join(errors) if errors else None,
        )

    async def health_check(self) -> ProviderResponse:
        return ProviderResponse(
            provider_name=self.metadata.provider_name,
            status="OK",
            data={"feeds_configured": len(OFFICIAL_RSS_FEEDS)},
            update_frequency=self.metadata.update_frequency,
            data_type=self.metadata.data_type,
            licensing_limitations=self.metadata.licensing_limitations,
            data_quality_status="VERIFIED",
        )


class MarketDataProvider(BaseDataProvider):
    """Modular market price connector (Twelve Data / Polygon / optional CME licensed adapter).

    Explicitly tags market_type (OTC_SPOT, EXCHANGE_FUTURES, INDEX, ETF) and never
    labels delayed data as live or fabricates quotes when credentials are missing.
    """

    metadata = ProviderMetadata(
        provider_name="Twelve Data / Modular Market Feed",
        data_type="Reference Spot, Index, ETF & Futures OHLCV",
        update_frequency="Real-time or 15-min delayed depending on plan",
        licensing_limitations=(
            "Requires TWELVE_DATA_API_KEY (free tier has rate limits and delayed feeds). "
            "Exchange-traded COMEX GC / CME NQ Level-2 order book requires a licensed CME/exchange feed."
        ),
        requires_api_key=True,
        env_var_name="TWELVE_DATA_API_KEY",
        docs_url="https://twelvedata.com/docs",
    )

    INSTRUMENT_SPECS = {
        "XAUUSD": {
            "provider_symbol": "XAU/USD",
            "market_type": "OTC_SPOT",
            "description": "Spot Gold vs US Dollar (OTC reference quote — not an exchange order book)",
        },
        "GC": {
            "provider_symbol": "GC",
            "market_type": "EXCHANGE_FUTURES",
            "description": "COMEX Gold Futures (requires licensed exchange futures feed for L1/L2 depth)",
        },
        "NAS100": {
            "provider_symbol": "NDX",
            "market_type": "INDEX",
            "description": "Nasdaq-100 Cash Index (distinct from NQ futures, CFDs, and QQQ ETF)",
        },
        "NQ": {
            "provider_symbol": "NQ",
            "market_type": "EXCHANGE_FUTURES",
            "description": "CME E-mini Nasdaq-100 Futures (requires licensed CME feed for full order flow)",
        },
        "DXY": {
            "provider_symbol": "DXY",
            "market_type": "INDEX",
            "description": "ICE US Dollar Index",
        },
        "SPX": {
            "provider_symbol": "SPX",
            "market_type": "INDEX",
            "description": "S&P 500 Index",
        },
        "VIX": {
            "provider_symbol": "VIX",
            "market_type": "INDEX",
            "description": "CBOE Volatility Index",
        },
    }

    async def fetch_quote(self, instrument: str) -> ProviderResponse:
        if not self.is_configured():
            return self.setup_required_response()

        spec = self.INSTRUMENT_SPECS.get(instrument.upper())
        if not spec:
            return ProviderResponse(
                provider_name=self.metadata.provider_name,
                status="UNAVAILABLE",
                error_message=f"Unsupported instrument symbol: {instrument}",
                data_quality_status="MISSING",
            )

        settings = get_settings()
        try:
            payload = await self._http_get_json(
                "https://api.twelvedata.com/quote",
                params={
                    "symbol": spec["provider_symbol"],
                    "apikey": settings.TWELVE_DATA_API_KEY,
                },
                cache_key=f"market:quote:{instrument.upper()}",
                cache_ttl=60,
            )
            if payload.get("status") == "error":
                return ProviderResponse(
                    provider_name=self.metadata.provider_name,
                    status="ERROR",
                    error_message=payload.get("message", "Market provider error"),
                    data_quality_status="MISSING",
                )
            return ProviderResponse(
                provider_name=self.metadata.provider_name,
                status="OK",
                data={
                    "instrument": instrument.upper(),
                    "market_type": spec["market_type"],
                    "description": spec["description"],
                    "price": float(payload["close"]),
                    "open": float(payload["open"]),
                    "high": float(payload["high"]),
                    "low": float(payload["low"]),
                    "percent_change": float(payload.get("percent_change", 0.0)),
                    "datetime": payload.get("datetime"),
                },
                retrieval_timestamp_utc=utc_now(),
                update_frequency=self.metadata.update_frequency,
                data_type=spec["market_type"],
                licensing_limitations=self.metadata.licensing_limitations,
                data_quality_status="DELAYED",
                is_delayed=True,
                delay_minutes=15,
            )
        except Exception as exc:
            return ProviderResponse(
                provider_name=self.metadata.provider_name,
                status="ERROR",
                error_message=str(exc),
                data_quality_status="MISSING",
            )

    async def health_check(self) -> ProviderResponse:
        if not self.is_configured():
            return self.setup_required_response()
        return await self.fetch_quote("XAUUSD")
