"""Statistical inference for strategy evaluation (dossier Section 8).

Everything here is a plain function of return arrays so it can be checked
against hand calculations and established libraries.

Contents
--------
* Sharpe inference: IID standard error (Lo 2002), autocorrelation-adjusted
  annualisation (Lo 2002), confidence intervals, years needed for power.
* Probabilistic and deflated Sharpe ratios, expected maximum Sharpe among N
  trials, minimum track-record length and minimum backtest length
  (Bailey & Lopez de Prado 2012, 2014; Bailey et al. 2014).
* Probability of backtest overfitting by combinatorially symmetric
  cross-validation (Bailey, Borwein, Lopez de Prado & Zhu 2017).
* Multiple-testing corrections: Bonferroni, Sidak, Holm, Benjamini-Hochberg,
  Benjamini-Yekutieli, and the Harvey-Liu Sharpe haircut.
* Bootstrap tests of the best of many strategies against a benchmark: White's
  Reality Check, Hansen's SPA (consistent version) and Romano-Wolf stepdown.
* HAC (Newey-West) t-statistics and the effective sample size of overlapping labels.
"""

from __future__ import annotations

import math
from itertools import combinations

import numpy as np
from scipy import stats as sps

from .bootstrap import stationary_indices

EULER_GAMMA = 0.5772156649015329


# ---------------------------------------------------------------------------
# Sharpe ratio inference
# ---------------------------------------------------------------------------
def sharpe_se_iid(sr_annual: float, years: float) -> float:
    """Standard error of an annualised Sharpe estimate under IID returns: sqrt((1 + SR^2/2) / T)."""
    return math.sqrt((1.0 + sr_annual ** 2 / 2.0) / years)


def sharpe_ci(sr_annual: float, years: float, level: float = 0.95) -> tuple[float, float]:
    z = sps.norm.ppf(0.5 + level / 2.0)
    se = sharpe_se_iid(sr_annual, years)
    return sr_annual - z * se, sr_annual + z * se


def years_for_significance(sr_annual: float, z_alpha: float = 1.96, power: float | None = None,
                           include_sr_term: bool = True) -> float:
    """Calendar years for a true Sharpe to reach ``z_alpha`` (at 50% power) or the given power."""
    z_beta = 0.0 if power is None else sps.norm.ppf(power)
    var_factor = 1.0 + sr_annual ** 2 / 2.0 if include_sr_term else 1.0
    return (z_alpha + z_beta) ** 2 * var_factor / sr_annual ** 2


def lo_annualisation_factor(x: np.ndarray, q: int, max_lag: int | None = None) -> float:
    """Lo (2002) eta(q) = q / sqrt(q + 2 sum_{k=1}^{q-1} (q-k) rho_k).

    Autocorrelations beyond ``max_lag`` are set to zero (estimating hundreds
    of lags from daily data is noise). With IID returns this equals sqrt(q).
    """
    x = np.asarray(x, float)
    x = x - x.mean()
    max_lag = q - 1 if max_lag is None else min(max_lag, q - 1)
    denom = float(np.dot(x, x))
    acc = 0.0
    for k in range(1, max_lag + 1):
        rho = float(np.dot(x[k:], x[:-k])) / denom
        acc += (q - k) * rho
    inner = q + 2.0 * acc
    return q / math.sqrt(inner) if inner > 0 else float("nan")


def lo_adjusted_sharpe(excess: np.ndarray, q: int = 252, max_lag: int = 10) -> float:
    """Per-period Sharpe annualised with Lo's autocorrelation-corrected factor."""
    ex = np.asarray(excess, float)
    sr = ex.mean() / ex.std(ddof=1)
    return float(sr * lo_annualisation_factor(ex, q, max_lag))


def _moments(x: np.ndarray) -> tuple[float, float, float]:
    x = np.asarray(x, float)
    sr = x.mean() / x.std(ddof=1)
    skew = float(sps.skew(x))
    kurt = float(sps.kurtosis(x, fisher=False))  # non-excess kurtosis (normal = 3)
    return float(sr), skew, kurt


def probabilistic_sharpe(x: np.ndarray, sr_benchmark: float = 0.0) -> float:
    """PSR: probability that the true per-period Sharpe exceeds ``sr_benchmark`` (per period).

    Bailey & Lopez de Prado (2012): Z = (SR - SR*) sqrt(T-1) / sqrt(1 - g3 SR + (g4-1)/4 SR^2).
    """
    x = np.asarray(x, float)
    sr, g3, g4 = _moments(x)
    t = len(x)
    denom = math.sqrt(max(1.0 - g3 * sr + (g4 - 1.0) / 4.0 * sr ** 2, 1e-12))
    return float(sps.norm.cdf((sr - sr_benchmark) * math.sqrt(t - 1) / denom))


def expected_max_sharpe(n_trials: int, var_sr: float = 1.0) -> float:
    """Expected maximum of ``n_trials`` IID N(0, var_sr) Sharpe estimates (false-strategy theorem)."""
    if n_trials < 1:
        raise ValueError("n_trials must be >= 1")
    if n_trials == 1:
        return 0.0
    a = sps.norm.ppf(1.0 - 1.0 / n_trials)
    b = sps.norm.ppf(1.0 - 1.0 / (n_trials * math.e))
    return math.sqrt(var_sr) * ((1.0 - EULER_GAMMA) * a + EULER_GAMMA * b)


def expected_max_sharpe_noise(n_trials: int, years: float) -> float:
    """Annualised Sharpe the best of ``n_trials`` zero-skill strategies shows over ``years``."""
    return expected_max_sharpe(n_trials) / math.sqrt(years)


def deflated_sharpe(x: np.ndarray, n_trials: int, var_sr_trials: float | None = None,
                    periods_per_year: int = 252) -> dict:
    """Deflated Sharpe ratio (Bailey & Lopez de Prado 2014).

    The benchmark Sharpe is the expected maximum among ``n_trials``. If the
    cross-trial variance of per-period Sharpe estimates is unknown, the
    sampling variance of a zero-skill per-period Sharpe, 1/(T-1), is used.
    """
    x = np.asarray(x, float)
    t = len(x)
    v = var_sr_trials if var_sr_trials is not None else 1.0 / (t - 1)
    sr0 = expected_max_sharpe(n_trials, v)
    dsr = probabilistic_sharpe(x, sr0)
    sr, g3, g4 = _moments(x)
    return {"dsr": dsr, "sr_per_period": sr, "sr_annual": sr * math.sqrt(periods_per_year),
            "benchmark_sr_per_period": sr0, "benchmark_sr_annual": sr0 * math.sqrt(periods_per_year),
            "n_trials": n_trials, "skew": g3, "kurtosis": g4, "observations": t}


def min_track_record_length(sr: float, sr_benchmark: float = 0.0, skew: float = 0.0,
                            kurt: float = 3.0, alpha: float = 0.05) -> float:
    """MinTRL in periods (per-period Sharpe inputs)."""
    if sr <= sr_benchmark:
        return float("inf")
    z = sps.norm.ppf(1.0 - alpha)
    return 1.0 + (1.0 - skew * sr + (kurt - 1.0) / 4.0 * sr ** 2) * (z / (sr - sr_benchmark)) ** 2


def min_backtest_length(n_trials: int, sr_target_annual: float = 1.0) -> float:
    """Years of data below which the best of ``n_trials`` zero-skill configurations is
    expected to show an in-sample annual Sharpe of at least ``sr_target_annual``."""
    return (expected_max_sharpe(n_trials) / sr_target_annual) ** 2


def effective_sample_size(n_rows: int, label_horizon: int) -> float:
    """Independent observations in ``n_rows`` overlapping labels spanning ``label_horizon`` rows."""
    return n_rows / label_horizon


def naive_t_inflation(label_horizon: int) -> float:
    """Approximate factor by which overlapping labels inflate a naive t-statistic."""
    return math.sqrt(label_horizon)


# ---------------------------------------------------------------------------
# HAC
# ---------------------------------------------------------------------------
def newey_west_lags(n: int) -> int:
    return int(math.floor(4 * (n / 100.0) ** (2.0 / 9.0)))


def newey_west_tstat(x: np.ndarray, lags: int | None = None) -> float:
    """t-statistic of the mean with a Bartlett-kernel HAC variance (Newey & West 1987)."""
    x = np.asarray(x, float)
    n = len(x)
    lags = newey_west_lags(n) if lags is None else lags
    u = x - x.mean()
    s = float(np.dot(u, u)) / n
    for k in range(1, lags + 1):
        w = 1.0 - k / (lags + 1.0)
        s += 2.0 * w * float(np.dot(u[k:], u[:-k])) / n
    return float(x.mean() / math.sqrt(s / n))


def diebold_mariano(loss_a: np.ndarray, loss_b: np.ndarray, h: int = 1, lags: int | None = None,
                    hln: bool = True, margin: float = 1.0) -> dict:
    """Diebold-Mariano (1995) test of equal predictive accuracy on d_t = L_a,t - margin * L_b,t.

    The long-run variance of d is the Bartlett-kernel (Newey-West) HAC estimate
    with ``lags`` lags (default ``newey_west_lags(n)``). With ``hln`` the
    statistic gets the Harvey, Leybourne & Newbold (1997) small-sample factor
    sqrt((n + 1 - 2h + h(h-1)/n) / n) and is referred to Student-t with n - 1
    degrees of freedom; otherwise to the standard normal.

    ``margin`` > 1 turns it into a non-inferiority test: ``p_less`` < alpha
    rejects "L_a is worse than margin * L_b" in favour of "A is within the margin".

    Returns the statistic, ``p_less`` (H1: mean d < 0, A more accurate),
    ``p_greater`` (H1: mean d > 0, B more accurate) and the two-sided p-value.
    """
    a = np.asarray(loss_a, float)
    b = np.asarray(loss_b, float)
    if a.shape != b.shape:
        raise ValueError("loss arrays differ in shape")
    d = a - margin * b
    if not np.all(np.isfinite(d)):
        raise ValueError("losses must be finite; align and drop missing values first")
    n = len(d)
    lags = newey_west_lags(n) if lags is None else int(lags)
    u = d - d.mean()
    lrv = float(np.dot(u, u)) / n
    for k in range(1, lags + 1):
        lrv += 2.0 * (1.0 - k / (lags + 1.0)) * float(np.dot(u[k:], u[:-k])) / n
    stat = float(d.mean() / math.sqrt(lrv / n))
    if hln:
        stat *= math.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
        cdf = lambda x: float(sps.t.cdf(x, df=n - 1))  # noqa: E731
    else:
        cdf = lambda x: float(sps.norm.cdf(x))  # noqa: E731
    p_less = cdf(stat)
    return {"stat": stat, "mean_diff": float(d.mean()), "p_less": p_less, "p_greater": 1.0 - p_less,
            "p_two_sided": float(2.0 * min(p_less, 1.0 - p_less)), "n": n, "lags": lags, "hln": hln,
            "margin": margin}


# ---------------------------------------------------------------------------
# Multiple testing
# ---------------------------------------------------------------------------
def adjust_pvalues(p: np.ndarray, method: str = "holm") -> np.ndarray:
    """Adjusted p-values: bonferroni, sidak, holm, bh (FDR), by (Benjamini-Yekutieli)."""
    p = np.asarray(p, float)
    m = len(p)
    order = np.argsort(p)
    ps = p[order]
    if method == "bonferroni":
        adj = np.minimum(ps * m, 1.0)
    elif method == "sidak":
        adj = 1.0 - (1.0 - ps) ** m
    elif method == "holm":
        adj = np.maximum.accumulate(np.minimum((m - np.arange(m)) * ps, 1.0))
    elif method in ("bh", "by"):
        c = 1.0 if method == "bh" else float(np.sum(1.0 / np.arange(1, m + 1)))
        raw = ps * m * c / np.arange(1, m + 1)
        adj = np.minimum(np.minimum.accumulate(raw[::-1])[::-1], 1.0)
    else:
        raise ValueError(method)
    out = np.empty(m)
    out[order] = adj
    return out


def haircut_sharpe(sr_annual: float, years: float, n_tests: int, method: str = "bonferroni") -> dict:
    """Harvey & Liu (2015) haircut for a single strategy chosen from ``n_tests``.

    t = SR sqrt(years); the two-sided p-value is adjusted for ``n_tests`` and
    mapped back to a Sharpe. Bonferroni and Sidak need only the count of tests.
    """
    t = sr_annual * math.sqrt(years)
    p = 2.0 * (1.0 - sps.norm.cdf(abs(t)))
    if method == "bonferroni":
        p_adj = min(p * n_tests, 1.0)
    elif method == "sidak":
        p_adj = 1.0 - (1.0 - p) ** n_tests
    else:
        raise ValueError("use adjust_pvalues for holm/bh/by with a full set of p-values")
    t_adj = sps.norm.ppf(1.0 - p_adj / 2.0) if p_adj < 1.0 else 0.0
    sr_adj = math.copysign(t_adj / math.sqrt(years), sr_annual)
    return {"t": t, "p": p, "p_adjusted": p_adj, "sr_haircut": sr_adj,
            "haircut_share": 1.0 - sr_adj / sr_annual if sr_annual else float("nan"),
            "passes_t3": abs(t) > 3.0}


# ---------------------------------------------------------------------------
# Probability of backtest overfitting (CSCV)
# ---------------------------------------------------------------------------
def _sharpe_cols(m: np.ndarray) -> np.ndarray:
    sd = m.std(axis=0, ddof=1)
    return np.where(sd > 0, m.mean(axis=0) / np.where(sd > 0, sd, 1.0), -np.inf)


def pbo_cscv(returns: np.ndarray, n_blocks: int = 16) -> dict:
    """Probability of backtest overfitting.

    ``returns`` is T x N: one column per configuration tried. The sample is
    cut into ``n_blocks`` contiguous blocks; every half of the blocks is used
    in turn as in-sample, the complement as out-of-sample. PBO is the share
    of splits in which the in-sample best configuration ranks at or below
    the out-of-sample median (logit <= 0).
    """
    m = np.asarray(returns, float)
    t, n = m.shape
    if n_blocks % 2 or n_blocks < 2:
        raise ValueError("n_blocks must be even")
    if n < 2:
        raise ValueError("need at least two configurations")
    edges = np.linspace(0, t, n_blocks + 1).astype(int)
    blocks = [np.arange(edges[i], edges[i + 1]) for i in range(n_blocks)]
    logits, is_best_oos, degr = [], [], []
    for combo in combinations(range(n_blocks), n_blocks // 2):
        is_idx = np.concatenate([blocks[i] for i in combo])
        oos_idx = np.concatenate([blocks[i] for i in range(n_blocks) if i not in combo])
        sr_is = _sharpe_cols(m[is_idx])
        sr_oos = _sharpe_cols(m[oos_idx])
        best = int(np.argmax(sr_is))
        rank = sps.rankdata(sr_oos)[best]            # 1 = worst, n = best
        w = rank / (n + 1.0)
        logits.append(math.log(w / (1.0 - w)))
        is_best_oos.append(sr_oos[best])
        degr.append((sr_is[best], sr_oos[best]))
    lg = np.array(logits)
    d = np.array(degr)
    slope = float(np.polyfit(d[:, 0], d[:, 1], 1)[0]) if len(d) > 2 else float("nan")
    return {"pbo": float(np.mean(lg <= 0)), "n_splits": len(lg), "n_configs": n,
            "median_logit": float(np.median(lg)),
            "prob_oos_loss": float(np.mean(np.array(is_best_oos) < 0)),
            "degradation_slope": slope}


# ---------------------------------------------------------------------------
# Bootstrap tests for the best of many strategies
# ---------------------------------------------------------------------------
def _boot_means(d: np.ndarray, samples: int, mean_block: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = d.shape[0]
    out = np.empty((samples, d.shape[1]))
    for b in range(samples):
        out[b] = d[stationary_indices(t, mean_block, rng)].mean(axis=0)
    return out


def reality_check(diff: np.ndarray, samples: int = 1000, mean_block: int = 21, seed: int = 0) -> dict:
    """White (2000) Reality Check. ``diff`` is T x K performance differentials versus a
    benchmark (higher is better). H0: no strategy beats the benchmark."""
    d = np.asarray(diff, float)
    if d.ndim == 1:
        d = d[:, None]
    t = d.shape[0]
    mu = d.mean(axis=0)
    v = math.sqrt(t) * mu.max()
    boot = _boot_means(d, samples, mean_block, seed)
    v_star = math.sqrt(t) * (boot - mu).max(axis=1)
    return {"statistic": float(v), "p_value": float(np.mean(v_star >= v)), "best": int(np.argmax(mu))}


def hansen_spa(diff: np.ndarray, samples: int = 1000, mean_block: int = 21, seed: int = 0) -> dict:
    """Hansen (2005) test for superior predictive ability, consistent (SPA_c) version."""
    d = np.asarray(diff, float)
    if d.ndim == 1:
        d = d[:, None]
    t = d.shape[0]
    mu = d.mean(axis=0)
    boot = _boot_means(d, samples, mean_block, seed)
    omega = np.sqrt(t) * boot.std(axis=0, ddof=1)
    omega = np.where(omega > 0, omega, np.inf)
    stat = max(0.0, float(np.max(math.sqrt(t) * mu / omega)))
    thresh = -np.sqrt(omega ** 2 * 2.0 * math.log(math.log(t)) / t)
    g = np.where(mu >= thresh, mu, 0.0)
    z = math.sqrt(t) * (boot - g) / omega
    stat_star = np.maximum(z.max(axis=1), 0.0)
    return {"statistic": stat, "p_value": float(np.mean(stat_star >= stat)), "best": int(np.argmax(mu))}


def romano_wolf(diff: np.ndarray, alpha: float = 0.05, samples: int = 1000, mean_block: int = 21,
                seed: int = 0) -> dict:
    """Romano & Wolf (2005) stepdown: which strategies beat the benchmark with FWER control."""
    d = np.asarray(diff, float)
    if d.ndim == 1:
        d = d[:, None]
    t, k = d.shape
    mu = d.mean(axis=0)
    boot = _boot_means(d, samples, mean_block, seed)
    se = boot.std(axis=0, ddof=1)
    se = np.where(se > 0, se, np.inf)
    stat = mu / se
    centred = (boot - mu) / se
    active = list(range(k))
    rejected: list[int] = []
    while active:
        crit = np.quantile(centred[:, active].max(axis=1), 1.0 - alpha)
        new = [j for j in active if stat[j] > crit]
        if not new:
            break
        rejected += new
        active = [j for j in active if j not in new]
    return {"rejected": sorted(rejected), "statistics": stat.tolist()}
