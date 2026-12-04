"""Self-financing two-segment execution at the next open."""
from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass
class Backtest:
    daily: pd.DataFrame
    weights: pd.DataFrame
    start_close: pd.Timestamp


def validate_target(w, cap=0.5):
    if not np.isfinite(w).all() or np.min(w) < -1e-12 or np.max(w) > cap+1e-10 or np.sum(w) > 1+1e-10:
        raise ValueError("Invalid long-only target, cap, or leverage")


def fee_and_turnover(old, target, rate):
    # Contraction mapping: fees are funded before setting post-cost weights.
    fee = 0.0
    for _ in range(20):
        gross = np.abs((1-fee)*target-old).sum()
        updated = rate*gross
        if abs(updated-fee) < 1e-15:
            fee = updated
            break
        fee = updated
    return fee, np.abs((1-fee)*target-old).sum()


def simulate(open_, close, cash, targets, *, start=None, end=None, cap=0.5,
             rate=0.0002, force=None):
    """Targets are close-dated. Missing targets cannot be filled.

    force is a close-dated flag for scheduled benchmark rebalances only.
    """
    if start is None:
        first_decision = targets.dropna().index[0]
        start = close.index[close.index.get_loc(first_decision)+1]
    dates = close.index[(close.index >= start) & (close.index <= (end or close.index[-1]))]
    first = close.index.get_loc(dates[0])
    if first == 0:
        raise ValueError("Need preceding close for overnight segment")
    w = np.zeros(close.shape[1])
    previous_target = np.zeros_like(w)
    rows, weights = [], []
    op, cl, tg = open_.to_numpy(), close.to_numpy(), targets.to_numpy()
    for date in dates:
        i = close.index.get_loc(date)
        target = tg[i-1]
        validate_target(target, cap)
        cash_day = float(cash.loc[date])
        if not np.isfinite(cash_day) or cash_day <= -1:
            raise ValueError(f"Invalid cash return at {date}")
        cash_half = np.sqrt(1+cash_day)
        overnight = op[i]/cl[i-1]
        intraday = cl[i]/op[i]
        if not np.isfinite(overnight).all() or not np.isfinite(intraday).all():
            raise ValueError(f"Missing prices at {date}")
        old_equity = w.sum()
        g1 = w @ overnight + (1-w.sum())*cash_half
        pretrade = w*overnight/g1
        scheduled = force is not None and bool(force.loc[close.index[i-1]])
        changed = not np.allclose(target, previous_target, rtol=0, atol=1e-12)
        fee, turnover = 0.0, 0.0
        if changed or scheduled:
            fee, turnover = fee_and_turnover(pretrade, target, rate)
            w = target.copy()
        else:
            w = pretrade
        g2 = w @ intraday + (1-w.sum())*cash_half
        exposure = (old_equity+w.sum())/2
        max_name = max(float(pretrade.max()), float(w.max()))
        w = w*intraday/g2
        max_name = max(max_name, float(w.max()))
        rows.append([g1*(1-fee)*g2-1, exposure, turnover, fee, turnover > 1e-12, max_name])
        weights.append(w.copy())
        previous_target = target.copy()
        if w.min() < -1e-10 or w.sum() > 1+1e-10:
            raise AssertionError("Non-self-financing portfolio")
    daily = pd.DataFrame(rows, index=dates, columns=["return", "equity_weight", "gross_turnover", "cost", "fill", "max_name_weight"])
    return Backtest(daily, pd.DataFrame(weights, index=dates, columns=close.columns), close.index[first-1])


def monthly_flags(index):
    flags = pd.Series(False, index=index)
    # Calendars, not future prices, determine scheduled next-open execution.
    flags.iloc[:-1] = index[:-1].to_period("M") != index[1:].to_period("M")
    return flags


def benchmark_targets(close, weight, start):
    targets = pd.DataFrame(0.0, index=close.index, columns=close.columns)
    targets["SPY"] = weight
    flags = monthly_flags(close.index)
    flags.loc[close.index[close.index.get_loc(start)-1]] = True
    return targets, flags
