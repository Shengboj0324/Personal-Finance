"""External comparison: CODMS ("cash-overlay dual momentum swing"), ported.

CODMS is another agent's implementation (branch
``cursor/codms-daily-swing-42ed``, ``algorithms/codms/``). It is reported next
to PRIMARY as a comparison. It is not a candidate for replacing PRIMARY and it
was not pre-registered here.

Rule, evaluated at every close (signals use closes through that close only):

* A name is eligible when its close is above its 200-day SMA and its 12-1
  momentum (close 21 sessions ago / close 252 sessions ago - 1) is positive.
* Up to ``top_k = 2`` names are held. A held name that turns ineligible is
  sold at once. A held, eligible name cannot be replaced for ``min_hold = 10``
  sessions after entry. After that, an outsider replaces it only if its
  momentum beats the incumbent's by more than ``mom_buffer = 0.02``.
* Equity budget = ``min(1, 0.16 / vol)``, with ``vol`` the 63-day realised
  volatility of SPY's close-to-close returns (annualised, ddof 1). The budget
  is updated only when the names change or it moves by at least ``0.10``.
* Each name gets ``min(budget / n_names, 0.5)``; the rest is cash.

The decisions run through our engine (fills at the next open, 2 bp per side,
weights drift between trades). :func:`reset_to_target_returns` reproduces
CODMS's own accounting, which resets the book to its target weights every
session and charges costs only when the target changes, so the effect of that
convention can be measured on the same decisions.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .. import config
from ..data import MarketData


@dataclass(frozen=True)
class CODMSRule:
    universe: tuple[str, ...] = config.UNIVERSE
    mom_lookback: int = 252
    mom_skip: int = 21
    sma_window: int = 200
    top_k: int = 2
    max_name_weight: float = 0.5
    vol_ticker: str = "SPY"
    vol_lookback: int = 63
    vol_target: float = 0.16
    vol_band: float = 0.10
    min_hold: int = 10
    mom_buffer: float = 0.02
    periods_per_year: int = config.PERIODS_PER_YEAR


CODMS = CODMSRule()


def choose_names(current: tuple[str, ...], entry_index: dict[str, int], t: int,
                 eligible_best_first: tuple[str, ...], score: dict[str, float],
                 top_k: int, min_hold: int, buffer: float) -> tuple[str, ...]:
    """Risk exit, then minimum hold, then the momentum buffer (as in CODMS)."""
    eligible = set(eligible_best_first)
    locked, unlocked = [], []
    for name in current:
        if name not in eligible:
            continue  # risk exit overrides the minimum hold
        (locked if t - entry_index.get(name, t) < min_hold else unlocked).append(name)
    chosen = sorted(locked, key=lambda n: score[n], reverse=True)[:top_k]
    incumbents = sorted(unlocked, key=lambda n: score[n], reverse=True)
    outsiders = [n for n in eligible_best_first if n not in chosen and n not in incumbents]
    while len(chosen) < top_k and (incumbents or outsiders):
        if not incumbents:
            chosen.append(outsiders.pop(0))
        elif not outsiders:
            chosen.append(incumbents.pop(0))
        elif score[outsiders[0]] > score[incumbents[0]] + buffer:
            chosen.append(outsiders.pop(0))
        else:
            chosen.append(incumbents.pop(0))
    return tuple(chosen)


def realized_vol(close: pd.Series, lookback: int, periods_per_year: int) -> pd.Series:
    r = close.pct_change(fill_method=None)
    return r.rolling(lookback, min_periods=lookback).std(ddof=1) * np.sqrt(periods_per_year)


def codms_targets(close: pd.DataFrame, rule: CODMSRule = CODMS) -> pd.DataFrame:
    """Decision-date target weights (rows = closes; NaN before the rule is ready)."""
    px = close[list(rule.universe)]
    mom = px.shift(rule.mom_skip) / px.shift(rule.mom_lookback) - 1.0
    sma = px.rolling(rule.sma_window, min_periods=rule.sma_window).mean()
    vol = realized_vol(close[rule.vol_ticker], rule.vol_lookback, rule.periods_per_year).to_numpy()
    ready = (mom.notna() & sma.notna() & px.notna()).all(axis=1).to_numpy()
    m, s, c = mom.to_numpy(), sma.to_numpy(), px.to_numpy()
    names = list(rule.universe)
    out = np.full(px.shape, np.nan)
    current: tuple[str, ...] = ()
    entry_index: dict[str, int] = {}
    budget: float | None = None
    started = False
    for t in range(len(px)):
        if not started and not ready[t]:
            continue
        started = True
        ok = np.isfinite(m[t]) & np.isfinite(s[t]) & np.isfinite(c[t])
        score = {n: float(m[t, j]) for j, n in enumerate(names)
                 if ok[j] and c[t, j] > s[t, j] and m[t, j] > 0}
        eligible = tuple(sorted(score, key=lambda n: score[n], reverse=True))
        chosen = choose_names(current, entry_index, t, eligible, score,
                              rule.top_k, rule.min_hold, rule.mom_buffer)
        v = vol[t]
        proposed = 1.0 if not np.isfinite(v) or v <= 0 else min(1.0, rule.vol_target / v)
        changed = set(chosen) != set(current)
        if budget is None or changed or abs(proposed - budget) >= rule.vol_band:
            budget = proposed
        row = np.zeros(len(names))
        if chosen and budget > 0:
            w = min(min(max(budget, 0.0), 1.0) / len(chosen), rule.max_name_weight)
            for n in chosen:
                row[names.index(n)] = w
        out[t] = row
        for n in set(chosen) - set(current):
            entry_index[n] = t
        for n in list(entry_index):
            if n not in chosen:
                entry_index.pop(n)
        current = chosen
    return pd.DataFrame(out, index=close.index, columns=names)


def reset_to_target_returns(md: MarketData, decisions: pd.DataFrame,
                            cost_per_side: float = config.COST_PER_SIDE,
                            charge_cash_leg: bool = True) -> pd.Series:
    """CODMS's own accounting, applied to ``decisions``.

    The book held overnight is the *previous target* (not the drifted book),
    it earns the open/close gap; the book is then set to the new target and
    earns the open-to-close move, with cash earning its whole close-to-close
    return on that leg. Cost = 2 x one-way turnover x ``cost_per_side`` where
    one-way turnover is half the summed absolute target change including the
    cash line (``charge_cash_leg``), and is zero when the target is unchanged.
    The drift between targets is never traded or charged.
    """
    tickers = list(decisions.columns)
    dec = decisions.reindex(md.index)
    o = md.open[tickers].to_numpy()
    c = md.close[tickers].to_numpy()
    cash = md.cash_return.reindex(md.index).fillna(0.0).to_numpy()
    d = dec.to_numpy()
    out, dates = [], []
    for t in range(1, len(md.index)):
        new = d[t - 1]
        if np.isnan(new).all():
            continue
        old = d[t - 2] if t >= 2 and not np.isnan(d[t - 2]).all() else np.zeros(len(tickers))
        gap = np.where(old != 0, o[t] / c[t - 1] - 1.0, 0.0)
        intra = np.where(new != 0, c[t] / o[t] - 1.0, 0.0)
        etf = np.abs(new - old).sum()
        cash_leg = abs(new.sum() - old.sum()) if charge_cash_leg else 0.0
        cost = 2.0 * (0.5 * (etf + cash_leg)) * cost_per_side
        r_gap = float(old @ gap)
        r_day = float(new @ intra) + (1.0 - new.sum()) * cash[t]
        out.append((1 + r_gap) * (1 - cost) * (1 + r_day) - 1.0)
        dates.append(md.index[t])
    return pd.Series(out, index=pd.DatetimeIndex(dates), name="CODMS_reset_accounting")


def comparison(md: MarketData, start, samples: int = config.BOOTSTRAP_SAMPLES) -> dict:
    """CODMS under our engine and matched-blend test, plus its accounting variants."""
    from ..engine import run_backtest
    from ..evaluate import compare_to_matched_blend
    from ..metrics import summarize

    dec = codms_targets(md.close)
    res = run_backtest(md, dec, "CODMS_ported", start=start)
    cmp_ = compare_to_matched_blend(md, res, samples=samples)
    daily = run_backtest(md, dec, "CODMS_daily_reset_charged", start=start, rebalance="daily")
    idx = res.returns.index
    reset = reset_to_target_returns(md, dec).reindex(idx)
    reset_nc = reset_to_target_returns(md, dec, charge_cash_leg=False).reindex(idx)

    def brief(s: dict) -> dict:
        return {k: s[k] for k in ("cagr", "volatility", "excess_sharpe", "max_drawdown") if k in s}

    return {
        "rule": {k: v for k, v in CODMS.__dict__.items() if k != "universe"} | {"universe": list(CODMS.universe)},
        "strategy": cmp_.strategy_stats,
        "matched_blend": cmp_.blend_stats,
        "verdict": cmp_.verdict,
        "bootstrap_vs_blend": cmp_.bootstrap,
        "accounting": {
            "engine_drift_trade_on_change": brief(cmp_.strategy_stats),
            "engine_daily_reset_charged": brief(summarize(daily.returns, md.cash_return, daily.equity_weight,
                                                          daily.traded, daily.costs)),
            "codms_reset_free_cash_leg_charged": brief(summarize(reset, md.cash_return)),
            "codms_reset_free_cash_leg_not_charged": brief(summarize(reset_nc, md.cash_return)),
        },
        "_returns": res.returns,
    }
