"""Performance statistics. All inputs are daily simple returns on one calendar."""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import config

PPY = config.PERIODS_PER_YEAR


def cagr(r: np.ndarray) -> float:
    r = np.asarray(r, float)
    if len(r) == 0:
        return float("nan")
    growth = np.prod(1.0 + r)
    return float(growth ** (PPY / len(r)) - 1.0)


def ann_vol(r: np.ndarray) -> float:
    return float(np.std(np.asarray(r, float), ddof=1) * np.sqrt(PPY))


def excess_sharpe(r: np.ndarray, cash: np.ndarray) -> float:
    """Annualised mean / std of daily returns in excess of cash."""
    ex = np.asarray(r, float) - np.asarray(cash, float)
    sd = np.std(ex, ddof=1)
    return float(np.mean(ex) / sd * np.sqrt(PPY)) if sd > 0 else float("nan")


def max_drawdown(r: np.ndarray) -> float:
    """Most negative peak-to-trough decline of the wealth path (e.g. -0.35)."""
    wealth = np.cumprod(1.0 + np.asarray(r, float))
    peak = np.maximum.accumulate(np.concatenate(([1.0], wealth)))[1:]
    return float(np.min(wealth / peak - 1.0))


def drawdown_episode(r: pd.Series) -> dict:
    wealth = (1.0 + r).cumprod()
    peak = wealth.cummax().clip(lower=1.0)
    dd = wealth / peak - 1.0
    trough = dd.idxmin()
    prior = wealth.loc[:trough]
    peak_date = prior.idxmax() if prior.max() >= 1.0 else r.index[0]
    rec = wealth.loc[trough:]
    recovered = rec[rec >= wealth.loc[peak_date]]
    return {"peak": str(pd.Timestamp(peak_date).date()), "trough": str(pd.Timestamp(trough).date()),
            "recovered": str(recovered.index[0].date()) if len(recovered) else None}


def summarize(returns: pd.Series, cash: pd.Series, equity_weight: pd.Series | None = None,
              traded: pd.Series | None = None, costs: pd.Series | None = None) -> dict:
    """The required report fields for one return stream."""
    idx = returns.index
    r = returns.to_numpy()
    c = cash.reindex(idx).fillna(0.0).to_numpy()
    years = len(r) / PPY
    out = {
        "start": str(idx[0].date()),
        "end": str(idx[-1].date()),
        "years": round(years, 2),
        "cagr": cagr(r),
        "volatility": ann_vol(r),
        "excess_sharpe": excess_sharpe(r, c),
        "max_drawdown": max_drawdown(r),
        "drawdown_episode": drawdown_episode(returns),
    }
    if equity_weight is not None:
        out["avg_equity_weight"] = float(equity_weight.reindex(idx).mean())
    if traded is not None:
        tr = traded.reindex(idx).fillna(0.0)
        # one-way turnover = half of (buys + sells) per year
        out["turnover_one_way_per_year"] = float(tr.sum() / 2.0 / years)
        out["trades_per_year"] = float((tr > 0).sum() / years)
    if costs is not None:
        out["cost_drag_per_year"] = float(costs.reindex(idx).fillna(0.0).sum() / years)
    return out
