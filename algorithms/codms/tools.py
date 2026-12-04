"""Tradable combination of the three tools, plus a short-sale diagnostic.

Decisions still use the close and still trade at the next open. The
benchmark's trend gate and positive 12-1 gate stay in front. HAR replaces
the trailing-volatility budget when a positive forecast exists. Ledoit-Wolf
minimum variance replaces equal weight across every name that passes the
gates. A cointegrated sector that is rich versus SPY is dropped. A 0.10
one-way turnover band suppresses small rebalances. A name that has lost
its gate is sold even inside that band.

``run_pairs_diagnostic`` is the dollar-neutral spread. It can short. It is
not a candidate for the long-only account.
"""

from __future__ import annotations

import numpy as np

from algorithms.codms.engine import Panel, RunResult, _account
from algorithms.codms.har import annualized_vol, garman_klass, har_variance_forecast
from algorithms.codms.pairs import adf_nobs, hedge_is_usable, is_cointegrated, rich_veto, spread_snapshot
from algorithms.codms.portfolio import CASH, one_way_turnover
from algorithms.codms.shrinkage import allocate, ledoit_wolf, long_only_min_variance
from algorithms.codms.signals import equity_budget, momentum, realized_vol, simple_moving_average
from algorithms.codms.spec import Spec
from algorithms.codms.tools_spec import ToolsSpec


def run_tools(panel: Panel, high: np.ndarray, low: np.ndarray, spec: ToolsSpec) -> RunResult:
    close = panel.close
    t_count, n_names = close.shape
    tickers = panel.tickers
    spy_col = tickers.index(spec.vol_ticker)
    bridge = _bridge_spec(spec)
    mom = momentum(close, bridge)
    sma = simple_moving_average(close, spec.sma_window)
    trailing = realized_vol(close[:, spy_col], spec.vol_lookback_fallback, spec.periods_per_year)
    variance = garman_klass(panel.open[:, spy_col], high[:, spy_col], low[:, spy_col], close[:, spy_col])
    forecast = har_variance_forecast(variance, spec.har_week, spec.har_month, spec.har_ols)
    returns = _close_returns(close)
    warmup = max(
        spec.mom_lookback,
        spec.sma_window,
        spec.cov_lookback,
        spec.pair_lookback,
        spec.har_month - 1 + spec.har_ols,
    )
    decisions: list[dict[str, float] | None] = [None] * t_count
    held_at: list[tuple[str, ...]] = [tuple() for _ in range(t_count)]
    previous: dict[str, float] | None = None
    har_days = 0
    veto_days = 0
    decision_days = 0

    for t in range(warmup, t_count):
        eligible, vetoes = _eligible(t, tickers, spy_col, close, mom, sma, spec)
        decision_days += 1
        veto_days += vetoes
        if spec.use_har and np.isfinite(forecast[t]) and forecast[t] > 0:
            har_days += 1
        proposed_budget = _budget(t, forecast, trailing, spec)
        raw = _raw_weights(t, eligible, tickers, returns, spec)
        proposed = allocate(tuple(eligible), raw, proposed_budget, spec.max_name_weight, CASH)
        if previous is not None and not _must_trade(previous, eligible) and one_way_turnover(previous, proposed) < spec.weight_band:
            proposed = dict(previous)
        decisions[t] = proposed
        held_at[t] = tuple(name for name, weight in proposed.items() if name != CASH and weight > 0)
        previous = proposed

    result = _account(panel, decisions, held_at, bridge)
    result.notes["har_forecast_share"] = har_days / decision_days if decision_days else float("nan")
    result.notes["vetoed_name_sessions"] = veto_days
    result.notes["decision_sessions"] = decision_days
    return result


def run_pairs_diagnostic(panel: Panel, spec: ToolsSpec) -> RunResult:
    """One SPY-versus-sector spread. Gross exposure is one. Shorts are allowed.

    An open spread is kept while it stays cointegrated and the z-score has
    not fallen back through the exit band. Borrow is charged on the short
    notional at the pre-registered annual rate. This result is evidence
    about the spread. It is not a tradable variant of the long-only book.
    """

    close = panel.close
    t_count, _n = close.shape
    tickers = panel.tickers
    spy_col = tickers.index(spec.vol_ticker)
    warmup = spec.pair_lookback + spec.adf_lag + 5
    decisions: list[dict[str, float] | None] = [None] * t_count
    held_at: list[tuple[str, ...]] = [tuple() for _ in range(t_count)]
    # direction +1: long the sector, short SPY. -1: the other way.
    open_pair: tuple[int, int] | None = None

    for t in range(warmup, t_count):
        snapshots = {
            j: _snapshot(t, j, spy_col, close, spec)
            for j in range(len(tickers))
            if j != spy_col
        }
        if open_pair is not None:
            open_pair = _keep_or_flat(open_pair, snapshots, spec)
        if open_pair is None:
            open_pair = _best_entry(list(snapshots.values()), spec)
        weights = _spread_weights(open_pair, tickers, spy_col, close, t, spec)
        decisions[t] = weights
        held_at[t] = tuple(name for name, weight in weights.items() if name != CASH and abs(weight) > 0)

    result = _account(panel, decisions, held_at, _bridge_spec(spec))
    borrow = np.array(
        [
            sum(-weight for name, weight in row.items() if name != CASH and weight < 0)
            * spec.borrow_annual
            / spec.periods_per_year
            for row in result.weights
        ],
        dtype=float,
    )
    result.returns = (1.0 + result.returns) * (1.0 - borrow) - 1.0
    result.costs = result.costs + borrow
    result.notes["average_gross"] = float(
        np.mean([sum(abs(weight) for name, weight in row.items() if name != CASH) for row in result.weights])
    )
    result.notes["borrow_annual"] = spec.borrow_annual
    return result


def _eligible(
    t: int,
    tickers: tuple[str, ...],
    spy_col: int,
    close: np.ndarray,
    mom: np.ndarray,
    sma: np.ndarray,
    spec: ToolsSpec,
) -> tuple[list[str], int]:
    names: list[str] = []
    vetoes = 0
    nobs = adf_nobs(spec.pair_lookback, spec.adf_lag)
    for j, name in enumerate(tickers):
        if not (
            np.isfinite(mom[t, j])
            and np.isfinite(sma[t, j])
            and np.isfinite(close[t, j])
            and close[t, j] > sma[t, j]
            and mom[t, j] > 0
        ):
            continue
        if spec.use_pairs and j != spy_col:
            beta, z_score, t_stat = spread_snapshot(close[:, j], close[:, spy_col], t, spec)
            if rich_veto(beta, z_score, t_stat, nobs, spec):
                vetoes += 1
                continue
        names.append(name)
    return names, vetoes


def _budget(t: int, forecast: np.ndarray, trailing: np.ndarray, spec: ToolsSpec) -> float:
    bridge = _bridge_spec(spec)
    if spec.use_har:
        sigma = annualized_vol(float(forecast[t]), spec.periods_per_year)
        if np.isfinite(sigma) and sigma > 0:
            return equity_budget(sigma, bridge)
    return equity_budget(float(trailing[t]), bridge)


def _raw_weights(
    t: int,
    eligible: list[str],
    tickers: tuple[str, ...],
    returns: np.ndarray,
    spec: ToolsSpec,
) -> np.ndarray:
    count = len(eligible)
    if count == 0:
        return np.zeros(0)
    if count == 1 or not spec.use_shrink:
        return np.full(count, 1.0 / count)
    columns = [tickers.index(name) for name in eligible]
    window = returns[t - spec.cov_lookback + 1 : t + 1][:, columns]
    if window.shape[0] < spec.cov_lookback or not np.all(np.isfinite(window)):
        return np.full(count, 1.0 / count)
    try:
        covariance, _intensity = ledoit_wolf(window)
        weights = long_only_min_variance(covariance)
    except ValueError:
        weights = None
    if weights is None:
        return np.full(count, 1.0 / count)
    return weights


def _must_trade(previous: dict[str, float], eligible: list[str]) -> bool:
    allowed = set(eligible)
    return any(name not in allowed and weight > 1e-8 for name, weight in previous.items() if name != CASH)


def _close_returns(close: np.ndarray) -> np.ndarray:
    out = np.full_like(close, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        out[1:] = close[1:] / close[:-1] - 1.0
    return out


def _bridge_spec(spec: ToolsSpec) -> Spec:
    """Accounting fields the shared engine reads. Selection fields are unused."""

    return Spec(
        mom_lookback=spec.mom_lookback,
        mom_skip=spec.mom_skip,
        sma_window=spec.sma_window,
        vol_lookback=spec.vol_lookback_fallback,
        vol_target=spec.vol_target,
        cost_per_side=spec.cost_per_side,
        periods_per_year=spec.periods_per_year,
        vol_ticker=spec.vol_ticker,
        max_name_weight=spec.max_name_weight,
    )


def _snapshot(t: int, sector: int, spy_col: int, close: np.ndarray, spec: ToolsSpec) -> tuple[int, float, float, float]:
    beta, z_score, t_stat = spread_snapshot(close[:, sector], close[:, spy_col], t, spec)
    return sector, beta, z_score, t_stat


def _keep_or_flat(
    open_pair: tuple[int, int],
    snapshots: dict[int, tuple[int, float, float, float]],
    spec: ToolsSpec,
) -> tuple[int, int] | None:
    """Hold while the z-score is still beyond the exit band on the entry side.

    Crossing back through the exit band closes the spread. A same-day jump
    through zero to the other entry band is a new entry, chosen below, not
    a position that is carried across the band.
    """

    sector, direction = open_pair
    _sector, beta, z_score, t_stat = snapshots[sector]
    nobs = adf_nobs(spec.pair_lookback, spec.adf_lag)
    if not hedge_is_usable(beta, spec) or not is_cointegrated(t_stat, nobs) or not np.isfinite(z_score):
        return None
    if direction == 1 and z_score <= -spec.pair_z_exit:
        return open_pair
    if direction == -1 and z_score >= spec.pair_z_exit:
        return open_pair
    return None


def _best_entry(snapshots: list[tuple[int, float, float, float]], spec: ToolsSpec) -> tuple[int, int] | None:
    nobs = adf_nobs(spec.pair_lookback, spec.adf_lag)
    best: tuple[float, int, int] | None = None
    for sector, beta, z_score, t_stat in snapshots:
        if not hedge_is_usable(beta, spec) or not is_cointegrated(t_stat, nobs) or not np.isfinite(z_score):
            continue
        if z_score <= -spec.pair_z_enter:
            direction = 1
        elif z_score >= spec.pair_z_enter:
            direction = -1
        else:
            continue
        if best is None or t_stat < best[0]:
            best = (t_stat, sector, direction)
    if best is None:
        return None
    return best[1], best[2]


def _spread_weights(
    open_pair: tuple[int, int] | None,
    tickers: tuple[str, ...],
    spy_col: int,
    close: np.ndarray,
    t: int,
    spec: ToolsSpec,
) -> dict[str, float]:
    if open_pair is None:
        return {CASH: 1.0}
    sector, direction = open_pair
    beta, _z, _t = spread_snapshot(close[:, sector], close[:, spy_col], t, spec)
    if not hedge_is_usable(beta, spec):
        return {CASH: 1.0}
    sector_weight = direction / (1.0 + beta)
    spy_weight = -beta * sector_weight
    return {
        tickers[sector]: float(sector_weight),
        tickers[spy_col]: float(spy_weight),
        CASH: float(1.0 - sector_weight - spy_weight),
    }
