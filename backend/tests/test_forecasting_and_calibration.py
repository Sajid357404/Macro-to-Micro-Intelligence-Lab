"""Unit tests for probability normalization, Bayesian updating, Brier score, Log Loss, and walk-forward validation."""

import math
import pytest

from app.forecasting.calibration import (
    bayesian_update,
    brier_score_binary,
    brier_score_multiclass,
    calibration_curve_bins,
    log_loss_multiclass,
    walk_forward_validation,
)
from app.forecasting.engine import ForecastRequestContext, forecasting_engine
from app.forecasting.probability import (
    InsufficientEvidenceError,
    ProbabilityValidationError,
    normalize_probabilities,
    require_sufficient_evidence,
)


def test_normalize_probabilities_exact_100():
    norm = normalize_probabilities({"Bullish": 33.3, "Bearish": 33.3, "Neutral": 33.3}, tolerance=1.0)
    assert round(sum(norm.values()), 2) == 100.0
    assert all(v >= 0 for v in norm.values())


def test_normalize_probabilities_rejects_negative_and_out_of_tolerance():
    with pytest.raises(ProbabilityValidationError):
        normalize_probabilities({"Bullish": -10, "Bearish": 110})
    with pytest.raises(ProbabilityValidationError):
        normalize_probabilities({"Bullish": 20, "Bearish": 20}, tolerance=1.0)


def test_insufficient_evidence_refuses_forecast():
    with pytest.raises(InsufficientEvidenceError):
        require_sufficient_evidence(["Only one fact"], min_items=2)

    ctx = ForecastRequestContext(
        event_name="US CPI",
        event_type="CPI",
        consensus_summary="0.3% MoM",
        priced_in_summary="Consensus",
        supporting_evidence=["Single weak point"],
        contradictory_evidence=[],
        source_urls=[],
    )
    res = forecasting_engine.generate_full_package(ctx)
    assert res["status"] == "INSUFFICIENT_EVIDENCE"
    assert res["model_status"] == "UNAVAILABLE"


def test_separate_gold_and_nas100_models_sum_to_100():
    ctx = ForecastRequestContext(
        event_name="US Core CPI",
        event_type="CPI",
        consensus_summary="0.3% MoM",
        priced_in_summary="25 bps cut priced in",
        supporting_evidence=["Cleveland Fed Nowcast", "Core services sticky in prior BLS release"],
        contradictory_evidence=["Shelter disinflation lagging in Zillow index"],
        source_urls=["https://www.bls.gov/cpi/"],
        usd_pressure=0.4,
        real_yield_pressure=0.5,
        safe_haven_geopolitical_risk=0.7,
        vix_risk_stress=0.6,
    )
    res = forecasting_engine.generate_full_package(ctx)
    assert res["status"] == "OK"
    assert res["model_status"] == "EXPERIMENTAL"
    assert round(sum(res["event_outcome_model"]["distribution"].values()), 2) == 100.0
    assert round(sum(res["gold_reaction_model"]["distribution"].values()), 2) == 100.0
    assert round(sum(res["nas100_reaction_model"]["distribution"].values()), 2) == 100.0
    # Gold and NAS100 are distinct models with different driver sensitivity
    assert res["gold_reaction_model"]["distribution"] != res["nas100_reaction_model"]["distribution"]


def test_bayesian_update_sums_to_100():
    post = bayesian_update(
        {"Above": 33.34, "In line": 33.33, "Below": 33.33},
        {"Above": 1.6, "In line": 1.0, "Below": 0.6},
    )
    assert round(sum(post.values()), 2) == 100.0
    assert post["Above"] > post["Below"]


def test_brier_score_and_log_loss_and_calibration():
    assert math.isclose(brier_score_binary([1.0, 0.0], [1, 0]), 0.0, abs_tol=1e-9)
    assert math.isclose(brier_score_binary([0.5, 0.5], [1, 0]), 0.25, abs_tol=1e-9)

    dists = [
        {"Bullish": 80.0, "Bearish": 10.0, "Neutral": 10.0},
        {"Bullish": 20.0, "Bearish": 70.0, "Neutral": 10.0},
    ]
    labels = ["Bullish", "Bearish"]
    mc_brier = brier_score_multiclass(dists, labels)
    mc_ll = log_loss_multiclass(dists, labels)
    assert 0.0 < mc_brier < 0.2
    assert 0.0 < mc_ll < 0.5

    bins = calibration_curve_bins([0.1, 0.2, 0.8, 0.9], [0, 0, 1, 1], n_bins=5)
    assert len(bins) == 5


def test_walk_forward_validation_chronological():
    records = []
    for i in range(10):
        outcome = "Bullish" if i % 2 == 0 else "Bearish"
        dist = (
            {"Bullish": 70.0, "Bearish": 20.0, "Neutral": 10.0}
            if outcome == "Bullish"
            else {"Bullish": 20.0, "Bearish": 70.0, "Neutral": 10.0}
        )
        records.append(
            {
                "timestamp_utc": f"2026-01-{i+1:02d}T13:30:00+00:00",
                "distribution": dist,
                "realized_outcome": outcome,
            }
        )
    res = walk_forward_validation(records, min_train_size=5)
    assert res["status"] == "EVALUATED"
    assert res["sample_size"] == 5
    assert res["model_brier_score"] < res["baseline_brier_score"]
    assert res["skill_score_vs_baseline"] > 0
