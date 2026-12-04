"""Close-time selection, with no dependency on future observations."""
import numpy as np
import pandas as pd


def primary_targets(close, settings, start=None, spy_only=False):
    p = settings
    prices = close[["SPY"]] if spy_only else close
    momentum = prices.shift(p["skip"]) / prices.shift(p["momentum"]) - 1
    sma = prices.rolling(p["sma"]).mean()
    ready = close.notna().rolling(253).sum().eq(253).all(axis=1)
    if start is None:
        if not ready.any():
            raise ValueError("Need 253 common closes")
        start = ready[ready].index[0]
    result = pd.DataFrame(np.nan, index=close.index, columns=close.columns)
    held = []
    for date in close.index[close.index >= start]:
        eligible = momentum.loc[date].notna()
        if p["trend"]:
            eligible &= prices.loc[date] > sma.loc[date]
        if p["absolute"]:
            eligible &= momentum.loc[date] > 0
        ranked = momentum.loc[date, eligible].sort_values(ascending=False, kind="stable").index.tolist()
        held = [name for name in held if name in ranked[:p["hold_rank"]]]
        held += [name for name in ranked if name not in held][:max(0, p["top"]-len(held))]
        result.loc[date] = 0.0
        result.loc[date, held] = min(1 / p["top"], p["cap"])
    return result
