"""Central registry and health monitor for all modular data providers."""

from typing import Any

from app.providers.base import BaseDataProvider
from app.providers.fred import FREDProvider
from app.providers.public_gov import (
    BEAProvider,
    BLSProvider,
    CFTCProvider,
    USTreasuryProvider,
)
from app.providers.market_and_news import (
    MarketDataProvider,
    OfficialRSSNewsProvider,
)
from app.core.config import get_settings
from app.utils.timezone import utc_now


class ProviderRegistry:
    """Single registry allowing new data providers to be plugged in without rewriting routes."""

    def __init__(self) -> None:
        self.fred = FREDProvider()
        self.bls = BLSProvider()
        self.bea = BEAProvider()
        self.treasury = USTreasuryProvider()
        self.cftc = CFTCProvider()
        self.rss_news = OfficialRSSNewsProvider()
        self.market_data = MarketDataProvider()
        self._providers: dict[str, BaseDataProvider] = {
            "fred": self.fred,
            "bls": self.bls,
            "bea": self.bea,
            "us_treasury": self.treasury,
            "cftc_cot": self.cftc,
            "official_rss": self.rss_news,
            "market_data": self.market_data,
        }

    def list_provider_statuses(self) -> list[dict[str, Any]]:
        """Return honest configuration, licensing, and availability status for every provider."""
        settings = get_settings()
        statuses = []
        for key, provider in self._providers.items():
            meta = provider.metadata
            configured = provider.is_configured()
            statuses.append(
                {
                    "id": key,
                    "provider_name": meta.provider_name,
                    "data_type": meta.data_type,
                    "update_frequency": meta.update_frequency,
                    "licensing_limitations": meta.licensing_limitations,
                    "requires_api_key": meta.requires_api_key,
                    "env_var_name": meta.env_var_name,
                    "is_configured": configured,
                    "status": "READY" if configured else "SETUP_REQUIRED",
                    "docs_url": meta.docs_url,
                    "checked_at_utc": utc_now().isoformat(),
                }
            )

        # Explicitly document licensed/optional institutional feeds
        statuses.append(
            {
                "id": "cme_orderflow",
                "provider_name": "CME Group Market Data (COMEX GC & CME NQ Level-2)",
                "data_type": "Exchange Futures Order Book, Depth & Trade Prints",
                "update_frequency": "Tick / Real-time (Licensed)",
                "licensing_limitations": "Commercial exchange license required. Not free; never misrepresented as XAUUSD spot order book.",
                "requires_api_key": True,
                "env_var_name": "CME_API_KEY",
                "is_configured": bool(settings.CME_API_KEY),
                "status": "READY" if settings.CME_API_KEY else "LICENSED_FEED_REQUIRED",
                "docs_url": "https://www.cmegroup.com/market-data.html",
                "checked_at_utc": utc_now().isoformat(),
            }
        )
        statuses.append(
            {
                "id": "gemini_ai",
                "provider_name": "Google Gemini API (Backend Research & Academy)",
                "data_type": "Structured AI Research Synthesis & Educational Coaching",
                "update_frequency": "On-demand",
                "licensing_limitations": "Requires GEMINI_API_KEY in backend .env (never exposed to frontend).",
                "requires_api_key": True,
                "env_var_name": "GEMINI_API_KEY",
                "is_configured": bool(settings.GEMINI_API_KEY),
                "status": "READY" if settings.GEMINI_API_KEY else "SETUP_REQUIRED",
                "docs_url": "https://ai.google.dev/",
                "checked_at_utc": utc_now().isoformat(),
            }
        )
        return statuses


provider_registry = ProviderRegistry()
