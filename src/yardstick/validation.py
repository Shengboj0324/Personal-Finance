"""Chronological validation designs and robustness checks (dossier Section 8).

* Three-tier chronological split: development / validation / untouched test.
* Walk-forward windows (rolling or expanding).
* Purged and embargoed K-fold, and combinatorial purged cross-validation
  (Lopez de Prado 2018). Labels are assumed to span ``label_horizon`` rows
  starting at each row, i.e. row i's label uses rows i+1 .. i+h.
* Robustness checks that falsify a backtest: an extra one-bar lag, placebo
  (shuffled-rank) signals, cost stress, parameter neighbourhoods, dropping
  each asset, and sub-period stability.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from itertools import combinations
from math import comb
from typing import Callable

import numpy as np
import pandas as pd

from .config import TrendMomentumRule


# ---------------------------------------------------------------------------
# Splits
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class ChronoSplit:
    development: pd.DatetimeIndex
    validation: pd.DatetimeIndex
    test: pd.DatetimeIndex


def chronological_split(index: pd.DatetimeIndex, dev_end, val_end) -> ChronoSplit:
    """Development <= dev_end < validation <= val_end < test (consulted once)."""
    index = pd.DatetimeIndex(index)
    d, v = pd.Timestamp(dev_end), pd.Timestamp(val_end)
    if not d < v:
        raise ValueError("dev_end must precede val_end")
    return ChronoSplit(index[index <= d], index[(index > d) & (index <= v)], index[index > v])


def walk_forward(n: int, train: int, test: int, step: int | None = None,
                 expanding: bool = False) -> list[tuple[np.ndarray, np.ndarray]]:
    """Train on the past, test on the next block, roll forward."""
    step = step or test
    out = []
    start = 0
    while start + train + test <= n:
        tr_lo = 0 if expanding else start
        out.append((np.arange(tr_lo, start + train), np.arange(start + train, start + train + test)))
        start += step
    return out


def _purge(train: np.ndarray, test: np.ndarray, label_horizon: int, embargo: int, n: int) -> np.ndarray:
    """Drop training rows whose label window overlaps the test rows, plus an embargo after them."""
    t0, t1 = test.min(), test.max()
    # row i's label covers i+1..i+h: overlap with [t0, t1] if i+h >= t0 and i <= t1
    overlap = (train + label_horizon >= t0) & (train <= t1)
    emb = (train > t1) & (train <= min(n - 1, t1 + embargo))
    return train[~(overlap | emb)]


def purged_kfold(n: int, k: int, label_horizon: int = 0, embargo: int = 0) -> list[tuple[np.ndarray, np.ndarray]]:
    folds = np.array_split(np.arange(n), k)
    out = []
    for f in folds:
        train = np.setdiff1d(np.arange(n), f)
        out.append((_purge(train, f, label_horizon, embargo, n), f))
    return out


def cpcv(n: int, n_groups: int, k_test: int, label_horizon: int = 0, embargo: int = 0) -> dict:
    """Combinatorial purged CV: every choice of ``k_test`` of ``n_groups`` groups is a test set.

    Returns the splits and the backtest paths: each path is a sequence of
    (group, split) pairs covering every group exactly once, so a strategy can
    be evaluated on ``C(n_groups-1, k_test-1)`` full out-of-sample paths.
    """
    groups = np.array_split(np.arange(n), n_groups)
    combos = list(combinations(range(n_groups), k_test))
    splits = []
    for c in combos:
        test = np.concatenate([groups[g] for g in c])
        train = np.setdiff1d(np.arange(n), test)
        for g in c:  # purge around each test group separately
            train = _purge(train, groups[g], label_horizon, embargo, n)
        splits.append((train, test, c))
    n_paths = comb(n_groups - 1, k_test - 1)
    # assign splits to paths: for each group, the j-th split containing it goes to path j
    paths = [[None] * n_groups for _ in range(n_paths)]
    counter = [0] * n_groups
    for s_idx, c in enumerate(combos):
        for g in c:
            paths[counter[g]][g] = s_idx
            counter[g] += 1
    return {"splits": splits, "groups": groups, "paths": paths, "n_paths": n_paths}


# ---------------------------------------------------------------------------
# Robustness checks for rule-based strategies
# ---------------------------------------------------------------------------
def extra_lag(decisions: pd.DataFrame, lag: int = 1) -> pd.DataFrame:
    """Delay every decision by ``lag`` extra bars (a result that dies here was timing luck)."""
    return decisions.shift(lag)


def placebo_targets(decisions: pd.DataFrame, seed: int = 0, block: int = 21) -> pd.DataFrame:
    """Keep the book's exposure path but assign weights to randomly permuted names.

    The permutation is redrawn every ``block`` rows, so the placebo trades at a
    similar frequency without using the signal's information.
    """
    rng = np.random.default_rng(seed)
    out = decisions.copy()
    cols = list(decisions.columns)
    perm = np.arange(len(cols))
    arr = decisions.to_numpy()
    res = np.full_like(arr, np.nan)
    for i in range(len(arr)):
        if i % block == 0:
            perm = rng.permutation(len(cols))
        if not np.isnan(arr[i]).all():
            res[i] = arr[i][perm]
    out.loc[:, :] = res
    return out


def parameter_neighbourhood(rule: TrendMomentumRule, grid: dict[str, list]) -> list[TrendMomentumRule]:
    """All rules that change one parameter of ``rule`` to a neighbouring value."""
    out = []
    for field, values in grid.items():
        for v in values:
            if getattr(rule, field) != v:
                out.append(replace(rule, name=f"{rule.name}_{field}={v}", **{field: v}))
    return out


def drop_one_asset(rule: TrendMomentumRule) -> list[TrendMomentumRule]:
    return [replace(rule, name=f"{rule.name}_without_{t}", universe=tuple(u for u in rule.universe if t != u))
            for t in rule.universe]


def subperiod_table(returns: pd.Series, cash: pd.Series, freq: str = "YE") -> pd.DataFrame:
    """Calendar-period excess returns and Sharpe, to see whether one regime carries the result."""
    ex = returns - cash.reindex(returns.index).fillna(0.0)
    g = ex.groupby(pd.Grouper(freq=freq))
    return pd.DataFrame({"excess_return": g.apply(lambda x: (1 + x).prod() - 1),
                         "sharpe": g.apply(lambda x: x.mean() / x.std() * np.sqrt(252) if x.std() > 0 else np.nan),
                         "days": g.size()})


def evaluate_variants(variants: list, run: Callable) -> pd.DataFrame:
    """Run ``run(variant) -> pd.Series`` for each variant; columns are aligned daily returns."""
    return pd.DataFrame({getattr(v, "name", str(v)): run(v) for v in variants}).dropna()
