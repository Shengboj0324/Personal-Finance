"""Daily decision loop for the cash-overlay dual-momentum swing.

Signal at the close of t, trade at the open of t+1. The overnight gap is
earned by the book that was already on. Costs are charged on the shares
that actually change.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

import numpy as np

from algorithms.codms.portfolio import (
    CASH,
    account_day,
    choose_names,
    one_way_turnover,
    target_weights,
    update_budget,
)
from algorithms.codms.signals import equity_budget, momentum, realized_vol, simple_moving_average
from algorithms.codms.spec import Spec


@dataclass
class Panel:
    """Adjusted opens and closes. Column order matches ``tickers``.

    ``cash_close`` is a total-return index for the cash sleeve, length T.
    Dates are aligned to every column. Leading NaNs are allowed; a name is
    simply ineligible until its history is long enough.
    """

    dates: list[date]
    tickers: tuple[str, ...]
    open: np.ndarray
    close: np.ndarray
    cash_close: np.ndarray

    def __post_init__(self) -> None:
        t_count = len(self.dates)
        n = len(self.tickers)
        if self.open.shape != (t_count, n) or self.close.shape != (t_count, n):
            raise ValueError("open and close must be shaped (T, N)")
        if self.cash_close.shape != (t_count,):
            raise ValueError("cash_close must be length T")
        if len(set(self.tickers)) != n:
            raise ValueError("tickers must be unique")


@dataclass
class RunResult:
    dates: list[date]
    returns: np.ndarray
    cash_returns: np.ndarray
    spy_returns: np.ndarray
    equity_weight: np.ndarray
    turnover: np.ndarray
    costs: np.ndarray
    weights: list[dict[str, float]]
    held: list[tuple[str, ...]]
    spec: Spec
    notes: dict[str, float] = field(default_factory=dict)


def run(panel: Panel, spec: Spec) -> RunResult:
    """Walk the panel once. Does not refit, search, or drop a bad subperiod."""

    if spec.vol_ticker not in panel.tickers:
        raise ValueError(f"{spec.vol_ticker} is required for the volatility scale")
    close = panel.close
    open_ = panel.open
    t_count, n = close.shape
    tickers = panel.tickers
    mom = momentum(close, spec)
    sma = simple_moving_average(close, spec.sma_window)
    spy_col = tickers.index(spec.vol_ticker)
    vol = realized_vol(close[:, spy_col], spec.vol_lookback, spec.periods_per_year)

    rng = np.random.default_rng(spec.placebo_seed) if spec.placebo else None
    warmup = max(spec.mom_lookback, spec.sma_window)
    decisions: list[dict[str, float] | None] = [None] * t_count
    held_at: list[tuple[str, ...]] = [tuple() for _ in range(t_count)]

    current: tuple[str, ...] = tuple()
    entry_index: dict[str, int] = {}
    budget_state: float | None = None

    month_ends = _month_end_flags(panel.dates)

    for t in range(warmup, t_count):
        if spec.decision_calendar != "daily" and not month_ends[t]:
            if decisions[t - 1] is not None:
                decisions[t] = dict(decisions[t - 1])
                held_at[t] = held_at[t - 1]
            continue

        real_mom = mom[t]
        trend = close[t] > sma[t]
        finite = np.isfinite(real_mom) & np.isfinite(sma[t]) & np.isfinite(close[t])
        rank_mom = real_mom
        if rng is not None:
            rank_mom = real_mom.copy()
            known = np.isfinite(real_mom)
            rank_mom[known] = rng.permutation(real_mom[known])

        eligible: list[str] = []
        score: dict[str, float] = {}
        for j, name in enumerate(tickers):
            if not (finite[j] and trend[j] and real_mom[j] > 0):
                continue
            eligible.append(name)
            value = float(rank_mom[j])
            score[name] = value if spec.rank_side == "top" else -value
        eligible.sort(key=lambda name: score[name], reverse=True)

        chosen = choose_names(
            current,
            entry_index,
            t,
            tuple(eligible),
            score,
            top_k=spec.top_k,
            min_hold=spec.min_hold,
            buffer=spec.mom_buffer,
        )
        proposed = equity_budget(float(vol[t]), spec)
        names_changed = set(chosen) != set(current)
        budget_state = update_budget(budget_state, proposed, spec.vol_band, names_changed)
        weights = target_weights(chosen, budget_state, spec.max_name_weight)
        decisions[t] = weights
        held_at[t] = chosen

        new_entries = set(chosen) - set(current)
        for name in new_entries:
            entry_index[name] = t
        for name in list(entry_index):
            if name not in chosen:
                entry_index.pop(name, None)
        current = chosen

    return _account(panel, decisions, held_at, spec)


def _account(
    panel: Panel,
    decisions: list[dict[str, float] | None],
    held_at: list[tuple[str, ...]],
    spec: Spec,
) -> RunResult:
    t_count = len(panel.dates)
    dates: list[date] = []
    returns: list[float] = []
    cash_returns: list[float] = []
    spy_returns: list[float] = []
    equity_weight: list[float] = []
    turnover: list[float] = []
    costs: list[float] = []
    weights: list[dict[str, float]] = []
    held: list[tuple[str, ...]] = []
    spy_col = panel.tickers.index(spec.vol_ticker)
    cash_only = {CASH: 1.0}

    for t in range(1, t_count):
        new = decisions[t - 1]
        if new is None:
            continue
        overnight = decisions[t - 2] if t >= 2 and decisions[t - 2] is not None else cash_only
        gap, intra = _split_session(panel, t)
        day_return, cost = account_day(gap, intra, overnight, new, spec.cost_per_side)
        traded = one_way_turnover(overnight, new)
        dates.append(panel.dates[t])
        returns.append(day_return)
        cash_returns.append(_close_to_close(panel.cash_close, t))
        spy_returns.append(_asset_close_to_close(panel.close[:, spy_col], t))
        equity_weight.append(1.0 - new.get(CASH, 0.0))
        turnover.append(traded)
        costs.append(cost)
        weights.append(dict(new))
        held.append(held_at[t - 1])

    return RunResult(
        dates=dates,
        returns=np.asarray(returns, dtype=float),
        cash_returns=np.asarray(cash_returns, dtype=float),
        spy_returns=np.asarray(spy_returns, dtype=float),
        equity_weight=np.asarray(equity_weight, dtype=float),
        turnover=np.asarray(turnover, dtype=float),
        costs=np.asarray(costs, dtype=float),
        weights=weights,
        held=held,
        spec=spec,
    )


def _split_session(panel: Panel, t: int) -> tuple[dict[str, float], dict[str, float]]:
    gap: dict[str, float] = {}
    intra: dict[str, float] = {}
    for j, name in enumerate(panel.tickers):
        prev_close = panel.close[t - 1, j]
        today_open = panel.open[t, j]
        today_close = panel.close[t, j]
        gap[name] = _ratio(today_open, prev_close)
        intra[name] = _ratio(today_close, today_open)
    # Cash does not gap with equities. Accrual is earned by whoever holds
    # cash from the prior close to today's close, on the open-to-close leg.
    gap[CASH] = 0.0
    intra[CASH] = _ratio(panel.cash_close[t], panel.cash_close[t - 1])
    return gap, intra


def _ratio(numer: float, denom: float) -> float:
    if not np.isfinite(numer) or not np.isfinite(denom) or denom == 0:
        return float("nan")
    return float(numer / denom - 1.0)


def _close_to_close(series: np.ndarray, t: int) -> float:
    return _ratio(series[t], series[t - 1])


def _asset_close_to_close(series: np.ndarray, t: int) -> float:
    return _ratio(series[t], series[t - 1])


def _month_end_flags(dates: list[date]) -> list[bool]:
    flags = [False] * len(dates)
    for i, day in enumerate(dates):
        if i + 1 == len(dates) or dates[i + 1].month != day.month:
            flags[i] = True
    return flags
