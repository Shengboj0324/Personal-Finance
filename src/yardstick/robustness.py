"""Robustness panel for the frozen rule and candidates (dossier Section 8 rubric inputs).

Each check re-runs the strategy under a perturbation and asks whether the
pre-registered target (shallower drawdown than the matched blend, Sharpe gap
>= -0.20) still holds:

* one extra bar of lag; 2x costs; placebo signals (randomly permuted names,
  same exposure path); one-parameter neighbourhood; dropping each ETF;
* PBO over the rule family (PRIMARY, ablations, neighbourhood) by CSCV;
* deflated Sharpe with the family's trial count.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import config
from . import stats as st
from .data import MarketData
from .engine import run_backtest
from .evaluate import compare_to_matched_blend
from .rubric import Evidence, judge
from .signals import trend_momentum_targets
from .validation import drop_one_asset, extra_lag, parameter_neighbourhood, placebo_targets

NEIGHBOURHOOD = {"sma_window": [150, 250], "mom_lookback": [189, 315], "top_k": [2, 4], "hold_rank": [4, 6]}


def _verdict(md, dec, name, start, cost=config.COST_PER_SIDE):
    res = run_backtest(md, dec, name, start=start, cost_per_side=cost)
    c = compare_to_matched_blend(md, res, bootstrap=False)
    return res, c.verdict, c.strategy_stats


def panel(md: MarketData, rule=config.PRIMARY, transform=None, placebo_seeds: int = 20,
          n_blocks: int = 12) -> dict:
    """``transform(decisions) -> decisions`` turns PRIMARY-style targets into a candidate's targets."""
    tf = transform or (lambda d: d)
    base_dec = tf(trend_momentum_targets(md.close, rule))
    base, v0, s0 = _verdict(md, base_dec, rule.name, None)
    start = base.returns.index[0]
    out = {"base": v0}
    _, v, _ = _verdict(md, extra_lag(base_dec), "lag", start)
    out["extra_lag_meets_target"] = v["meets_preregistered_target"]
    _, v, _ = _verdict(md, base_dec, "2x", start, cost=2 * config.COST_PER_SIDE)
    out["double_cost_meets_target"] = v["meets_preregistered_target"]
    sharpe_placebo = []
    for seed in range(placebo_seeds):
        _, v, s = _verdict(md, placebo_targets(base_dec, seed=seed), f"placebo{seed}", start)
        sharpe_placebo.append(s["excess_sharpe"])
    out["placebo_sharpes"] = sharpe_placebo
    out["placebo_share_at_least_as_good"] = float(np.mean(np.array(sharpe_placebo) >= s0["excess_sharpe"]))
    fam = {rule.name: base.returns}
    nb = {}
    for r in parameter_neighbourhood(rule, NEIGHBOURHOOD):
        res, v, _ = _verdict(md, tf(trend_momentum_targets(md.close, r)), r.name, start)
        nb[r.name] = v["meets_preregistered_target"]
        fam[r.name] = res.returns
    out["neighbourhood"] = nb
    out["neighbourhood_share_meeting_target"] = float(np.mean(list(nb.values())))
    d1 = {}
    for r in drop_one_asset(rule):
        _, v, _ = _verdict(md, tf(trend_momentum_targets(md.close, r)), r.name, start)
        d1[r.name] = v["meets_preregistered_target"]
    out["drop_one_asset"] = d1
    out["drop_one_share_meeting_target"] = float(np.mean(list(d1.values())))
    for a in config.ABLATIONS:
        res = run_backtest(md, tf(trend_momentum_targets(md.close, a)), a.name, start=start)
        fam[a.name] = res.returns
    famdf = pd.DataFrame(fam).dropna()
    cash = md.cash_return.reindex(famdf.index).fillna(0.0)
    out["pbo"] = st.pbo_cscv(famdf.sub(cash, axis=0).to_numpy(), n_blocks=n_blocks)
    out["family_size"] = famdf.shape[1]
    ex = (base.returns - md.cash_return.reindex(base.returns.index).fillna(0.0)).to_numpy()
    out["deflated_sharpe"] = st.deflated_sharpe(ex, famdf.shape[1])
    ev = Evidence(net_excess_return=float(ex.mean() * config.PERIODS_PER_YEAR),
                  net_excess_return_2x_costs=float(ex.mean() * config.PERIODS_PER_YEAR) if out["double_cost_meets_target"] else -1.0,
                  primary_metric_passed=v0["meets_preregistered_target"], dsr=out["deflated_sharpe"]["dsr"],
                  pbo=out["pbo"]["pbo"], lag_survives=out["extra_lag_meets_target"],
                  placebo_beats_or_matches=out["placebo_share_at_least_as_good"] >= 0.5,
                  stable_neighbourhood=out["neighbourhood_share_meeting_target"] >= 0.5,
                  notes=["2x-cost check is pass/fail on the pre-registered target"])
    out["rubric"] = judge(ev)
    return out
