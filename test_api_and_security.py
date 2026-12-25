"""API endpoint, immutable forecast versioning, journal CRUD, Hide-AI-Conclusion, and security tests."""

import os
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import pytest

from app.core.config import get_settings
from app.database.session import Base, get_db
from app.main import app


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_health_and_security_headers(client: TestClient):
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["timestamp"]["timezone"] == "Asia/Dhaka"
    assert resp.headers["X-Content-Type-Options"] == "nosniff"
    assert resp.headers["X-Frame-Options"] == "DENY"


def test_dashboard_never_fabricates_data_without_keys(client: TestClient):
    resp = client.get("/api/v1/dashboard/overview")
    assert resp.status_code == 200
    data = resp.json()
    assert data["macro_regime"]["status"] == "SETUP_REQUIRED"
    assert all(m["latest_value"] is None and m["status"] == "SETUP_REQUIRED" for m in data["markets"])


def test_immutable_forecast_persistence_and_versioning(client: TestClient):
    payload = {
        "event_name": "US CPI Release",
        "event_type": "CPI",
        "consensus_summary": "0.3% MoM",
        "supporting_evidence": ["BLS shelter trend", "Cleveland Fed Nowcast"],
        "contradictory_evidence": ["Energy prices fell 2%"],
        "source_urls": ["https://www.bls.gov/cpi/"],
        "forecast_uid": "cpi-2026-06",
        "persist": True,
    }
    r1 = client.post("/api/v1/forecasting/generate", json=payload)
    assert r1.status_code == 200
    assert r1.json()["persisted_versions"][0]["version_number"] == 1

    # Re-running with updated evidence creates Version 2 without overwriting Version 1
    payload["usd_pressure"] = 0.6
    r2 = client.post("/api/v1/forecasting/generate", json=payload)
    assert r2.status_code == 200
    assert r2.json()["persisted_versions"][0]["version_number"] == 2

    hist = client.get("/api/v1/forecasting/history?instrument=XAUUSD").json()
    assert len(hist["forecasts"]) == 1
    assert hist["forecasts"][0]["version_count"] == 2


def test_journal_crud_and_probability_validation(client: TestClient):
    bad = client.post(
        "/api/v1/journal/entries",
        json={
            "instrument": "XAUUSD",
            "market_conditions": "Pre-FOMC consolidation",
            "macro_thesis": "Real yields peaking",
            "expected_scenario": "Dovish hold",
            "user_probabilities": {"Bullish": 90, "Bearish": 90},
        },
    )
    assert bad.status_code == 422

    ok = client.post(
        "/api/v1/journal/entries",
        json={
            "instrument": "XAUUSD",
            "market_conditions": "Pre-FOMC consolidation",
            "macro_thesis": "Real yields peaking",
            "expected_scenario": "Dovish hold",
            "user_probabilities": {"Bullish": 55, "Bearish": 25, "Neutral/Mixed": 20},
        },
    )
    assert ok.status_code == 200
    entry_id = ok.json()["id"]

    listed = client.get("/api/v1/journal/entries?instrument=XAUUSD").json()
    assert len(listed["entries"]) == 1

    upd = client.put(f"/api/v1/journal/entries/{entry_id}", json={"what_i_learned": "Waited for 15m close."})
    assert upd.status_code == 200


def test_hide_ai_conclusion_workflow(client: TestClient):
    resp = client.post(
        "/api/v1/academy/hide-ai-evaluate",
        json={
            "module_slug": "real-yields-and-gold",
            "user_hypothesis": (
                "If real yields rise after CPI consensus surprise, gold normally drops, however positioning unwinds "
                "or central bank demand could create a 40% probability of reversal unless DXY breaks higher."
            ),
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "unlocked_reference_ai_conclusion" in body
    assert body["evaluation"]["result"]["reasoning_quality_score"] >= 75


def test_api_key_protection_when_configured(client: TestClient, monkeypatch):
    monkeypatch.setenv("API_ACCESS_KEY", "test-secret-key-123")
    get_settings.cache_clear()
    try:
        unauth = client.put(
            "/api/v1/settings",
            json={"timezone": "Asia/Dhaka", "default_instrument": "XAUUSD", "hide_ai_conclusion_default": True},
        )
        assert unauth.status_code == 401

        auth = client.put(
            "/api/v1/settings",
            headers={"X-API-Key": "test-secret-key-123"},
            json={"timezone": "Asia/Dhaka", "default_instrument": "XAUUSD", "hide_ai_conclusion_default": True},
        )
        assert auth.status_code == 200
    finally:
        monkeypatch.delenv("API_ACCESS_KEY", raising=False)
        get_settings.cache_clear()
