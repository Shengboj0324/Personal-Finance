"""Engle-Granger cointegration of a sector ETF against SPY.

The tradable book is long-only, so the test is used as a veto: a sector
that is cointegrated with SPY and at least two formation standard deviations
rich is not bought. The dollar-neutral spread, which needs a short sale, is
a separate diagnostic and is not part of the tradable weights.

Critical values are MacKinnon (2010) for two series and a constant. The
augmented Dickey-Fuller regression on the residual has one fixed lag and
no constant, because the cointegrating regression already removed the mean.
The lag is not chosen by an information criterion.
"""

from __future__ import annotations

import numpy as np

from algorithms.codms.tools_spec import MACKINNON_N2_5PCT, ToolsSpec


def mackinnon_5pct(nobs: int) -> float:
    b0, b1, b2, b3 = MACKINNON_N2_5PCT
    if nobs < 20:
        return float("nan")
    inv = 1.0 / nobs
    return float(b0 + b1 * inv + b2 * inv**2 + b3 * inv**3)


def adf_tstat(residual: np.ndarray, lag: int) -> float:
    """t-statistic on the lagged level in an ADF regression with ``lag`` differences."""

    series = np.asarray(residual, dtype=float)
    if lag < 0 or series.size < lag + 8 or not np.all(np.isfinite(series)):
        return float("nan")
    change = np.diff(series)
    # Δe_t on e_{t-1} and Δe_{t-1}, ..., Δe_{t-lag}. No intercept.
    y = change[lag:]
    columns = [series[lag:-1]]
    for step in range(1, lag + 1):
        columns.append(change[lag - step : len(change) - step])
    design = np.column_stack(columns)
    if design.shape[0] <= design.shape[1] + 2:
        return float("nan")
    coef, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
    if rank < design.shape[1]:
        return float("nan")
    fitted = design @ coef
    degrees = design.shape[0] - design.shape[1]
    sigma2 = float(np.sum((y - fitted) ** 2) / degrees)
    if sigma2 <= 0:
        return float("nan")
    try:
        variance = sigma2 * np.linalg.inv(design.T @ design)
    except np.linalg.LinAlgError:
        return float("nan")
    standard_error = float(np.sqrt(variance[0, 0]))
    if standard_error <= 0 or not np.isfinite(standard_error):
        return float("nan")
    return float(coef[0] / standard_error)


def spread_snapshot(
    sector_close: np.ndarray,
    spy_close: np.ndarray,
    t: int,
    spec: ToolsSpec,
) -> tuple[float, float, float]:
    """Formation beta, today's z-score, and the ADF t-statistic.

    The cointegrating regression and its residual scale use closes in
    ``[t - lookback, t)``. Today's close is priced with those coefficients,
    so it is not inside the fit that defines the mean of the residual.
    Returns ``(nan, nan, nan)`` when the window is not usable.
    """

    start = t - spec.pair_lookback
    if start < 0 or t >= sector_close.shape[0]:
        return (float("nan"),) * 3
    sector = np.log(sector_close[start:t])
    spy = np.log(spy_close[start:t])
    today_sector = float(sector_close[t])
    today_spy = float(spy_close[t])
    if (
        not np.all(np.isfinite(sector))
        or not np.all(np.isfinite(spy))
        or today_sector <= 0
        or today_spy <= 0
        or np.any(sector_close[start:t] <= 0)
        or np.any(spy_close[start:t] <= 0)
    ):
        return (float("nan"),) * 3
    design = np.column_stack([np.ones(spec.pair_lookback), spy])
    coef, _, rank, _ = np.linalg.lstsq(design, sector, rcond=None)
    if rank < 2:
        return (float("nan"),) * 3
    intercept, beta = float(coef[0]), float(coef[1])
    residual = sector - design @ coef
    scale = float(np.std(residual, ddof=1))
    if scale <= 0 or not np.isfinite(scale):
        return beta, float("nan"), float("nan")
    z_score = (np.log(today_sector) - intercept - beta * np.log(today_spy)) / scale
    t_stat = adf_tstat(residual, spec.adf_lag)
    return beta, float(z_score), t_stat


def hedge_is_usable(beta: float, spec: ToolsSpec) -> bool:
    return bool(np.isfinite(beta) and spec.pair_hedge_min <= beta <= spec.pair_hedge_max)


def is_cointegrated(t_stat: float, nobs: int) -> bool:
    critical = mackinnon_5pct(nobs)
    return bool(np.isfinite(t_stat) and np.isfinite(critical) and t_stat < critical)


def rich_veto(beta: float, z_score: float, t_stat: float, nobs: int, spec: ToolsSpec) -> bool:
    """True when a long-only book should refuse the sector at this close."""

    return bool(
        hedge_is_usable(beta, spec)
        and is_cointegrated(t_stat, nobs)
        and np.isfinite(z_score)
        and z_score >= spec.pair_z_enter
    )


def adf_nobs(residual_length: int, lag: int) -> int:
    """Rows in the ADF regression: one is lost to the difference, plus ``lag``."""

    return residual_length - 1 - lag
