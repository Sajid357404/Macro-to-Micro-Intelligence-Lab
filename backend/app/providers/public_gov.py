"""US Bureau of Labor Statistics (BLS), BEA, US Treasury, and CFTC public data connectors."""

from datetime import datetime, timezone
from typing import Optional
import httpx

from app.core.config import get_settings
from app.providers.base import BaseDataProvider, ProviderMetadata, ProviderResponse
from app.utils.timezone import utc_now


class BLSProvider(BaseDataProvider):
    """Connects to US Bureau of Labor Statistics Public Data API (CPI, NFP, Unemployment, PPI)."""

    metadata = ProviderMetadata(
        provider_name="US Bureau of Labor Statistics (BLS)",
        data_type="Official US Inflation & Employment Releases",
        update_frequency="Monthly (08:30 ET release schedule)",
        licensing_limitations="Public API v1 free (25 req/day); optional free BLS_API_KEY unlocks v2 (500 req/day).",
        requires_api_key=False,
        env_var_name="BLS_API_KEY",
        docs_url="https://www.bls.gov/developers/",
    )

    async def fetch_series(self, series_ids: list[str], start_year: int, end_year: int) -> ProviderResponse:
        settings = get_settings()
        url = (
            "https://api.bls.gov/publicAPI/v2/timeseries/data/"
            if settings.BLS_API_KEY
            else "https://api.bls.gov/publicAPI/v1/timeseries/data/"
        )
        body: dict = {
            "seriesid": series_ids,
            "startyear": str(start_year),
            "endyear": str(end_year),
        }
        if settings.BLS_API_KEY:
            body["registrationkey"] = settings.BLS_API_KEY

        try:
            async with httpx.AsyncClient(timeout=settings.HTTP_TIMEOUT_SECONDS) as client:
                resp = await client.post(
                    url, json=body, headers={"User-Agent": settings.HTTP_USER_AGENT}
                )
                resp.raise_for_status()
                payload = resp.json()
            return ProviderResponse(
                provider_name=self.metadata.provider_name,
                status="OK" if payload.get("status") == "REQUEST_SUCCEEDED" else "ERROR",
                data=payload.get("Results", {}),
                retrieval_timestamp_utc=utc_now(),
                update_frequency=self.metadata.update_frequency,
                data_type=self.metadata.data_type,
                licensing_limitations=self.metadata.licensing_limitations,
                data_quality_status="VERIFIED",
                is_delayed=False,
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
        return ProviderResponse(
            provider_name=self.metadata.provider_name,
            status="OK",
            data={"v2_registered": bool(get_settings().BLS_API_KEY)},
            update_frequency=self.metadata.update_frequency,
            data_type=self.metadata.data_type,
            licensing_limitations=self.metadata.licensing_limitations,
            data_quality_status="VERIFIED",
        )


class BEAProvider(BaseDataProvider):
    """Connects to US Bureau of Economic Analysis (GDP, PCE, Core PCE)."""

    metadata = ProviderMetadata(
        provider_name="US Bureau of Economic Analysis (BEA)",
        data_type="Official US GDP & PCE Inflation Data",
        update_frequency="Monthly (PCE) / Quarterly (GDP)",
        licensing_limitations="Free registration key required via apps.bea.gov.",
        requires_api_key=True,
        env_var_name="BEA_API_KEY",
        docs_url="https://apps.bea.gov/API/signup/",
    )

    async def fetch_nipa_table(self, table_name: str = "T20804", frequency: str = "M") -> ProviderResponse:
        if not self.is_configured():
            return self.setup_required_response()
        settings = get_settings()
        params = {
            "UserID": settings.BEA_API_KEY,
            "method": "GetData",
            "datasetname": "NIPA",
            "TableName": table_name,
            "Frequency": frequency,
            "Year": "LAST5",
            "ResultFormat": "JSON",
        }
        try:
            payload = await self._http_get_json(
                "https://apps.bea.gov/api/data",
                params=params,
                cache_key=f"bea:{table_name}:{frequency}",
                cache_ttl=1800,
            )
            return ProviderResponse(
                provider_name=self.metadata.provider_name,
                status="OK",
                data=payload.get("BEAAPI", {}).get("Results", {}),
                retrieval_timestamp_utc=utc_now(),
                update_frequency=self.metadata.update_frequency,
                data_type=self.metadata.data_type,
                licensing_limitations=self.metadata.licensing_limitations,
                data_quality_status="VERIFIED",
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
        return await self.fetch_nipa_table()


class USTreasuryProvider(BaseDataProvider):
    """Connects to public US Treasury Fiscal Data API (Debt, Treasury Rates, TGA Liquidity)."""

    metadata = ProviderMetadata(
        provider_name="US Department of the Treasury (Fiscal Data)",
        data_type="Treasury Yields, Average Interest Rates & Fiscal Liquidity",
        update_frequency="Daily / Monthly",
        licensing_limitations="Public US Government open data; no API key required.",
        requires_api_key=False,
        docs_url="https://fiscaldata.treasury.gov/api-documentation/",
    )

    async def fetch_average_interest_rates(self, limit: int = 10) -> ProviderResponse:
        url = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/avg_interest_rates"
        try:
            payload = await self._http_get_json(
                url,
                params={"sort": "-record_date", "page[size]": limit},
                cache_key=f"treasury:rates:{limit}",
                cache_ttl=1800,
            )
            rows = payload.get("data", [])
            latest_dt = None
            if rows and rows[0].get("record_date"):
                latest_dt = datetime.fromisoformat(rows[0]["record_date"]).replace(
                    tzinfo=timezone.utc
                )
            return ProviderResponse(
                provider_name=self.metadata.provider_name,
                status="OK",
                data=rows,
                data_timestamp_utc=latest_dt,
                publication_timestamp_utc=latest_dt,
                retrieval_timestamp_utc=utc_now(),
                update_frequency=self.metadata.update_frequency,
                data_type=self.metadata.data_type,
                licensing_limitations=self.metadata.licensing_limitations,
                data_quality_status="VERIFIED" if rows else "MISSING",
            )
        except Exception as exc:
            return ProviderResponse(
                provider_name=self.metadata.provider_name,
                status="ERROR",
                error_message=str(exc),
                data_quality_status="MISSING",
            )

    async def health_check(self) -> ProviderResponse:
        return ProviderResponse(
            provider_name=self.metadata.provider_name,
            status="OK",
            data={"public_endpoint": True},
            update_frequency=self.metadata.update_frequency,
            data_type=self.metadata.data_type,
            licensing_limitations=self.metadata.licensing_limitations,
            data_quality_status="VERIFIED",
        )


class CFTCProvider(BaseDataProvider):
    """Connects to CFTC Public Reporting Environment (Socrata API) for Commitment of Traders (COT)."""

    metadata = ProviderMetadata(
        provider_name="CFTC Commitment of Traders (Public Reporting API)",
        data_type="Weekly Futures Positioning (COMEX Gold & CME E-mini Nasdaq-100)",
        update_frequency="Weekly (Fridays 15:30 ET reflecting Tuesday positions)",
        licensing_limitations="Public US government dataset; 3-day reporting lag by design.",
        requires_api_key=False,
        docs_url="https://publicreporting.cftc.gov/",
    )

    # Disaggregated Futures-Only (Gold = 088691) and Traders in Financial Futures (Nasdaq-100 = 209742)
    GOLD_CFTC_CODE = "088691"
    NASDAQ_CFTC_CODE = "209742"

    async def fetch_cot_positions(self, contract_code: str, limit: int = 12) -> ProviderResponse:
        dataset = "72hh-3qpy" if contract_code == self.GOLD_CFTC_CODE else "gpe5-46if"
        url = f"https://publicreporting.cftc.gov/resource/{dataset}.json"
        params = {
            "cftc_contract_market_code": contract_code,
            "$order": "report_date_as_yyyy_mm_dd DESC",
            "$limit": limit,
        }
        try:
            rows = await self._http_get_json(
                url,
                params=params,
                cache_key=f"cftc:cot:{contract_code}:{limit}",
                cache_ttl=3600,
            )
            return ProviderResponse(
                provider_name=self.metadata.provider_name,
                status="OK",
                data=rows,
                retrieval_timestamp_utc=utc_now(),
                update_frequency=self.metadata.update_frequency,
                data_type=self.metadata.data_type,
                licensing_limitations=self.metadata.licensing_limitations,
                data_quality_status="DELAYED",
                is_delayed=True,
                delay_minutes=4320,  # 3-day Tuesday-to-Friday structural CFTC lag
            )
        except Exception as exc:
            return ProviderResponse(
                provider_name=self.metadata.provider_name,
                status="ERROR",
                error_message=str(exc),
                data_quality_status="MISSING",
            )

    async def health_check(self) -> ProviderResponse:
        return ProviderResponse(
            provider_name=self.metadata.provider_name,
            status="OK",
            data={"public_endpoint": True, "gold_code": self.GOLD_CFTC_CODE, "nasdaq_code": self.NASDAQ_CFTC_CODE},
            update_frequency=self.metadata.update_frequency,
            data_type=self.metadata.data_type,
            licensing_limitations=self.metadata.licensing_limitations,
            data_quality_status="VERIFIED",
        )
