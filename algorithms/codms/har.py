"""Next-day variance forecast from daily bars.

Garman and Klass (1980) turn one day's open, high, low, and close into a
variance estimate. Corsi (2009) forecasts the next day's variance with a
heterogeneous autoregression on the daily, weekly, and monthly averages.
Daily ranges are not 5-minute realized variance. The forecast is the
version of HAR a daily-bar account can actually compute, and it is applied
only to scale exposure down.
"""

from __future__ import annotations

import numpy as np

_LOG2 = float(np.log(2.0))
_GK_CLOSE = 2.0 * _LOG2 - 1.0


def garman_klass(open_: np.ndarray, high: np.ndarray, low: np.ndarray, close: np.ndarray) -> np.ndarray:
    """One variance estimate per session. Negative numerical values are floored at zero."""

    with np.errstate(divide="ignore", invalid="ignore"):
        hl = np.log(high / low)
        co = np.log(close / open_)
        variance = 0.5 * hl**2 - _GK_CLOSE * co**2
    bad = (
        ~np.isfinite(variance)
        | (open_ <= 0)
        | (high <= 0)
        | (low <= 0)
        | (close <= 0)
        | (high < low)
    )
    variance = np.where(bad, np.nan, variance)
    return np.where(np.isfinite(variance), np.maximum(variance, 0.0), np.nan)


def har_variance_forecast(variance: np.ndarray, week: int, month: int, ols_window: int) -> np.ndarray:
    """Forecast of next session's variance, using data through today only.

    The regression at t is fit on completed pairs whose target session is
    t or earlier. The coefficients are then applied to the averages known
    at t. A non-positive forecast is returned as NaN so the caller can
    fall back to trailing volatility instead of treating a bad fit as zero risk.
    """

    variance = np.asarray(variance, dtype=float)
    t_count = variance.shape[0]
    out = np.full(t_count, np.nan)
    if week < 1 or month < week or ols_window < month + 2:
        return out
    daily, weekly, monthly = _features(variance, week, month)
    first = month - 1 + ols_window
    for t in range(first, t_count):
        start = t - ols_window
        # Features on s, target variance[s + 1], for s = start .. t-1.
        target = variance[start + 1 : t + 1]
        columns = (
            np.ones(ols_window),
            daily[start:t],
            weekly[start:t],
            monthly[start:t],
        )
        design = np.column_stack(columns)
        if not np.all(np.isfinite(design)) or not np.all(np.isfinite(target)):
            continue
        coef, _, rank, _ = np.linalg.lstsq(design, target, rcond=None)
        if rank < design.shape[1]:
            continue
        row = np.array([1.0, daily[t], weekly[t], monthly[t]])
        if not np.all(np.isfinite(row)):
            continue
        forecast = float(row @ coef)
        if forecast > 0:
            out[t] = forecast
    return out


def annualized_vol(next_day_variance: float, periods_per_year: int) -> float:
    if not np.isfinite(next_day_variance) or next_day_variance <= 0:
        return float("nan")
    return float(np.sqrt(next_day_variance * periods_per_year))


def _features(variance: np.ndarray, week: int, month: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    return variance, _rolling_mean(variance, week), _rolling_mean(variance, month)


def _rolling_mean(values: np.ndarray, window: int) -> np.ndarray:
    out = np.full(values.shape, np.nan, dtype=float)
    finite = np.isfinite(values)
    filled = np.where(finite, values, 0.0)
    cumulative = np.cumsum(filled)
    counts = np.cumsum(finite.astype(np.int32))
    total = cumulative[window - 1 :].copy()
    count = counts[window - 1 :].astype(float)
    if values.shape[0] > window:
        total[1:] -= cumulative[:-window]
        count[1:] -= counts[:-window]
    complete = count == window
    total[complete] = total[complete] / window
    total[~complete] = np.nan
    out[window - 1 :] = total
    return out
