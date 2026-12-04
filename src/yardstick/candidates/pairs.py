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
        state = {i: 0 for i in range(len(selected))}  # +1 long A, -1 long B, 0 flat
        for t in range(f_end, min(f_end + trading_days, len(idx))):
            row = pd.Series(0.0, index=close.columns)
            n_open = 0
            for k, d in enumerate(selected):
                z = (logp[d["a"]].iloc[t] - d["alpha"] - d["beta"] * logp[d["b"]].iloc[t] - d["mu"]) / d["sd"]
                s = state[k]
                if s == 1 and z >= exit_z:
                    s = 0
                elif s == -1 and z <= -exit_z:
                    s = 0
                if s == 0 and n_open < max_positions:
                    if z < -entry:
                        s = 1
                    elif z > entry:
                        s = -1
                last_day = t == min(f_end + trading_days, len(idx)) - 1
                if last_day:
                    s = 0
                state[k] = s
                if s != 0:
                    if n_open >= max_positions:
                        state[k] = 0
                        continue
                    leg = d["a"] if s == 1 else d["b"]
                    row[leg] = min(row[leg] + slot, config.MAX_WEIGHT)
                    n_open += 1
            out.iloc[t] = row.to_numpy()
    out.attrs["formation_log"] = log
    return out
