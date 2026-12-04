"""Matched-blend comparison and the pre-registered success test."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from . import config
from .bootstrap import paired_gap
from .data import MarketData
from .engine import BacktestResult, run_backtest
from .metrics import summarize
from .signals import constant_targets


@dataclass
class Comparison:
    strategy: BacktestResult
    blend: BacktestResult
    strategy_stats: dict
    blend_stats: dict
    bootstrap: dict
    verdict: dict


def stats(res: BacktestResult, md: MarketData) -> dict:
    return summarize(res.returns, md.cash_return, res.equity_weight, res.traded, res.costs)


def matched_blend(md: MarketData, equity_weight: float, start, end=None,
                  name: str | None = None) -> BacktestResult:
    """SPY/cash at a constant equity weight, rebalanced monthly at the open, same costs.

    The blend's first execution is on the same day as the strategy's, so both
    cover exactly the same dates.
    """
    w = float(min(equity_weight, 1.0))
    # decided the day before ``start`` so that the first fill lands on ``start``
    idx = md.index
    pos = idx.get_loc(pd.Timestamp(start))
    decide_from = idx[max(pos - 1, 0)]
    dec = constant_targets(idx, {config.BENCHMARK: w}, start=decide_from)
    # The 50% single-name cap applies to the strategy's book. The blend is the
    # comparison asset mix, not a book to trade, so its SPY weight is not capped.
    return run_backtest(md, dec, name or f"blend_SPY_{w:.2f}", rebalance="monthly",
                        start=start, end=end, max_weight=1.0)


def buy_and_hold(md: MarketData, ticker: str, start, end=None) -> BacktestResult:
    return matched_blend(md, 1.0, start, end, name=f"buy_hold_{ticker}")


def verdict(strategy_stats: dict, blend_stats: dict) -> dict:
    dd_ok = strategy_stats["max_drawdown"] > blend_stats["max_drawdown"]
    gap = strategy_stats["excess_sharpe"] - blend_stats["excess_sharpe"]
    sh_ok = gap >= -config.TARGET_MAX_SHARPE_SHORTFALL
    return {
        "shallower_max_drawdown": bool(dd_ok),
        "max_drawdown_gap": strategy_stats["max_drawdown"] - blend_stats["max_drawdown"],
        "sharpe_gap": gap,
        "sharpe_within_0.20": bool(sh_ok),
        "meets_preregistered_target": bool(dd_ok and sh_ok),
    }


def compare_to_matched_blend(md: MarketData, res: BacktestResult, end=None,
                             bootstrap: bool = True, samples: int = config.BOOTSTRAP_SAMPLES) -> Comparison:
    start = res.returns.index[0]
    s_stats = stats(res, md)
    blend = matched_blend(md, s_stats["avg_equity_weight"], start, end)
    blend = _align(blend, res.returns.index)
    b_stats = stats(blend, md)
    boot = {}
    if bootstrap:
        cash = md.cash_return.reindex(res.returns.index).fillna(0.0)
        boot = paired_gap(res.returns.to_numpy(), blend.returns.to_numpy(), cash.to_numpy(), samples=samples)
    return Comparison(res, blend, s_stats, b_stats, boot, verdict(s_stats, b_stats))


def _align(res: BacktestResult, index: pd.DatetimeIndex) -> BacktestResult:
    if not res.returns.index.equals(index):
        raise ValueError(f"{res.name} does not cover the same dates as the strategy")
    return res


def compare_pair(md: MarketData, a: BacktestResult, b: BacktestResult,
                 samples: int = config.BOOTSTRAP_SAMPLES) -> dict:
    """Bootstrap Sharpe/drawdown gap of ``a`` versus ``b`` on their common dates."""
    common = a.returns.index.intersection(b.returns.index)
    cash = md.cash_return.reindex(common).fillna(0.0)
    return paired_gap(a.returns.reindex(common).to_numpy(), b.returns.reindex(common).to_numpy(),
                      cash.to_numpy(), samples=samples)


def subperiods(res: BacktestResult, blend: BacktestResult, md: MarketData,
               bounds=(("2000-01-01", "2009-12-31"), ("2010-01-01", "2019-12-31"),
                       ("2020-01-01", "2100-01-01"))) -> list[dict]:
    rows = []
    for lo, hi in bounds:
        sel = (res.returns.index >= lo) & (res.returns.index <= hi)
        if sel.sum() < 60:
            continue
        r = res.returns[sel]
        b = blend.returns.reindex(r.index)
        rs = summarize(r, md.cash_return, res.equity_weight)
        bs = summarize(b, md.cash_return)
        rows.append({"period": f"{r.index[0].date()} to {r.index[-1].date()}",
                     "strategy": rs, "blend": bs})
    return rows
