"""Statistical calibration, scoring rules (Brier, Log Loss), Bayesian updating, and walk-forward validation."""

from typing import Any, Dict, List, Sequence
import math
import numpy as np

from app.forecasting.probability import normalize_probabilities


def brier_score_binary(predicted_probs: Sequence[float], realized_outcomes: Sequence[int]) -> float:
    """Compute binary Brier score in [0, 1] (lower is better). Probabilities in [0, 1]."""
    if len(predicted_probs) == 0 or len(predicted_probs) != len(realized_outcomes):
        raise ValueError("predicted_probs and realized_outcomes must be non-empty and equal length.")
    p = np.asarray(predicted_probs, dtype=float)
    y = np.asarray(realized_outcomes, dtype=float)
    if np.any((p < 0.0) | (p > 1.0)):
        raise ValueError("Probabilities must be in [0, 1].")
    return float(np.mean((p - y) ** 2))


def brier_score_multiclass(
    predicted_distributions: Sequence[Dict[str, float]],
    realized_labels: Sequence[str],
) -> float:
    """
    Compute multiclass Brier score: mean over samples of sum_k (p_k - y_k)^2.
    Accepts percentages (0..100) or decimals (0..1).
    """
    if len(predicted_distributions) == 0 or len(predicted_distributions) != len(realized_labels):
        raise ValueError("Distributions and realized labels must be non-empty and equal length.")

    scores: list[float] = []
    for dist, actual in zip(predicted_distributions, realized_labels):
        total = sum(dist.values())
        scale = 100.0 if total > 1.5 else 1.0
        sq_err = 0.0
        for label, val in dist.items():
            p = val / scale
            y = 1.0 if label == actual else 0.0
            sq_err += (p - y) ** 2
        if actual not in dist:
            sq_err += 1.0
        scores.append(sq_err)
    return float(np.mean(scores))


def log_loss_multiclass(
    predicted_distributions: Sequence[Dict[str, float]],
    realized_labels: Sequence[str],
    eps: float = 1e-15,
) -> float:
    """Compute multiclass log loss (cross-entropy). Lower is better."""
    if len(predicted_distributions) == 0 or len(predicted_distributions) != len(realized_labels):
        raise ValueError("Distributions and realized labels must be non-empty and equal length.")

    losses: list[float] = []
    for dist, actual in zip(predicted_distributions, realized_labels):
        total = sum(dist.values())
        scale = 100.0 if total > 1.5 else 1.0
        p = dist.get(actual, 0.0) / scale
        p_clipped = min(max(p, eps), 1.0 - eps)
        losses.append(-math.log(p_clipped))
    return float(np.mean(losses))


def calibration_curve_bins(
    predicted_probs: Sequence[float],
    realized_outcomes: Sequence[int],
    n_bins: int = 5,
) -> List[Dict[str, Any]]:
    """Group predicted probabilities [0, 1] into calibration bins to compare predicted vs empirical frequency."""
    if len(predicted_probs) == 0 or len(predicted_probs) != len(realized_outcomes):
        return []
    p = np.asarray(predicted_probs, dtype=float)
    y = np.asarray(realized_outcomes, dtype=float)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    bins = []
    for i in range(n_bins):
        low, high = float(edges[i]), float(edges[i + 1])
        mask = (p >= low) & (p <= high if i == n_bins - 1 else p < high)
        count = int(np.sum(mask))
        bins.append(
            {
                "bin_range": f"{int(low * 100)}-{int(high * 100)}%",
                "count": count,
                "mean_predicted_pct": round(float(np.mean(p[mask])) * 100.0, 2) if count > 0 else None,
                "empirical_frequency_pct": round(float(np.mean(y[mask])) * 100.0, 2) if count > 0 else None,
            }
        )
    return bins


def bayesian_update(
    prior_pct: Dict[str, float],
    likelihood_ratios: Dict[str, float],
) -> Dict[str, float]:
    """
    Apply Bayes' rule to update a prior probability distribution given evidence likelihoods.
    Returns an exact 100.00% normalized posterior distribution.
    """
    prior_norm = normalize_probabilities(prior_pct, expect_percent_scale=True, tolerance=1.0)
    unnormalized = {}
    for outcome, prior_val in prior_norm.items():
        lr = float(likelihood_ratios.get(outcome, 1.0))
        if lr < 0:
            raise ValueError(f"Likelihood ratio cannot be negative for '{outcome}': {lr}")
        unnormalized[outcome] = (prior_val / 100.0) * lr
    return normalize_probabilities(unnormalized, expect_percent_scale=False)


def walk_forward_validation(
    records: List[Dict[str, Any]],
    min_train_size: int = 5,
) -> Dict[str, Any]:
    """
    Strict chronological out-of-sample walk-forward validation.
    Each record must contain: {"timestamp_utc": str, "distribution": dict, "realized_outcome": str}.
    Prevents look-ahead bias by evaluating strictly in timestamp order and comparing against
    an expanding-window empirical climatology baseline.
    """
    ordered = sorted(records, key=lambda r: r["timestamp_utc"])
    if len(ordered) <= min_train_size:
        return {
            "status": "INSUFFICIENT_HISTORY",
            "sample_size": len(ordered),
            "min_required": min_train_size + 1,
            "model_brier_score": None,
            "baseline_brier_score": None,
            "model_log_loss": None,
            "skill_score_vs_baseline": None,
        }

    oos_dists: list[dict[str, float]] = []
    baseline_dists: list[dict[str, float]] = []
    oos_outcomes: list[str] = []

    for idx in range(min_train_size, len(ordered)):
        # Strictly past-only training slice (prevents look-ahead bias)
        train_slice = ordered[:idx]
        test_item = ordered[idx]
        classes = list(test_item["distribution"].keys())

        # Empirical Laplace-smoothed baseline from past outcomes only
        counts = {c: 1.0 for c in classes}
        for tr in train_slice:
            if tr["realized_outcome"] in counts:
                counts[tr["realized_outcome"]] += 1.0
        base_dist = normalize_probabilities(counts, expect_percent_scale=False)

        oos_dists.append(test_item["distribution"])
        baseline_dists.append(base_dist)
        oos_outcomes.append(test_item["realized_outcome"])

    model_brier = brier_score_multiclass(oos_dists, oos_outcomes)
    base_brier = brier_score_multiclass(baseline_dists, oos_outcomes)
    model_ll = log_loss_multiclass(oos_dists, oos_outcomes)
    skill = 1.0 - (model_brier / base_brier) if base_brier > 0 else 0.0

    hits = sum(
        1
        for d, y in zip(oos_dists, oos_outcomes)
        if max(d.items(), key=lambda kv: kv[1])[0] == y
    )

    return {
        "status": "EVALUATED",
        "validation_method": "strict_chronological_walk_forward_oos",
        "sample_size": len(oos_outcomes),
        "model_brier_score": round(model_brier, 4),
        "baseline_brier_score": round(base_brier, 4),
        "model_log_loss": round(model_ll, 4),
        "skill_score_vs_baseline": round(skill, 4),
        "directional_accuracy_pct": round((hits / len(oos_outcomes)) * 100.0, 2),
    }
