"""Stationary block bootstrap (Politis & Romano, 1994) for paired return series.

Blocks of geometric length (mean ``mean_block``) are drawn with wrap-around,
and the same time indices are applied to every series so their dependence is
preserved. Used to put a range on the excess-Sharpe gap and the max-drawdown
gap between a strategy and its matched blend.
"""

from __future__ import annotations

import numpy as np

from . import config
from .metrics import PPY


def stationary_indices(n: int, mean_block: int, rng: np.random.Generator) -> np.ndarray:
    p = 1.0 / mean_block
    starts = rng.random(n) < p
    starts[0] = True
    fresh = rng.integers(n, size=n)
    block_pos = np.flatnonzero(starts)              # position where each block begins
    block_id = np.cumsum(starts) - 1                 # block membership of each position
    offset = np.arange(n) - block_pos[block_id]      # steps since the block began
    return (fresh[block_pos][block_id] + offset) % n


def _sharpe_rows(ex: np.ndarray, ppy: int = PPY) -> np.ndarray:
    sd = ex.std(axis=1, ddof=1)
    return np.where(sd > 0, ex.mean(axis=1) / np.where(sd > 0, sd, 1.0) * np.sqrt(ppy), np.nan)


def _mdd_rows(r: np.ndarray) -> np.ndarray:
    wealth = np.cumprod(1.0 + r, axis=1)
    peak = np.maximum.accumulate(np.concatenate([np.ones((r.shape[0], 1)), wealth], axis=1), axis=1)[:, 1:]
    return (wealth / peak - 1.0).min(axis=1)


def paired_gap(strategy: np.ndarray, baseline: np.ndarray, cash: np.ndarray,
               samples: int = config.BOOTSTRAP_SAMPLES, mean_block: int = config.BOOTSTRAP_MEAN_BLOCK,
               seed: int = config.BOOTSTRAP_SEED, chunk: int = 100, periods_per_year: int = PPY) -> dict:
    """Bootstrap distribution of Sharpe(strategy) - Sharpe(baseline) and of the drawdown gap.

    Drawdown gap = MDD(strategy) - MDD(baseline); positive means the strategy's
    worst loss was shallower.
    """
    s = np.asarray(strategy, float)
    b = np.asarray(baseline, float)
    c = np.asarray(cash, float)
    n = len(s)
    if not (len(b) == n == len(c)):
        raise ValueError("series must be aligned")
    rng = np.random.default_rng(seed)
    sh_gap, dd_gap = [], []
    done = 0
    while done < samples:
        m = min(chunk, samples - done)
        ii = np.stack([stationary_indices(n, mean_block, rng) for _ in range(m)])
        ss, bb, cc = s[ii], b[ii], c[ii]
        sh_gap.append(_sharpe_rows(ss - cc, periods_per_year) - _sharpe_rows(bb - cc, periods_per_year))
        dd_gap.append(_mdd_rows(ss) - _mdd_rows(bb))
        done += m
    sh = np.concatenate(sh_gap)
    dd = np.concatenate(dd_gap)
    q = lambda x: {f"p{p}": float(np.nanpercentile(x, p)) for p in (5, 25, 50, 75, 95)}  # noqa: E731
    return {
        "samples": samples,
        "mean_block": mean_block,
        "seed": seed,
        "sharpe_gap": q(sh),
        "prob_sharpe_gap_above_minus_0.20": float(np.mean(sh > -config.TARGET_MAX_SHARPE_SHORTFALL)),
        "prob_sharpe_gap_above_0": float(np.mean(sh > 0)),
        "drawdown_gap": q(dd),
        "prob_shallower_drawdown": float(np.mean(dd > 0)),
    }
