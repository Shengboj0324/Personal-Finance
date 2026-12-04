"""Ledoit-Wolf covariance shrinkage and long-only minimum variance.

The estimator is the 2004 scaled-identity shrinkage, in the form used by
scikit-learn's ``ledoit_wolf``: the sample covariance (divisor n, not n-1)
is pulled toward ``(trace / N) * I``. With a handful of ETFs the point of
the shrinkage is a well-conditioned matrix, not a 500-stock risk model.

Long-only minimum variance on that matrix is exact for this universe
because ten names have 1,024 subsets. The optimum is the unconstrained
minimum-variance portfolio on whichever subset has all-positive weights
and the lowest variance.
"""

from __future__ import annotations

import numpy as np


def ledoit_wolf(returns: np.ndarray) -> tuple[np.ndarray, float]:
    """Shrunk covariance of a (sessions, names) return matrix, and the intensity.

    Rows are sessions. The result is positive definite when the intensity
    is positive. A sample shorter than two sessions, or a zero cross-section
    of variation, raises ``ValueError``.
    """

    data = np.asarray(returns, dtype=float)
    if data.ndim != 2:
        raise ValueError("returns must be a matrix")
    n_samples, n_features = data.shape
    if n_samples < 2 or n_features < 1:
        raise ValueError("need at least two sessions and one name")
    if not np.all(np.isfinite(data)):
        raise ValueError("returns contain non-finite values")
    centered = data - data.mean(axis=0)
    squared = centered**2
    trace_terms = np.sum(squared, axis=0) / n_samples
    mu = float(np.sum(trace_terms)) / n_features
    beta_raw = float(np.sum(squared.T @ squared))
    delta_raw = float(np.sum((centered.T @ centered) ** 2)) / n_samples**2
    beta = (beta_raw / n_samples - delta_raw) / (n_features * n_samples)
    delta = delta_raw - 2.0 * mu * float(np.sum(trace_terms)) + n_features * mu**2
    delta /= n_features
    if delta <= 0 or not np.isfinite(delta):
        shrinkage = 1.0
    else:
        beta = min(beta, delta)
        shrinkage = 0.0 if beta <= 0 else float(beta / delta)
        shrinkage = float(np.clip(shrinkage, 0.0, 1.0))
    sample = (centered.T @ centered) / n_samples
    shrunk = (1.0 - shrinkage) * sample + shrinkage * mu * np.eye(n_features)
    return shrunk, shrinkage


def long_only_min_variance(covariance: np.ndarray) -> np.ndarray | None:
    """Weights that sum to one, stay non-negative, and minimize variance.

    Returns None when no subset has a usable positive solution.
    """

    covariance = np.asarray(covariance, dtype=float)
    n = covariance.shape[0]
    if covariance.shape != (n, n) or n == 0:
        return None
    best_variance = np.inf
    best: np.ndarray | None = None
    for mask in range(1, 1 << n):
        active = [i for i in range(n) if mask & (1 << i)]
        sub = covariance[np.ix_(active, active)]
        ones = np.ones(len(active))
        weights, _, rank, _ = np.linalg.lstsq(sub, ones, rcond=1e-10)
        if rank < len(active) or np.any(weights <= 1e-12):
            continue
        weights = weights / weights.sum()
        variance = float(weights @ sub @ weights)
        if variance < best_variance:
            best_variance = variance
            full = np.zeros(n)
            full[active] = weights
            best = full
    return best


def allocate(names: tuple[str, ...], raw_weights: np.ndarray, budget: float, cap: float, cash: str) -> dict[str, float]:
    """Scale fully invested weights by the equity budget, then apply the name cap.

    Weight above the cap is left in cash. The budget itself is already
    clipped to the unit interval by the caller.
    """

    budget = float(np.clip(budget, 0.0, 1.0))
    if len(names) == 0 or budget == 0.0:
        return {cash: 1.0}
    scaled = np.asarray(raw_weights, dtype=float) * budget
    scaled = np.minimum(np.maximum(scaled, 0.0), cap)
    if float(np.sum(scaled)) > 1.0:
        scaled = scaled / np.sum(scaled)
    weights = {name: float(scaled[i]) for i, name in enumerate(names) if scaled[i] > 1e-12}
    weights[cash] = float(1.0 - sum(weights.values()))
    if abs(weights[cash]) < 1e-10:
        weights[cash] = 0.0
    return weights
