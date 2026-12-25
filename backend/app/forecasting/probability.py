"""Probability validation, exact 100% normalization, and insufficient-evidence guardrails."""

from typing import Dict


class InsufficientEvidenceError(ValueError):
    """Raised when there is not enough verified evidence to produce a probability distribution."""


class ProbabilityValidationError(ValueError):
    """Raised when a probability distribution violates mathematical invariants."""


def normalize_probabilities(
    raw_weights: Dict[str, float],
    *,
    expect_percent_scale: bool = True,
    tolerance: float = 1.0,
    decimals: int = 2,
) -> Dict[str, float]:
    """
    Validate and normalize a probability distribution so values sum to EXACTLY 100.0.

    - Rejects empty distributions or negative values.
    - When `expect_percent_scale=True`, validates that raw values are within `tolerance`
      of 100.0 (or 1.0 if decimal probabilities) before applying largest-remainder rounding.
    """
    if not raw_weights or len(raw_weights) < 2:
        raise ProbabilityValidationError(
            "Probability distribution must contain at least two mutually exclusive outcomes."
        )

    for label, val in raw_weights.items():
        if val is None or val < 0:
            raise ProbabilityValidationError(
                f"Invalid negative or null probability for '{label}': {val}"
            )

    total = float(sum(raw_weights.values()))
    if total <= 0:
        raise ProbabilityValidationError("Total probability mass must be strictly positive.")

    # Auto-detect 0..1 scale if all values <= 1.0 and total ~ 1.0
    if expect_percent_scale:
        if abs(total - 1.0) <= 0.05:
            scaled = {k: (v / total) * 100.0 for k, v in raw_weights.items()}
        elif abs(total - 100.0) <= tolerance:
            scaled = {k: (v / total) * 100.0 for k, v in raw_weights.items()}
        else:
            raise ProbabilityValidationError(
                f"Raw probability sum {total:.4f} deviates beyond tolerance ({tolerance}) from 100.0."
            )
    else:
        scaled = {k: (v / total) * 100.0 for k, v in raw_weights.items()}

    # Largest-remainder method so rounded decimals sum to exactly 100.00
    factor = 10**decimals
    target_units = 100 * factor
    floors = {k: int(v * factor) for k, v in scaled.items()}
    remainders = {k: (scaled[k] * factor) - floors[k] for k in scaled}
    deficit = target_units - sum(floors.values())

    for k in sorted(remainders.keys(), key=lambda x: remainders[x], reverse=True)[:deficit]:
        floors[k] += 1

    normalized = {k: round(floors[k] / factor, decimals) for k in raw_weights}
    assert round(sum(normalized.values()), decimals) == 100.0
    return normalized


def require_sufficient_evidence(
    evidence_items: list[str],
    min_items: int = 2,
) -> None:
    """Refuse to fabricate a probability distribution when verified evidence is insufficient."""
    cleaned = [e.strip() for e in evidence_items if e and e.strip()]
    if len(cleaned) < min_items:
        raise InsufficientEvidenceError(
            f"Insufficient verified evidence ({len(cleaned)} items; minimum {min_items} required). "
            "Forecast marked UNAVAILABLE instead of fabricating probabilities."
        )
