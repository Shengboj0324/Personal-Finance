"""Signed drawdowns, excess Sharpe, and paired stationary block bootstrap."""
import numpy as np
import pandas as pd


def sharpe(returns, cash):
    excess = np.asarray(returns)-np.asarray(cash)
    sd = np.std(excess, ddof=1)
    return float(np.mean(excess)/sd*np.sqrt(252)) if sd > 1e-15 else None


def drawdown(returns):
    wealth = np.concatenate([[1.0], np.cumprod(1+np.asarray(returns))])
    running = np.maximum.accumulate(wealth)
    dd = wealth/running-1
    trough = int(np.argmin(dd))
    peak = int(np.argmax(wealth[:trough+1]))
    recovered = np.flatnonzero(wealth[trough+1:] >= wealth[peak])
    recovery = int(trough+1+recovered[0]) if len(recovered) else None
    return float(dd[trough]), peak, trough, recovery


def metrics(book, cash, gross=None, initial_nav=1000):
    d = book.daily
    r = d["return"]
    years = (d.index[-1]-book.start_close).days/365.25
    cagr = float(np.expm1(np.log1p(r).sum()/years))
    dd, peak, trough, recovery = drawdown(r)
    dates = pd.DatetimeIndex([book.start_close]).append(d.index)
    return {"start":str(d.index[0].date()), "end":str(d.index[-1].date()), "sessions":len(r), "years":years,
            "cagr":cagr, "annualised_volatility":float(r.std(ddof=1)*np.sqrt(252)), "excess_sharpe":sharpe(r, cash.loc[d.index]),
            "max_drawdown":dd, "drawdown_peak":str(dates[peak].date()), "drawdown_trough":str(dates[trough].date()), "drawdown_recovery":str(dates[recovery].date()) if recovery is not None else None,
            "average_equity_weight":float(d.equity_weight.mean()), "one_way_turnover_per_year":float(.5*d.gross_turnover.sum()/years),
            "cost_fraction_sum":float(d.cost.sum()), "cost_drag_cagr":float(np.expm1(np.log1p(gross.daily["return"]).sum()/years)-cagr) if gross is not None else 0.0,
            "fill_days_per_year":float(d["fill"].sum()/years), "fill_days":int(d["fill"].sum()), "ending_nav":float(initial_nav*np.prod(1+r)),
            "maximum_realised_name_weight":float(d.max_name_weight.max()), "days_with_passive_name_weight_over_50pct":int((d.max_name_weight > .5+1e-10).sum())}


def stationary_indices(n, rng, mean_block):
    # Independent restart at each step with probability 1/L, circular blocks.
    starts = rng.integers(0, n, size=n)
    restart = rng.random(n) < 1/mean_block
    restart[0] = True
    locations = np.where(restart, np.arange(n), 0)
    last = np.maximum.accumulate(locations)
    return (starts[last]+np.arange(n)-last) % n


def bootstrap(a, b, cash, resamples=2000, mean_block=63, seed=20261204):
    if isinstance(a, pd.Series):
        paired = pd.concat([a, b, cash], axis=1, join="inner").dropna()
        a, b, cash = paired.iloc[:,0].to_numpy(), paired.iloc[:,1].to_numpy(), paired.iloc[:,2].to_numpy()
    a,b,cash = map(np.asarray, (a,b,cash))
    if len(a) < 2 or len(a) != len(b) or len(a) != len(cash):
        raise ValueError("Bootstrap requires paired observations")
    rng = np.random.default_rng(seed)
    gaps, ddgaps = [], []
    for _ in range(resamples):
        ix = stationary_indices(len(a), rng, mean_block)
        sa, sb = sharpe(a[ix],cash[ix]), sharpe(b[ix],cash[ix])
        if sa is not None and sb is not None:
            gaps.append(sa-sb)
        ddgaps.append(drawdown(a[ix])[0]-drawdown(b[ix])[0])
    labels = ["5", "25", "50", "75", "95"]
    def quantiles(values):
        return dict(zip(labels, np.percentile(values, [5,25,50,75,95]).tolist())) if values else {k:None for k in labels}
    return {"resamples":resamples, "mean_block":mean_block, "seed":seed, "paired_sessions":len(a), "valid_sharpe_resamples":len(gaps),
            "sharpe_gap_percentiles":quantiles(gaps), "max_drawdown_gap_percentiles":quantiles(ddgaps),
            "share_sharpe_above_minus_0_20":float(np.mean(np.array(gaps)>-.2)) if gaps else None,
            "share_sharpe_above_zero":float(np.mean(np.array(gaps)>0)) if gaps else None,
            "share_shallower_drawdown":float(np.mean(np.array(ddgaps)>0))}


def judge(a, b, cash):
    sa, sb = sharpe(a,cash), sharpe(b,cash)
    gap = sa-sb if sa is not None and sb is not None else None
    ddgap = drawdown(a)[0]-drawdown(b)[0]
    return {"excess_sharpe_gap":gap, "max_drawdown_gap":ddgap, "success":bool(ddgap > 0 and gap is not None and gap >= -.2)}
