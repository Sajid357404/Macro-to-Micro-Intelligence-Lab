"""FRED and ALFRED (point-in-time vintage) macroeconomic data connector."""

from datetime import datetime, timezone
from typing import Optional

from app.core.config import get_settings
from app.providers.base import BaseDataProvider, ProviderMetadata, ProviderResponse
from app.utils.timezone import utc_now


FRED_BASE_URL = "https://api.stlouisfed.org/fred"


class FREDProvider(BaseDataProvider):
    """Connects to St. Louis Fed FRED & ALFRED APIs for macro time series and vintages."""

    metadata = ProviderMetadata(
        provider_name="FRED / ALFRED (Federal Reserve Bank of St. Louis)",
        data_type="Macroeconomic Time Series & Point-in-Time Vintages",
        update_frequency="Series-dependent (Daily to Quarterly)",
        licensing_limitations="Free API key required; respect FRED Terms of Use and rate limits.",
        requires_api_key=True,
        env_var_name="FRED_API_KEY",
        docs_url="https://fred.stlouisfed.org/docs/api/fred/",
    )

    async def fetch_series_observations(
        self,
        series_id: str,
        limit: int = 24,
        realtime_end: Optional[str] = None,
    ) -> ProviderResponse:
        if not self.is_configured():
            return self.setup_required_response()

        settings = get_settings()
        params = {
            "series_id": series_id,
            "api_key": settings.FRED_API_KEY,
            "file_type": "json",
            "sort_order": "desc",
            "limit": limit,
        }
        if realtime_end:
            # ALFRED point-in-time vintage support to prevent historical revision leakage
            params["realtime_start"] = realtime_end
            params["realtime_end"] = realtime_end

        cache_key = f"fred:obs:{series_id}:{limit}:{realtime_end or 'latest'}"
        try:
            payload = await self._http_get_json(
                f"{FRED_BASE_URL}/series/observations",
                params=params,
                cache_key=cache_key,
                cache_ttl=900,
            )
            observations = []
            for row in payload.get("observations", []):
                val_str = row.get("value")
                if val_str in (None, ".", ""):
                    continue
                observations.append(
                    {
                        "date": row["date"],
                        "value": float(val_str),
                        "realtime_start": row.get("realtime_start"),
                        "realtime_end": row.get("realtime_end"),
                    }
                )
            latest_dt = None
            if observations:
                latest_dt = datetime.fromisoformat(observations[0]["date"]).replace(
                    tzinfo=timezone.utc
                )
            return ProviderResponse(
                provider_name=self.metadata.provider_name,
                status="OK",
                data={"series_id": series_id, "observations": observations},
                data_timestamp_utc=latest_dt,
                publication_timestamp_utc=latest_dt,
                retrieval_timestamp_utc=utc_now(),
                update_frequency=self.metadata.update_frequency,
                data_type=self.metadata.data_type,
                licensing_limitations=self.metadata.licensing_limitations,
                data_quality_status="VERIFIED" if observations else "MISSING",
                is_delayed=True,
            )
        except Exception as exc:
            return ProviderResponse(
                provider_name=self.metadata.provider_name,
                status="ERROR",
                error_message=str(exc),
                update_frequency=self.metadata.update_frequency,
                data_type=self.metadata.data_type,
                licensing_limitations=self.metadata.licensing_limitations,
                data_quality_status="MISSING",
            )

    async def health_check(self) -> ProviderResponse:
        if not self.is_configured():
            return self.setup_required_response()
        return await self.fetch_series_observations("DGS10", limit=1)
