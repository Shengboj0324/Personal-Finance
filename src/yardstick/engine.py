"""Daily simulation with decisions at the close and fills at the next open.

Each trading day ``t`` has two segments:

1. **Night** (close ``t-1`` -> open ``t``): the portfolio carries the weights it
   held at the close of ``t-1``. The overnight gap belongs to the old weights.
2. **Trade at the open of ``t``** to the target decided at the close of ``t-1``.
   Cost = ``cost_per_side`` x sum of |change in weight| over the ETFs, i.e.
   every dollar bought or sold pays 2 bp. Cash is the residual and is free.
3. **Day** (open ``t`` -> close ``t``): the new weights earn the intraday return.

Cash earns its daily close-to-close return, split evenly (geometrically)
between the two segments.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from . import config
from .data import MarketData
from .signals import check_targets

CASH = "CASH"


@dataclass
class BacktestResult:
    name: str
    returns: pd.Series            # daily portfolio return (net of costs)
    weights: pd.DataFrame         # weights at each close, including CASH
    traded: pd.Series             # sum |dw| over ETFs at each open (0 if no trade)
    costs: pd.Series              # cost as a fraction of portfolio value
    info: dict = field(default_factory=dict)

    @property
    def equity_weight(self) -> pd.Series:
        return 1.0 - self.weights[CASH]

    @property
    def wealth(self) -> pd.Series:
        return (1.0 + self.returns).cumprod()


def run_backtest(md: MarketData, decisions: pd.DataFrame, name: str,
                 cost_per_side: float = config.COST_PER_SIDE,
                 rebalance: str = "on_change", start=None, end=None,
                 max_weight: float = config.MAX_WEIGHT) -> BacktestResult:
    """Simulate ``decisions`` (rows = decision dates) on ``md``.

    ``rebalance``:
      * ``"on_change"`` – trade only when the decided target changes.
      * ``"monthly"`` – also trade back to target on the first trading day of
        each month (used for constant-mix blends so they do not drift).
      * ``"daily"`` – trade back to target at every open and pay for it (used
        only to measure what a reset-to-target accounting leaves out).
    """
    if rebalance not in ("on_change", "monthly", "daily"):
        raise ValueError(rebalance)
    check_targets(decisions, max_weight=max_weight)
    tickers = list(decisions.columns)
    idx = md.index
    decisions = decisions.reindex(idx)
    exec_targets = decisions.shift(1)  # decided at close t-1, executed at open t

    first_exec = exec_targets.dropna(how="all").index
    if len(first_exec) == 0:
        raise ValueError("no executable targets")
    t0 = first_exec[0] if start is None else max(first_exec[0], pd.Timestamp(start))
    days = idx[(idx >= t0) & ((idx <= pd.Timestamp(end)) if end is not None else True)]

    o = md.open[tickers].reindex(idx).to_numpy()
    c = md.close[tickers].reindex(idx).to_numpy()
    cash_r = md.cash_return.reindex(idx).fillna(0.0).to_numpy()
    tgt = exec_targets[tickers].to_numpy()
    pos = {d: i for i, d in enumerate(idx)}
    months = idx.to_period("M")

    n = len(days)
    k = len(tickers)
    rets = np.zeros(n)
    traded = np.zeros(n)
    costs = np.zeros(n)
    w_close = np.zeros((n, k))
    cash_close = np.zeros(n)

    w = np.zeros(k)      # risky weights (fraction of portfolio value)
    wc = 1.0             # cash weight
    last_target = None
    for j, d in enumerate(days):
        i = pos[d]
        c_half = np.sqrt(1.0 + cash_r[i]) - 1.0
        # --- night: old weights take the gap -------------------------------------
        if i > 0:
            rn = o[i] / c[i - 1] - 1.0
        else:
            rn = np.zeros(k)
        rn = np.where(w > 0, rn, 0.0)
        if np.isnan(rn).any():
            raise ValueError(f"missing price for a held asset on {d.date()}")
        g_night = w * (1.0 + rn)
        gc_night = wc * (1.0 + c_half)
        v_night = g_night.sum() + gc_night
        w, wc = g_night / v_night, gc_night / v_night

        # --- trade at the open --------------------------------------------------
        target = tgt[i]
        cost = 0.0
        if not np.isnan(target).all():
            target = np.nan_to_num(target, nan=0.0)
            changed = last_target is None or not np.allclose(target, last_target, atol=1e-12)
            month_start = j == 0 or months[i] != months[pos[days[j - 1]]]
            if changed or (rebalance == "monthly" and month_start) or rebalance == "daily":
                dw = np.abs(target - w).sum()
                cost = cost_per_side * dw
                traded[j] = dw
                w = target.copy()
                wc = 1.0 - w.sum()
                last_target = target
        costs[j] = cost

        # --- day: new weights earn open -> close --------------------------------
        rd = c[i] / o[i] - 1.0
        rd = np.where(w > 0, rd, 0.0)
        if np.isnan(rd).any():
            raise ValueError(f"missing price for a held asset on {d.date()}")
        g_day = w * (1.0 + rd)
        gc_day = wc * (1.0 + c_half)
        v_day = g_day.sum() + gc_day
        rets[j] = v_night * (1.0 - cost) * v_day - 1.0
        w, wc = g_day / v_day, gc_day / v_day
        w_close[j] = w
        cash_close[j] = wc

    weights = pd.DataFrame(w_close, index=days, columns=tickers)
    weights[CASH] = cash_close
    return BacktestResult(
        name=name,
        returns=pd.Series(rets, index=days, name=name),
        weights=weights,
        traded=pd.Series(traded, index=days, name="traded"),
        costs=pd.Series(costs, index=days, name="costs"),
        info={"rebalance": rebalance, "cost_per_side": cost_per_side},
    )
