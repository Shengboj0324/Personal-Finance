"""Target weights decided at each close using prices through that close only.

A row dated ``t`` is the portfolio the rule wants after observing the close of
``t``. The engine executes it at the open of ``t+1``. Rows before the rule has
enough history are NaN (not ready).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import config
from .config import TrendMomentumRule


def momentum(close: pd.DataFrame, lookback: int, skip: int) -> pd.DataFrame:
    """Total return from ``t-lookback`` to ``t-skip`` (skip-month momentum)."""
    return close.shift(skip) / close.shift(lookback) - 1.0


def trend_momentum_targets(close: pd.DataFrame, rule: TrendMomentumRule) -> pd.DataFrame:
    """Targets for :class:`TrendMomentumRule` on the columns ``rule.universe``."""
    close = close[list(rule.universe)]
    sma = close.rolling(rule.sma_window, min_periods=rule.sma_window).mean()
    mom = momentum(close, rule.mom_lookback, rule.mom_skip)
    ready_asset = sma.notna() & mom.notna() & close.notna()
    eligible = ready_asset.copy()
    if rule.require_trend:
        eligible &= close > sma
    if rule.require_positive_momentum:
        eligible &= mom > 0

    # The rule starts once every asset in the universe has a complete history.
    ready_day = ready_asset.all(axis=1).to_numpy()
    mom_a = mom.to_numpy()
    elig_a = eligible.to_numpy()
    tickers = list(close.columns)
    out = np.full(close.shape, np.nan)
    slot = rule.slot_weight
    held: list[int] = []
    for i in range(len(close)):
        if not ready_day[i]:
            continue
        cand = np.flatnonzero(elig_a[i])
        order = cand[np.argsort(-mom_a[i, cand], kind="stable")]
        rank = {j: r + 1 for r, j in enumerate(order)}
        keep = sorted((j for j in held if j in rank and rank[j] <= rule.hold_rank), key=rank.get)
        keep = keep[: rule.top_k]
        for j in order:
            if len(keep) >= rule.top_k:
                break
            if j not in keep:
                keep.append(j)
        held = keep
        row = np.zeros(len(tickers))
        row[keep] = slot
        out[i] = row
    return pd.DataFrame(out, index=close.index, columns=tickers)


def constant_targets(index: pd.DatetimeIndex, weights: dict[str, float], start=None) -> pd.DataFrame:
    """Constant target weights (e.g. the matched SPY/cash blend)."""
    df = pd.DataFrame(np.nan, index=index, columns=list(weights))
    mask = np.ones(len(index), bool) if start is None else index >= pd.Timestamp(start)
    for k, v in weights.items():
        df.loc[mask, k] = v
    return df


def check_targets(targets: pd.DataFrame, max_weight: float = config.MAX_WEIGHT, tol: float = 1e-9) -> None:
    """Long-only, no leverage, no name above ``max_weight``."""
    t = targets.dropna(how="all").fillna(0.0)
    if (t < -tol).any().any():
        raise ValueError("negative target weight (shorting is not allowed)")
    if (t > max_weight + tol).any().any():
        raise ValueError(f"target weight above the {max_weight:.0%} cap")
    if (t.sum(axis=1) > 1 + tol).any():
        raise ValueError("target weights sum above 1 (leverage is not allowed)")
