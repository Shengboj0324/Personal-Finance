"""Candidate 3: Ledoit-Wolf covariance shrinkage.

Estimator: Ledoit & Wolf (2004), shrinkage of the sample covariance towards a
scaled identity, with the analytic optimal intensity.

Uses:
  * ``shrinkage_minvar_targets`` - keep PRIMARY's selection and equity sleeve,
    but split the sleeve by long-only minimum variance on the shrunk covariance
    of the selected names (cap 50%). Weights are recomputed only when the
    selection changes or on the first trading day of a month.
  * ``covariance_oos_test`` - the measurable question shrinkage answers: does
    a minimum-variance portfolio built from the shrunk matrix have lower
    *realised* volatility over the next month than one built from the sample
    matrix? Reported for short and long estimation windows.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from .. import config


def ledoit_wolf(returns: np.ndarray) -> tuple[np.ndarray, float]:
    """Return (shrunk covariance, intensity delta in [0, 1])."""
    X = np.asarray(returns, float)
    T, N = X.shape
    X = X - X.mean(axis=0)
    S = X.T @ X / T
    mu = np.trace(S) / N
    F = mu * np.eye(N)
    d2 = np.sum((S - F) ** 2) / N
    b2_bar = sum(np.sum((np.outer(x, x) - S) ** 2) for x in X) / N / T ** 2
    b2 = min(b2_bar, d2)
    delta = 0.0 if d2 == 0 else b2 / d2
    return delta * F + (1 - delta) * S, float(delta)


def sample_cov(returns: np.ndarray) -> np.ndarray:
    return np.cov(np.asarray(returns, float), rowvar=False, ddof=1)


def min_variance(cov: np.ndarray, total: float = 1.0, cap: float = config.MAX_WEIGHT) -> np.ndarray:
    """Long-only minimum variance with weights in [0, cap] summing to ``total``."""
    n = cov.shape[0]
    cap = max(cap, total / n)  # feasibility
    x0 = np.full(n, total / n)
    res = minimize(lambda w: w @ cov @ w, x0, jac=lambda w: 2 * cov @ w, method="SLSQP",
                   bounds=[(0.0, cap)] * n,
                   constraints=[{"type": "eq", "fun": lambda w: w.sum() - total}],
                   options={"ftol": 1e-12, "maxiter": 200})
    w = np.clip(res.x if res.success else x0, 0.0, cap)
    return w * (total / w.sum())


def shrinkage_minvar_targets(primary: pd.DataFrame, close: pd.DataFrame,
                             window: int = config.SHRINK_WINDOW) -> pd.DataFrame:
    rets = close[primary.columns].pct_change()
    out = pd.DataFrame(np.nan, index=primary.index, columns=primary.columns)
    months = primary.index.to_period("M")
    prev_sel: tuple | None = None
    prev_row = None
    deltas = {}
    for i, d in enumerate(primary.index):
        row = primary.iloc[i]
        if row.isna().all():
            continue
        sel = tuple(row.index[row > 0])
        month_start = i == 0 or months[i] != months[i - 1]
        if prev_row is not None and sel == prev_sel and not month_start:
            out.iloc[i] = prev_row
            continue
        new = pd.Series(0.0, index=primary.columns)
        if sel:
            sleeve = float(row.sum())
            hist = rets[list(sel)].iloc[max(0, i - window + 1): i + 1].dropna()
            if len(sel) == 1 or len(hist) < 60:
                new[list(sel)] = sleeve / len(sel)
            else:
                cov, delta = ledoit_wolf(hist.to_numpy())
                deltas[d] = delta
                new[list(sel)] = min_variance(cov, total=sleeve, cap=config.MAX_WEIGHT)
        out.iloc[i] = new.to_numpy()
        prev_sel, prev_row = sel, new.to_numpy()
    out.attrs["shrinkage_intensity"] = pd.Series(deltas, dtype=float)
    return out


def covariance_oos_test(close: pd.DataFrame, windows=(60, 252), horizon: int = 21,
                        start=None) -> pd.DataFrame:
    """Realised next-month volatility of min-variance portfolios: sample vs shrunk covariance."""
    rets = close.pct_change().dropna()
    if start is not None:
        rets = rets[rets.index >= pd.Timestamp(start) - pd.Timedelta(days=500)]
    rows = []
    for win in windows:
        realised = {"sample": [], "ledoit_wolf": [], "equal_weight": []}
        deltas = []
        for t in range(win, len(rets) - horizon, horizon):
            hist = rets.iloc[t - win: t].to_numpy()
            fut = rets.iloc[t: t + horizon].to_numpy()
            if start is not None and rets.index[t] < pd.Timestamp(start):
                continue
            lw, delta = ledoit_wolf(hist)
            deltas.append(delta)
            for name, w in (("sample", min_variance(sample_cov(hist), cap=1.0)),
                            ("ledoit_wolf", min_variance(lw, cap=1.0)),
                            ("equal_weight", np.full(hist.shape[1], 1 / hist.shape[1]))):
                realised[name].append(np.std(fut @ w, ddof=1) * np.sqrt(config.PERIODS_PER_YEAR))
        row = {"window": win, "rebalances": len(realised["sample"]), "mean_intensity": float(np.mean(deltas))}
        for k, v in realised.items():
            row[f"realised_vol_{k}"] = float(np.mean(v))
        a, b = np.array(realised["ledoit_wolf"]), np.array(realised["sample"])
        row["share_months_lw_lower"] = float(np.mean(a < b))
        rows.append(row)
    return pd.DataFrame(rows)
