"""Performance statistics used by the evaluation note.

Sharpe inference follows Lo (2002) under an IID approximation, and the
probabilistic Sharpe follows Bailey and López de Prado (2012). Both are
reported so a high point estimate cannot stand in for significance.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

EULER = 0.5772156649015329


def _phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _ppf(p: float) -> float:
    """Acklam's rational approximation of the standard-normal quantile."""

    if p <= 0.0 or p >= 1.0:
        raise ValueError("probability must be in (0, 1)")
    a = [
        -3.969683028665376e01,
        2.209460984245205e02,
        -2.759285104469687e02,
        1.383577518672690e02,
        -3.066479806614716e01,
        2.506628277459239e00,
    ]
    b = [
        -5.447609879822406e01,
        1.615858368580409e02,
        -1.556989798598866e02,
        6.680131188771972e01,
        -1.328068155288572e01,
    ]
    c = [
        -7.784894002430293e-03,
        -3.223964580411365e-01,
        -2.400758277161838e00,
        -2.549732539343734e00,
        4.374664141464968e00,
        2.938163982698783e00,
    ]
    d = [
        7.784695709041462e-03,
        3.224671290700398e-01,
        2.445134137142996e00,
        3.754408661907416e00,
    ]
    plow = 0.02425
    phigh = 1 - plow
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1
        )
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1
        )
    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (
        (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)
    )


def max_drawdown(wealth: np.ndarray) -> tuple[float, int]:
    """Peak-to-trough drawdown and the longest underwater run, in sessions."""

    if wealth.size == 0:
        return 0.0, 0
    peak = np.maximum.accumulate(wealth)
    drawdown = wealth / peak - 1.0
    worst = float(drawdown.min())
    underwater = wealth < peak - 1e-15
    longest = 0
    run = 0
    for flag in underwater:
        if flag:
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    return worst, int(longest)


def summarize(returns: np.ndarray, cash_returns: np.ndarray, periods_per_year: int) -> dict[str, Any]:
    """Net-of-cost summary. Excess return is over the cash series, not zero."""

    returns = np.asarray(returns, dtype=float)
    cash_returns = np.asarray(cash_returns, dtype=float)
    excess = returns - cash_returns
    wealth = np.cumprod(1.0 + returns)
    years = returns.size / periods_per_year if returns.size else 0.0
    ending = float(wealth[-1]) if wealth.size else 1.0
    cagr = ending ** (1.0 / years) - 1.0 if years > 0 and ending > 0 else float("nan")
    vol = float(np.std(returns, ddof=1) * math.sqrt(periods_per_year)) if returns.size > 1 else float("nan")
    excess_mean = float(np.mean(excess)) if excess.size else float("nan")
    excess_std = float(np.std(excess, ddof=1)) if excess.size > 1 else float("nan")
    sharpe_daily = excess_mean / excess_std if excess_std and np.isfinite(excess_std) else float("nan")
    sharpe = sharpe_daily * math.sqrt(periods_per_year) if np.isfinite(sharpe_daily) else float("nan")
    drawdown, underwater = max_drawdown(wealth)
    skew = _moment(excess, 3)
    kurt = _moment(excess, 4)
    return {
        "sessions": int(returns.size),
        "years": years,
        "cagr": cagr,
        "volatility": vol,
        "sharpe": sharpe,
        "sharpe_daily": sharpe_daily,
        "max_drawdown": drawdown,
        "max_underwater_sessions": underwater,
        "ending_wealth": ending,
        "skew": skew,
        "kurtosis": kurt,
        "hit_rate": float(np.mean(returns > 0)) if returns.size else float("nan"),
    }


def sharpe_standard_error(sharpe_annual: float, years: float) -> float:
    """IID standard error of an annualized Sharpe, Lo's leading term.

    SE(SR) ≈ sqrt((1 + SR^2 / 2) / T) with SR and T in years.
    """

    if years <= 0 or not np.isfinite(sharpe_annual):
        return float("nan")
    return math.sqrt((1.0 + 0.5 * sharpe_annual**2) / years)


def probabilistic_sharpe(
    sharpe_daily: float,
    n_obs: int,
    skew: float,
    kurtosis: float,
    sharpe_star_daily: float = 0.0,
) -> float:
    """Probability that the true per-period Sharpe exceeds ``sharpe_star_daily``."""

    if n_obs < 2 or not np.isfinite(sharpe_daily):
        return float("nan")
    inside = 1.0 - skew * sharpe_daily + ((kurtosis - 1.0) / 4.0) * sharpe_daily**2
    if inside <= 0 or not np.isfinite(inside):
        return float("nan")
    stat = (sharpe_daily - sharpe_star_daily) * math.sqrt(n_obs - 1) / math.sqrt(inside)
    return _phi(stat)


def expected_max_sharpe(sharpe_stdev_across_trials: float, n_trials: int) -> float:
    """Expected maximum Sharpe under a null of zero true Sharpe, in the same units as the stdev.

    For a single pre-registered trial the threshold is zero: nothing was selected.
    """

    if n_trials <= 1:
        return 0.0
    if sharpe_stdev_across_trials <= 0 or not np.isfinite(sharpe_stdev_across_trials):
        return float("nan")
    z1 = _ppf(1.0 - 1.0 / n_trials)
    z2 = _ppf(1.0 - 1.0 / (n_trials * math.e))
    return sharpe_stdev_across_trials * ((1.0 - EULER) * z1 + EULER * z2)


def block_bootstrap_diff(
    left: np.ndarray,
    right: np.ndarray,
    *,
    block: int = 21,
    reps: int = 800,
    seed: int = 11,
) -> dict[str, float]:
    """Circular block bootstrap of the difference in annualized excess Sharpe.

    ``left`` and ``right`` are already excess returns over the same cash series.
    """

    left = np.asarray(left, dtype=float)
    right = np.asarray(right, dtype=float)
    n = left.size
    if n != right.size or n < block * 2:
        return {"mean": float("nan"), "p05": float("nan"), "p95": float("nan")}
    rng = np.random.default_rng(seed)
    n_blocks = int(math.ceil(n / block))
    diffs = np.empty(reps, dtype=float)
    for i in range(reps):
        starts = rng.integers(0, n, size=n_blocks)
        idx = np.concatenate([np.arange(s, s + block) % n for s in starts])[:n]
        diffs[i] = _ann_sharpe(left[idx]) - _ann_sharpe(right[idx])
    return {
        "mean": float(np.mean(diffs)),
        "p05": float(np.quantile(diffs, 0.05)),
        "p95": float(np.quantile(diffs, 0.95)),
    }


def _ann_sharpe(excess: np.ndarray, periods_per_year: int = 252) -> float:
    std = float(np.std(excess, ddof=1))
    if std == 0 or not np.isfinite(std):
        return float("nan")
    return float(np.mean(excess) / std * math.sqrt(periods_per_year))


def _moment(values: np.ndarray, order: int) -> float:
    if values.size < order + 1:
        return float("nan")
    mean = float(np.mean(values))
    std = float(np.std(values, ddof=1))
    if std == 0 or not np.isfinite(std):
        return float("nan")
    centered = (values - mean) / std
    return float(np.mean(centered**order))
