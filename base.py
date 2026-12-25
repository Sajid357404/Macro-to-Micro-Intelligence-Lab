"""Base interface and resilience utilities for all external data providers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional
import asyncio
import httpx

from app.core.cache import cache_manager
from app.core.config import get_settings
from app.utils.timezone import utc_now


@dataclass
class ProviderMetadata:
    provider_name: str
    data_type: str
    update_frequency: str
    licensing_limitations: str
    requires_api_key: bool
    env_var_name: Optional[str] = None
    docs_url: Optional[str] = None


@dataclass
class ProviderResponse:
    provider_name: str
    status: str  # OK, SETUP_REQUIRED, UNAVAILABLE, RATE_LIMITED, ERROR
    data: Any = None
    data_timestamp_utc: Optional[datetime] = None
    publication_timestamp_utc: Optional[datetime] = None
    retrieval_timestamp_utc: datetime = field(default_factory=utc_now)
    update_frequency: str = "Unknown"
    data_type: str = "Unknown"
    licensing_limitations: str = ""
    data_quality_status: str = "UNVERIFIED"  # VERIFIED, DELAYED, MISSING, SETUP_REQUIRED
    is_delayed: bool = True
    delay_minutes: Optional[int] = None
    error_message: Optional[str] = None
    setup_instructions: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "provider_name": self.provider_name,
            "status": self.status,
            "data": self.data,
            "data_timestamp_utc": self.data_timestamp_utc.isoformat()
            if self.data_timestamp_utc
            else None,
            "publication_timestamp_utc": self.publication_timestamp_utc.isoformat()
            if self.publication_timestamp_utc
            else None,
            "retrieval_timestamp_utc": self.retrieval_timestamp_utc.isoformat(),
            "update_frequency": self.update_frequency,
            "data_type": self.data_type,
            "licensing_limitations": self.licensing_limitations,
            "data_quality_status": self.data_quality_status,
            "is_delayed": self.is_delayed,
            "delay_minutes": self.delay_minutes,
            "error_message": self.error_message,
            "setup_instructions": self.setup_instructions,
        }


class BaseDataProvider(ABC):
    """Abstract provider with built-in retry, caching, and honest setup states."""

    metadata: ProviderMetadata

    def is_configured(self) -> bool:
        if not self.metadata.requires_api_key:
            return True
        if not self.metadata.env_var_name:
            return False
        return bool(getattr(get_settings(), self.metadata.env_var_name, None))

    def setup_required_response(self) -> ProviderResponse:
        env_var = self.metadata.env_var_name or "API_KEY"
        return ProviderResponse(
            provider_name=self.metadata.provider_name,
            status="SETUP_REQUIRED",
            data=None,
            update_frequency=self.metadata.update_frequency,
            data_type=self.metadata.data_type,
            licensing_limitations=self.metadata.licensing_limitations,
            data_quality_status="SETUP_REQUIRED",
            setup_instructions=(
                f"Set {env_var} in your .env file to enable live retrieval from "
                f"{self.metadata.provider_name}. Docs: {self.metadata.docs_url or 'See docs/API_SETUP.md'}"
            ),
        )

    async def _http_get_json(
        self,
        url: str,
        params: Optional[dict[str, Any]] = None,
        headers: Optional[dict[str, str]] = None,
        cache_key: Optional[str] = None,
        cache_ttl: int = 300,
        max_retries: int = 2,
    ) -> dict[str, Any]:
        if cache_key:
            cached = cache_manager.get(cache_key)
            if cached is not None:
                return cached

        settings = get_settings()
        req_headers = {"User-Agent": settings.HTTP_USER_AGENT}
        if headers:
            req_headers.update(headers)

        last_exc: Optional[Exception] = None
        for attempt in range(max_retries + 1):
            try:
                async with httpx.AsyncClient(
                    timeout=settings.HTTP_TIMEOUT_SECONDS
                ) as client:
                    resp = await client.get(url, params=params, headers=req_headers)
                    if resp.status_code == 429:
                        if attempt < max_retries:
                            await asyncio.sleep(1.5 * (attempt + 1))
                            continue
                        raise RuntimeError("Provider rate limit exceeded (HTTP 429).")
                    resp.raise_for_status()
                    payload = resp.json()
                    if cache_key:
                        cache_manager.set(cache_key, payload, ttl_seconds=cache_ttl)
                    return payload
            except Exception as exc:
                last_exc = exc
                if attempt < max_retries:
                    await asyncio.sleep(0.5 * (attempt + 1))
        raise RuntimeError(f"HTTP request failed for {url}: {last_exc}")

    @abstractmethod
    async def health_check(self) -> ProviderResponse:
        """Verify provider configuration and reachability."""
