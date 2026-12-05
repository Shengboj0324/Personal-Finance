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


def extended_metrics(returns: pd.Series, cash: pd.Series, benchmark: pd.Series | None = None,
                     weights: pd.DataFrame | None = None, n_trials: int = 1) -> dict:
    """The dossier's full metrics panel (Section 8), beyond the required report fields."""
    from scipy import stats as sps
    from . import stats as st
    idx = returns.index
    r = returns.to_numpy()
    ex = r - cash.reindex(idx).fillna(0.0).to_numpy()
    downside = ex[ex < 0]
    dd_dev = float(np.sqrt(np.mean(np.minimum(ex, 0.0) ** 2)) * np.sqrt(PPY))
    wealth = np.cumprod(1 + r)
    peak = np.maximum.accumulate(np.concatenate([[1.0], wealth]))[1:]
    under = wealth < peak
    longest = cur = 0
    for u in under:
        cur = cur + 1 if u else 0
        longest = max(longest, cur)
    wins, losses = r[r > 0], r[r < 0]
    out = {
        "downside_deviation": dd_dev,
        "sortino": float(np.mean(ex) * PPY / dd_dev) if dd_dev > 0 else float("nan"),
        "calmar": float(cagr(r) / abs(max_drawdown(r))) if max_drawdown(r) < 0 else float("nan"),
        "longest_underwater_days": int(longest),
        "skew": float(sps.skew(r)), "excess_kurtosis": float(sps.kurtosis(r)),
        "hit_rate": float(len(wins) / max(len(wins) + len(losses), 1)),
        "payoff_ratio": float(wins.mean() / -losses.mean()) if len(wins) and len(losses) else float("nan"),
        "expectancy_per_day": float(r.mean()),
        "lo_adjusted_sharpe": st.lo_adjusted_sharpe(ex, q=PPY, max_lag=10),
        "sharpe_se_iid": st.sharpe_se_iid(float(np.mean(ex) / np.std(ex, ddof=1) * np.sqrt(PPY)), len(r) / PPY),
        "psr_vs_zero": st.probabilistic_sharpe(ex, 0.0),
        "deflated_sharpe": st.deflated_sharpe(ex, n_trials)["dsr"],
        "n_trials_for_dsr": n_trials,
    }
    if benchmark is not None:
        b = benchmark.reindex(idx).fillna(0.0).to_numpy()
        cov = np.cov(r, b)
        out["beta_to_benchmark"] = float(cov[0, 1] / cov[1, 1]) if cov[1, 1] > 0 else float("nan")
        active = r - b
        out["tracking_error"] = float(active.std(ddof=1) * np.sqrt(PPY))
        out["information_ratio"] = float(active.mean() / active.std(ddof=1) * np.sqrt(PPY)) if active.std() > 0 else float("nan")
    if weights is not None:
        w = weights.drop(columns=[c for c in weights.columns if c == "CASH"]).reindex(idx).fillna(0.0)
        tot = w.sum(axis=1).replace(0, np.nan)
        hhi = ((w.div(tot, axis=0)) ** 2).sum(axis=1)
        out["avg_concentration_hhi"] = float(hhi.mean())
        out["avg_names_held"] = float((w > 1e-9).sum(axis=1).mean())
    return out


def win_rate_expectancy(win_rate: float, avg_win: float, avg_loss: float) -> float:
    """Expected P&L per trade; shows why a high win rate alone means nothing."""
    return win_rate * avg_win - (1 - win_rate) * avg_loss
