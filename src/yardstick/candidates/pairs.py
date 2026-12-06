"""Candidate 2: cointegrated ETF pairs, traded long-only.

Every ``PAIRS_TRADING`` days the previous ``PAIRS_FORMATION`` days of log
total-return prices are tested pair by pair (Engle-Granger, 45 pairs from the
10-ETF universe). For a pair with p-value below ``PAIRS_PVALUE`` the hedge ratio
and spread mean/sd are frozen from the formation window; during the next
trading window

    z_t = (log A_t - alpha - beta log B_t - mu) / sd

and, because shorting is not allowed, the strategy can only buy the *cheap*
leg: z < -entry buys A, z > +entry buys B, and the position closes when z
crosses ``PAIRS_EXIT_Z`` or the window ends. Each open position is worth
``1 / PAIRS_MAX_POSITIONS`` of equity (capped at 50% per name); the rest is cash.

Order of operations at each decision close (fixed 2026-12-05 after the
cross-implementation review, ``docs/CROSS_IMPLEMENTATION.md``):

1. Open positions whose z has crossed the exit band are closed.
2. The remaining open positions are kept. A new signal never displaces one.
3. New entries are taken in p-value order while fewer than
   ``PAIRS_MAX_POSITIONS`` are open, and only if the bought ETF stays within
   the 50% name cap. An entry that would breach the cap is skipped and does
   not use a slot.

A window holds its positions through its last decision close. They are
replaced at the next formation close, when the new window's pairs decide
afresh; a name that is bought again is not sold and repurchased.

This is not market-neutral statistical arbitrage: without the short leg the
book carries the bought ETF's market exposure. The module also records how many
pairs pass the test against the number expected by chance (45 x p).
"""

from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import coint

from .. import config


def formation(logp: pd.DataFrame, pvalue: float = config.PAIRS_PVALUE) -> list[dict]:
    pairs = []
    for a, b in combinations(logp.columns, 2):
        ya, yb = logp[a].to_numpy(), logp[b].to_numpy()
        try:
            _, p, _ = coint(ya, yb, trend="c", autolag="aic")
        except Exception:  # pragma: no cover - degenerate windows
            continue
        if p < pvalue:
            beta, alpha = np.polyfit(yb, ya, 1)
            spread = ya - alpha - beta * yb
            pairs.append({"a": a, "b": b, "p": float(p), "alpha": float(alpha), "beta": float(beta),
                          "mu": float(spread.mean()), "sd": float(spread.std(ddof=1))})
    return pairs


def pairs_targets(close: pd.DataFrame, formation_days: int = config.PAIRS_FORMATION,
                  trading_days: int = config.PAIRS_TRADING, entry: float = config.PAIRS_ENTRY_Z,
                  exit_z: float = config.PAIRS_EXIT_Z, max_positions: int = config.PAIRS_MAX_POSITIONS,
                  pvalue: float = config.PAIRS_PVALUE, start_after=None) -> pd.DataFrame:
    """Decision-date targets; row t uses closes through t only."""
    logp = np.log(close)
    idx = close.index
    first = logp.dropna().index[0]
    i0 = idx.get_loc(first) + formation_days - 1
    if start_after is not None:
        i0 = max(i0, idx.searchsorted(pd.Timestamp(start_after)))
    out = pd.DataFrame(np.nan, index=idx, columns=close.columns)
    log = []
    slot = min(1.0 / max_positions, config.MAX_WEIGHT)
    n_tests = len(close.columns) * (len(close.columns) - 1) // 2
    for f_end in range(i0, len(idx), trading_days):
        window = logp.iloc[f_end - formation_days + 1: f_end + 1].dropna(axis=1)
        selected = formation(window, pvalue)
        selected.sort(key=lambda d: d["p"])
        log.append({"formation_end": str(idx[f_end].date()), "tested": n_tests,
                    "significant": len(selected), "expected_by_chance": n_tests * pvalue,
                    "pairs": [f"{d['a']}/{d['b']}" for d in selected]})
        out.iloc[f_end: f_end + trading_days] = _trade_window(
            logp.iloc[f_end: f_end + trading_days], selected, entry, exit_z, max_positions, slot)
    out.attrs["formation_log"] = log
    return out


def _trade_window(logp: pd.DataFrame, selected: list[dict], entry: float, exit_z: float,
                  max_positions: int, slot: float) -> np.ndarray:
    """Targets for one trading window. ``selected`` is in priority (p-value) order."""
    cols = list(logp.columns)
    col = {c: j for j, c in enumerate(cols)}
    held: dict[int, str] = {}  # pair index -> ETF bought
    rows = np.zeros((len(logp), len(cols)))
    for r in range(len(logp)):
        lp = logp.iloc[r]
        z = [(lp[d["a"]] - d["alpha"] - d["beta"] * lp[d["b"]] - d["mu"]) / d["sd"] for d in selected]
        for k, leg in list(held.items()):
            if (leg == selected[k]["a"] and z[k] >= exit_z) or (leg == selected[k]["b"] and z[k] <= -exit_z):
                del held[k]
        row = rows[r]
        for leg in held.values():
            row[col[leg]] += slot
        for k, d in enumerate(selected):
            if k in held or len(held) >= max_positions:
                continue
            leg = d["a"] if z[k] < -entry else d["b"] if z[k] > entry else None
            if leg is None or row[col[leg]] + slot > config.MAX_WEIGHT + 1e-12:
                continue
            held[k] = leg
            row[col[leg]] += slot
    return rows
