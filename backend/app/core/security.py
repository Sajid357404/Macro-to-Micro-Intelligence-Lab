"""Security middleware, headers, and optional API key guard for sensitive endpoints."""

from fastapi import Header, HTTPException, Request, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
import hmac

from app.core.config import get_settings


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Attach baseline HTTP security headers to every API response."""

    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=()"
        )
        response.headers["Cache-Control"] = response.headers.get(
            "Cache-Control", "no-store"
        )
        return response


def verify_api_access(
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> None:
    """
    Protect write/sensitive endpoints when API_ACCESS_KEY is configured in .env.
    If API_ACCESS_KEY is unset (local single-user dev), requests are permitted.
    """
    settings = get_settings()
    if not settings.API_ACCESS_KEY:
        return
    if not x_api_key or not hmac.compare_digest(x_api_key, settings.API_ACCESS_KEY):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-API-Key header.",
        )
