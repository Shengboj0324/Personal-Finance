"""Causal price signals.

Every output at index t is a function of closes at indices <= t only.
"""

from __future__ import annotations

import numpy as np

from algorithms.codms.spec import Spec


def momentum(close: np.ndarray, spec: Spec) -> np.ndarray:
    """12-1 style momentum. ``close`` is shaped (T, N). NaN until the window fills."""

    t_count, n = close.shape
    out = np.full((t_count, n), np.nan, dtype=float)
    start = spec.mom_lookback
    if t_count <= start:
        return out
    # At t, numerator is close[t - skip], denominator is close[t - lookback].
    numer = close[start - spec.mom_skip : t_count - spec.mom_skip]
    denom = close[: t_count - start]
    with np.errstate(divide="ignore", invalid="ignore"):
        raw = numer / denom - 1.0
    out[start:] = np.where(np.isfinite(raw), raw, np.nan)
    return out


def simple_moving_average(close: np.ndarray, window: int) -> np.ndarray:
    """Trailing simple average including today. NaN until ``window`` closes exist."""

    t_count, n = close.shape
    out = np.full((t_count, n), np.nan, dtype=float)
    if t_count < window or window < 1:
        return out
    # A missing print must blank the windows that touch it, then let the
    # average resume. cumsum on raw NaNs would blank the rest of the series.
    valid = np.isfinite(close)
    filled = np.where(valid, close, 0.0)
    cumulative = np.cumsum(filled, axis=0)
    counts = np.cumsum(valid.astype(np.int32), axis=0)
    window_sum = cumulative[window - 1 :].copy()
    window_count = counts[window - 1 :].astype(float)
    if t_count > window:
        window_sum[1:] -= cumulative[:-window]
        window_count[1:] -= counts[:-window]
    complete = window_count == window
    window_sum[complete] = window_sum[complete] / window
    window_sum[~complete] = np.nan
    out[window - 1 :] = window_sum
    return out


def realized_vol(close_1d: np.ndarray, lookback: int, periods_per_year: int) -> np.ndarray:
    """Annualized sample volatility of simple close-to-close returns, through today."""

    t_count = close_1d.shape[0]
    out = np.full(t_count, np.nan, dtype=float)
    returns = np.full(t_count, np.nan, dtype=float)
    if t_count < 2:
        return out
    with np.errstate(divide="ignore", invalid="ignore"):
        returns[1:] = close_1d[1:] / close_1d[:-1] - 1.0
    if lookback < 2 or t_count <= lookback:
        return out
    # returns[t - lookback + 1 : t + 1] is the window ending at t.
    for t in range(lookback, t_count):
        window = returns[t - lookback + 1 : t + 1]
        if np.any(~np.isfinite(window)):
            continue
        out[t] = float(np.std(window, ddof=1) * np.sqrt(periods_per_year))
    return out


def equity_budget(spy_vol: float, spec: Spec) -> float:
    """Scale-down only. Missing or zero vol leaves the book fully invested."""

    if not np.isfinite(spy_vol) or spy_vol <= 0:
        return 1.0
    return float(min(1.0, spec.vol_target / spy_vol))
