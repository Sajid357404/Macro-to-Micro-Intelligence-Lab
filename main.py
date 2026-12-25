"""Main FastAPI application entrypoint with security headers, CORS, rate limiting, and DB bootstrap."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.analytics_routes import router as analytics_router
from app.api.core_routes import router as core_router
from app.api.forex_factory_routes import router as ff_router
from app.api.research_routes import router as research_router
from app.core.config import get_settings
from app.core.rate_limit import RateLimitMiddleware
from app.core.security import SecurityHeadersMiddleware
from app.database.session import Base, engine
import app.models  # noqa: F401


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "Streamlined Forex Factory-style economic calendar with one-click deep AI "
            "probability research, macro indicators, trading academy, and research journal."
        ),
        lifespan=lifespan,
    )

    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(RateLimitMiddleware, requests_per_minute=settings.RATE_LIMIT_PER_MINUTE)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )

    prefix = settings.API_V1_PREFIX
    app.include_router(ff_router, prefix=prefix)
    app.include_router(core_router, prefix=prefix)
    app.include_router(analytics_router, prefix=prefix)
    app.include_router(research_router, prefix=prefix)

    @app.get("/", tags=["System"])
    def root():
        return {
            "name": settings.APP_NAME,
            "tagline": "Understand the market. Understand the evidence. Become your own analyst.",
            "docs_url": "/docs",
            "api_prefix": prefix,
        }

    return app


app = create_app()
