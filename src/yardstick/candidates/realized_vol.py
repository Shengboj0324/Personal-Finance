"""Candidate 1: next-day realised-volatility forecasting and a volatility overlay.

Task: forecast tomorrow's daily variance of SPY from data through today's
close. There is no intraday data, so "realised" variance is the range-based
Garman-Klass open-to-close estimator plus the squared overnight log return.

Forecasters, all walk-forward (fit only on targets already observed):
  * ``naive``  - tomorrow = today
  * ``ewma``   - RiskMetrics, lambda = 0.94
  * ``har``    - HAR-RV (Corsi 2009) in logs: daily, weekly (5d) and monthly
                 (22d) averages; OLS refit every ``HAR_REFIT_EVERY`` days on an
                 expanding window after ``HAR_MIN_TRAIN`` days.

Overlay: PRIMARY's equity sleeve is scaled by
``min(1, VOL_TARGET_ANNUAL / forecast_annual_vol)``, rounded down to a 0.1 grid
so targets change rarely. SPY's forecast stands in for the sleeve's volatility.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .. import config
from ..data import MarketData

EWMA_LAMBDA = 0.94


def realized_variance(md: MarketData, ticker: str = config.BENCHMARK) -> pd.Series:
    o, h, l, c = (np.log(x[ticker]) for x in (md.open, md.high, md.low, md.close))
    gk = 0.5 * (h - l) ** 2 - (2 * np.log(2) - 1) * (c - o) ** 2
    overnight = (o - c.shift(1)) ** 2
    rv = (gk.clip(lower=0) + overnight).rename("rv")
    return rv.where(rv > 0)


def _har_design(rv: pd.Series) -> pd.DataFrame:
    lr = np.log(rv)
    return pd.DataFrame({
        "const": 1.0,
        "d": lr,
        "w": np.log(rv.rolling(5).mean()),
        "m": np.log(rv.rolling(22).mean()),
    })


def forecast_har(rv: pd.Series, min_train: int = config.HAR_MIN_TRAIN,
                 refit_every: int = config.HAR_REFIT_EVERY) -> pd.Series:
    """Forecast made at close t of rv[t+1]; indexed by t."""
    X = _har_design(rv)
    y_next = np.log(rv).shift(-1)
    n = len(rv)
    fc = np.full(n, np.nan)
    beta = None
    sigma2 = 0.0
    valid_x = X.notna().all(axis=1).to_numpy()
    Xa = X.to_numpy()
    ya = y_next.to_numpy()
    for t in range(n):
        if t >= min_train and (beta is None or (t - min_train) % refit_every == 0):
            # rows s whose target y[s] = log rv[s+1] is known at t, i.e. s+1 <= t
            s_idx = np.arange(t)
            ok = valid_x[s_idx] & np.isfinite(ya[s_idx])
            if ok.sum() > 100:
                A, b = Xa[s_idx[ok]], ya[s_idx[ok]]
                beta, *_ = np.linalg.lstsq(A, b, rcond=None)
                resid = b - A @ beta
                sigma2 = float(np.var(resid, ddof=A.shape[1]))
        if beta is not None and valid_x[t]:
            fc[t] = np.exp(Xa[t] @ beta + 0.5 * sigma2)
    return pd.Series(fc, index=rv.index, name="har")


def forecast_naive(rv: pd.Series) -> pd.Series:
    return rv.rename("naive")


def forecast_ewma(md: MarketData, ticker: str = config.BENCHMARK, lam: float = EWMA_LAMBDA) -> pd.Series:
    r = np.log(md.close[ticker]).diff()
    var = (r ** 2).ewm(alpha=1 - lam, adjust=False).mean()
    return var.rename("ewma")


def evaluate_forecasts(rv: pd.Series, forecasts: dict[str, pd.Series], start=None) -> pd.DataFrame:
    """Out-of-sample losses against rv[t+1] on dates where every forecast exists."""
    target = rv.shift(-1)
    df = pd.DataFrame({k: v for k, v in forecasts.items()})
    df["target"] = target
    df = df.dropna()
    if start is not None:
        df = df[df.index >= pd.Timestamp(start)]
    rows = {}
    for k in forecasts:
        f, y = df[k], df["target"]
        qlike = (y / f - np.log(y / f) - 1).mean()
        mse = ((np.sqrt(y) - np.sqrt(f)) ** 2).mean() * config.PERIODS_PER_YEAR
        mz = np.polyfit(f, y, 1)
        rows[k] = {"qlike": float(qlike), "mse_vol_annualised": float(mse),
                   "mz_slope": float(mz[0]), "mz_intercept": float(mz[1])}
    out = pd.DataFrame(rows).T
    out.attrs["n"] = len(df)
    out.attrs["start"] = str(df.index[0].date())
    out.attrs["end"] = str(df.index[-1].date())
    return out


def vol_overlay_targets(primary: pd.DataFrame, forecast_var: pd.Series,
                        target_annual: float = config.VOL_TARGET_ANNUAL,
                        step: float = config.VOL_SCALE_STEP) -> pd.DataFrame:
    """Scale PRIMARY's decided weights by the volatility forecast made at the same close."""
    ann = np.sqrt(forecast_var.reindex(primary.index) * config.PERIODS_PER_YEAR)
    scale = (target_annual / ann).clip(upper=1.0)
    scale = np.floor(scale / step + 1e-9) * step
    out = primary.mul(scale, axis=0)
    out[scale.isna() & primary.notna().any(axis=1)] = np.nan  # not ready until the forecast exists
    return out


def forecast_har_last(rv: pd.Series, min_train: int = config.HAR_MIN_TRAIN,
                      refit_every: int = config.HAR_REFIT_EVERY) -> float:
    """``forecast_har(rv).iloc[-1]`` without computing the whole history (for daily paper trading)."""
    n = len(rv)
    t = n - 1
    if t < min_train:
        return float("nan")
    refit_t = min_train + ((t - min_train) // refit_every) * refit_every
    X = _har_design(rv)
    Xa = X.to_numpy()
    ya = np.log(rv).shift(-1).to_numpy()
    valid_x = X.notna().all(axis=1).to_numpy()
    s_idx = np.arange(refit_t)
    ok = valid_x[s_idx] & np.isfinite(ya[s_idx])
    if ok.sum() <= 100 or not valid_x[t]:
        return float("nan")
    A, b = Xa[s_idx[ok]], ya[s_idx[ok]]
    beta, *_ = np.linalg.lstsq(A, b, rcond=None)
    sigma2 = float(np.var(b - A @ beta, ddof=A.shape[1]))
    return float(np.exp(Xa[t] @ beta + 0.5 * sigma2))


# ---------------------------------------------------------------------------
# GARCH(1,1) baseline (dossier: "GARCH(1,1) and HAR-RV are the baselines to beat")
# ---------------------------------------------------------------------------
def _garch_filter(eps: np.ndarray, omega: float, alpha: float, beta: float) -> np.ndarray:
    """sigma2[t] = variance of eps[t] given information through t-1; sigma2[0] = sample variance."""
    s2 = np.empty(len(eps))
    s2[0] = eps.var()
    for t in range(1, len(eps)):
        s2[t] = omega + alpha * eps[t - 1] ** 2 + beta * s2[t - 1]
    return s2


def fit_garch(returns: np.ndarray) -> dict:
    """Gaussian quasi-MLE of a constant-mean GARCH(1,1) (returns in decimals)."""
    from scipy.optimize import minimize
    r = np.asarray(returns, float)
    mu0, v = r.mean(), r.var()

    def nll(p):
        mu, omega, alpha, beta = p
        if omega <= 0 or alpha < 0 or beta < 0 or alpha + beta >= 0.9999:
            return 1e10
        eps = r - mu
        s2 = _garch_filter(eps, omega, alpha, beta)
        return 0.5 * np.sum(np.log(2 * np.pi * s2) + eps ** 2 / s2)

    x0 = [mu0, v * 0.05, 0.08, 0.90]
    res = minimize(nll, x0, method="Nelder-Mead", options={"maxiter": 4000, "xatol": 1e-10, "fatol": 1e-8})
    mu, omega, alpha, beta = res.x
    return {"mu": float(mu), "omega": float(omega), "alpha": float(alpha), "beta": float(beta),
            "loglik": float(-res.fun), "converged": bool(res.success)}


def forecast_garch(md: MarketData, ticker: str = config.BENCHMARK, min_train: int = config.HAR_MIN_TRAIN,
                   refit_every: int = 252) -> pd.Series:
    """Walk-forward one-day-ahead variance of close-to-close log returns; indexed by forecast date t."""
    r = np.log(md.close[ticker]).diff()
    valid = r.dropna()
    vals = valid.to_numpy()
    n = len(vals)
    fc = np.full(n, np.nan)
    params, s2_t = None, None
    for t in range(min_train, n):
        if params is None or (t - min_train) % refit_every == 0:
            params = fit_garch(vals[:t + 1])           # uses returns through t only
            eps = vals[: t + 1] - params["mu"]
            s2_t = _garch_filter(eps, params["omega"], params["alpha"], params["beta"])[t]
        else:                                          # advance the filter one day with fixed parameters
            e_prev = vals[t - 1] - params["mu"]
            s2_t = params["omega"] + params["alpha"] * e_prev ** 2 + params["beta"] * s2_t
        e_t = vals[t] - params["mu"]
        fc[t] = params["omega"] + params["alpha"] * e_t ** 2 + params["beta"] * s2_t
    return pd.Series(fc, index=valid.index, name="garch").reindex(md.index)
