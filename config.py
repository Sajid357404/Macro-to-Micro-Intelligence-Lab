"""Application configuration loaded exclusively from environment variables."""

from functools import lru_cache
from typing import List, Optional
import os


class Settings:
    """Central settings object. Never hardcode real API keys or secrets."""

    def __init__(self) -> None:
        self.APP_NAME: str = os.getenv("APP_NAME", "Macro-to-Micro Intelligence Lab")
        self.APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
        self.ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
        self.DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
        self.API_V1_PREFIX: str = os.getenv("API_V1_PREFIX", "/api/v1")

        # Database (PostgreSQL in production/Docker; SQLite fallback for quick local dev/tests)
        self.DATABASE_URL: str = os.getenv(
            "DATABASE_URL", "sqlite:///./macro_micro_lab.db"
        )

        # Redis caching (optional; automatic in-memory fallback if unavailable)
        self.REDIS_URL: Optional[str] = os.getenv("REDIS_URL") or None
        self.CACHE_DEFAULT_TTL_SECONDS: int = int(
            os.getenv("CACHE_DEFAULT_TTL_SECONDS", "300")
        )

        # Security & CORS
        self.SECRET_KEY: str = os.getenv(
            "SECRET_KEY", "change-me-in-production-use-64-char-random-string"
        )
        self.API_ACCESS_KEY: Optional[str] = os.getenv("API_ACCESS_KEY") or None
        cors_raw = os.getenv(
            "CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
        )
        self.CORS_ORIGINS: List[str] = [
            origin.strip() for origin in cors_raw.split(",") if origin.strip()
        ]
        self.RATE_LIMIT_PER_MINUTE: int = int(
            os.getenv("RATE_LIMIT_PER_MINUTE", "120")
        )

        # Default display timezone (storage is always UTC)
        self.DEFAULT_TIMEZONE: str = os.getenv("DEFAULT_TIMEZONE", "Asia/Dhaka")

        # Macroeconomic Data Providers (Official & Public APIs)
        self.FRED_API_KEY: Optional[str] = os.getenv("FRED_API_KEY") or None
        self.BLS_API_KEY: Optional[str] = os.getenv("BLS_API_KEY") or None
        self.BEA_API_KEY: Optional[str] = os.getenv("BEA_API_KEY") or None

        # Market Data & News Providers (Optional / Licensed)
        self.TWELVE_DATA_API_KEY: Optional[str] = (
            os.getenv("TWELVE_DATA_API_KEY") or None
        )
        self.POLYGON_API_KEY: Optional[str] = os.getenv("POLYGON_API_KEY") or None
        self.ALPHA_VANTAGE_API_KEY: Optional[str] = (
            os.getenv("ALPHA_VANTAGE_API_KEY") or None
        )
        self.FINNHUB_API_KEY: Optional[str] = os.getenv("FINNHUB_API_KEY") or None
        self.NEWS_API_KEY: Optional[str] = os.getenv("NEWS_API_KEY") or None
        self.CME_API_KEY: Optional[str] = os.getenv("CME_API_KEY") or None

        # AI Integration (Gemini via secure backend only)
        self.GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY") or None
        self.GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

        # HTTP Client identification
        self.HTTP_USER_AGENT: str = os.getenv(
            "HTTP_USER_AGENT",
            "MacroMicroIntelligenceLab/1.0 (+https://github.com/your-org/macro-micro-intelligence-lab)",
        )
        self.HTTP_TIMEOUT_SECONDS: float = float(
            os.getenv("HTTP_TIMEOUT_SECONDS", "15.0")
        )

    def configured_providers(self) -> dict[str, bool]:
        """Return boolean configuration status without ever exposing secrets."""
        return {
            "fred": bool(self.FRED_API_KEY),
            "alfred": bool(self.FRED_API_KEY),
            "bls": True,  # BLS public v1 works without key; v2 uses optional key
            "bls_v2_registered": bool(self.BLS_API_KEY),
            "bea": bool(self.BEA_API_KEY),
            "us_treasury": True,  # Public Fiscal Data API
            "cftc_cot": True,  # Public CFTC Socrata API
            "official_rss": True,  # Public Fed/BLS/Treasury RSS feeds
            "twelve_data": bool(self.TWELVE_DATA_API_KEY),
            "polygon": bool(self.POLYGON_API_KEY),
            "alpha_vantage": bool(self.ALPHA_VANTAGE_API_KEY),
            "finnhub": bool(self.FINNHUB_API_KEY),
            "cme_licensed": bool(self.CME_API_KEY),
            "gemini_ai": bool(self.GEMINI_API_KEY),
        }


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
