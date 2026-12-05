"""Dossier hypotheses H1-H5, H8 (baseline), H11 and the calibration stage.

Definitions, thresholds and cost assumptions are pre-registered in
``prereg/hypotheses_2026-12.md``. Every configuration evaluated is appended to
the trial registry so the deflated Sharpe uses the logged trial count.
"""

from __future__ import annotations

import hashlib
import json
import math
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from . import config
from . import french as fr
from . import stats as st
from .bootstrap import paired_gap
from .candidates import realized_vol as rv_mod
from .candidates import shrinkage as sh_mod
from .data import MarketData, load_market_data
from .engine import run_backtest
from .evaluate import matched_blend
from .metrics import summarize
from .registry import TrialRegistry
from .rubric import Evidence, judge

FEE = 0.0015
DRAG = {"value": 0.0030, "profitability": 0.0030, "momentum": 0.0100}
ST_RATE, LT_RATE = 0.22, 0.15


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def msummary(r: pd.Series, rf: pd.Series) -> dict:
    """Monthly-return summary (annualised with 12)."""
    r = r.dropna()
    rf = rf.reindex(r.index).fillna(0.0)
    ex = r - rf
    wealth = (1 + r).cumprod()
    dd = wealth / np.maximum.accumulate(np.concatenate([[1.0], wealth.to_numpy()]))[1:] - 1
    return {"start": str(r.index[0].date()), "end": str(r.index[-1].date()), "months": int(len(r)),
            "cagr": float(wealth.iloc[-1] ** (12 / len(r)) - 1), "volatility": float(r.std() * math.sqrt(12)),
            "excess_sharpe": float(ex.mean() / ex.std() * math.sqrt(12)), "max_drawdown": float(dd.min())}


def _hash_bytes(*blobs: bytes) -> str:
    h = hashlib.sha256()
    for b in blobs:
        h.update(b)
    return h.hexdigest()[:16]


def _dsr(active: pd.Series, n_trials: int, ppy: int) -> float:
    return st.deflated_sharpe(active.dropna().to_numpy(), max(n_trials, 1), periods_per_year=ppy)["dsr"]


def _hilo(df: pd.DataFrame, hi: str, lo: str) -> pd.Series:
    return 0.5 * (df[f"SMALL {hi}"] + df[f"BIG {hi}"]) - 0.5 * (df[f"SMALL {lo}"] + df[f"BIG {lo}"])


class FrenchData:
    def __init__(self, cache: Path):
        self.cache = Path(cache)
        self.ff3 = fr.load(fr.FF3_MONTHLY, cache)
        self.fac_m = fr.factors(cache, "monthly")
        self.fac_d = fr.factors(cache, "daily")
        self.mom = fr.load(fr.MOM_MONTHLY, cache)
        self.bm_vw = fr.load(fr.SIZE_BM_6, cache, "Average Value Weighted Returns -- Monthly")
        self.bm_ew = fr.load(fr.SIZE_BM_6, cache, "Average Equal Weighted Returns -- Monthly")
        self.op_vw = fr.load(fr.SIZE_OP_6, cache, "Average Value Weighted Returns -- Monthly")
        self.op_ew = fr.load(fr.SIZE_OP_6, cache, "Average Equal Weighted Returns -- Monthly")
        self.pr_vw = fr.load(fr.SIZE_MOM_6, cache, "Average Value Weighted Returns -- Monthly")
        self.pr_ew = fr.load(fr.SIZE_MOM_6, cache, "Average Equal Weighted Returns -- Monthly")
        self.market = (self.ff3["Mkt-RF"] + self.ff3["RF"]).rename("market")
        self.rf = self.ff3["RF"]
        blobs = [fr.fetch(n, cache) for n in (fr.FF3_MONTHLY, fr.FF5_MONTHLY, fr.FF5_DAILY, fr.MOM_MONTHLY,
                                               fr.MOM_DAILY, fr.SIZE_BM_6, fr.SIZE_OP_6, fr.SIZE_MOM_6)]
        self.hash = _hash_bytes(*blobs)
        self.last = str(self.market.index[-1].date())


# ---------------------------------------------------------------------------
# Calibration
# ---------------------------------------------------------------------------
def calibration(f: FrenchData, md: MarketData) -> dict:
    out = {}
    ff5 = fr.load(fr.FF5_MONTHLY, f.cache)
    pairs = {"UMD": (_hilo(f.pr_vw, "HiPRIOR", "LoPRIOR"), f.mom.iloc[:, 0]),
             "HML": (_hilo(f.bm_vw, "HiBM", "LoBM"), f.ff3["HML"]),
             "RMW": (_hilo(f.op_vw, "HiOP", "LoOP"), ff5["RMW"])}
    for name, (mine, pub) in pairs.items():
        j = pd.concat([mine, pub], axis=1).dropna()
        diff = (j.iloc[:, 0] - j.iloc[:, 1]).abs()
        out[name] = {"months": int(len(j)), "corr": float(j.corr().iloc[0, 1]),
                     "median_abs_diff": float(diff.median()), "max_abs_diff": float(diff.max()),
                     "passed": bool(j.corr().iloc[0, 1] > 0.995 and diff.median() < 0.0005)}
    spy_m = (1 + md.close["SPY"].pct_change()).groupby(pd.Grouper(freq="ME")).prod() - 1
    j = pd.concat([spy_m.rename("spy"), f.market], axis=1).dropna()
    j = j[j.index >= "1999-01-31"]
    out["SPY_vs_market"] = {"months": int(len(j)), "corr": float(j.corr().iloc[0, 1]),
                            "mean_annual_diff": float((j["spy"] - j["market"]).mean() * 12),
                            "passed": bool(j.corr().iloc[0, 1] > 0.98)}
    out["passed"] = all(v["passed"] for v in out.values() if isinstance(v, dict))
    return out


# ---------------------------------------------------------------------------
# H1, H2, H11: factor tilts from French portfolios
# ---------------------------------------------------------------------------
def _tilts(f: FrenchData, cost_mult: float = 1.0) -> dict[str, pd.Series]:
    m = 1.0 / 12
    return {"value": f.bm_vw["BIG HiBM"] - (FEE + DRAG["value"] * cost_mult) * m,
            "profitability": f.op_vw["BIG HiOP"] - (FEE + DRAG["profitability"] * cost_mult) * m,
            "momentum": f.pr_vw["BIG HiPRIOR"] - (FEE + DRAG["momentum"] * cost_mult) * m}


def register_tilt_family(f: FrenchData, reg: TrialRegistry) -> None:
    """Log every H1/H2 configuration before any of them is judged, so the deflated Sharpe sees them all."""
    reg.record("H1_H2_factor_tilts", "H1_profitability_tilt",
               {"portfolio": "BIG HiOP VW", "fee": FEE, "drag": DRAG["profitability"]}, {}, f.hash, kind="confirmatory")
    for w in [w for w in product(np.arange(0, 1.01, 0.25), repeat=3) if abs(sum(w) - 1) < 1e-9]:
        reg.record("H1_H2_factor_tilts", "blend_" + "_".join(f"{x:.2f}" for x in w),
                   {"weights": dict(zip(("value", "profitability", "momentum"), map(float, w)))}, {}, f.hash,
                   kind="exploratory")
    reg.record("H1_H2_factor_tilts", "H2_equal_composite", {"weights": "1/3 each"}, {}, f.hash, kind="confirmatory")


TILT_FAMILY_SIZE = 17   # H1 config + 15 grid blends + equal composite (used when trials are not logged)


def h1(f: FrenchData, reg: TrialRegistry, log: bool) -> dict:
    tilts, tilts2 = _tilts(f), _tilts(f, 2.0)
    r, r2 = tilts["profitability"].dropna(), tilts2["profitability"].dropna()
    mkt = f.market.reindex(r.index)
    active, active2 = r - mkt, r2 - mkt
    ex = float(active.mean() * 12)
    post = active[active.index >= "2013-01-01"]
    pre = active[active.index < "2013-01-01"]
    s, sm = msummary(r, f.rf), msummary(mkt, f.rf)
    attr = fr.attribution(r, f.fac_m, "FF5+Mom", periods_per_year=12)
    ew = f.op_ew["BIG HiOP"].reindex(r.index) - (FEE + DRAG["profitability"]) / 12
    n = reg.n_trials("H1_H2_factor_tilts") if log else TILT_FAMILY_SIZE
    primary = ex > 0 and s["max_drawdown"] >= sm["max_drawdown"]
    ev = Evidence(net_excess_return=ex, net_excess_return_2x_costs=float(active2.mean() * 12),
                  primary_metric_passed=primary, dsr=_dsr(active, n, 12), pbo=None,
                  alpha_t_ff5_mom=attr["alpha_t"],
                  stable_subperiods=bool(pre.mean() > 0 and post.mean() > 0),
                  notes=["PBO is computed for the tilt family in H2"])
    return {"strategy": s, "market": sm, "excess_annual": ex, "excess_t_nw": st.newey_west_tstat(active.to_numpy()),
            "excess_pre_2013": float(pre.mean() * 12), "excess_post_2013": float(post.mean() * 12),
            "excess_equal_weighted": float((ew - mkt).mean() * 12), "attribution": attr,
            "dsr": ev.dsr, "n_trials": n, "rubric": judge(ev), "evidence": ev.__dict__}


def h2(f: FrenchData, reg: TrialRegistry, log: bool) -> dict:
    tilts = pd.DataFrame(_tilts(f)).dropna()
    tilts2 = pd.DataFrame(_tilts(f, 2.0)).dropna()
    mkt = f.market.reindex(tilts.index)
    grid = [w for w in product(np.arange(0, 1.01, 0.25), repeat=3) if abs(sum(w) - 1) < 1e-9]
    cols = {}
    for w in grid:
        name = "blend_" + "_".join(f"{x:.2f}" for x in w)
        cols[name] = tilts.to_numpy() @ np.array(w)
    grid_df = pd.DataFrame(cols, index=tilts.index)
    comp = tilts.mean(axis=1)
    comp2 = tilts2.mean(axis=1)
    singles = {k: msummary(tilts[k], f.rf) for k in tilts}
    cs = msummary(comp, f.rf)
    best_single_sharpe = max(v["excess_sharpe"] for v in singles.values())
    primary = all(cs["max_drawdown"] > v["max_drawdown"] for v in singles.values()) and \
        cs["excess_sharpe"] >= best_single_sharpe - 0.10
    pbo = st.pbo_cscv(grid_df.sub(mkt, axis=0).to_numpy(), n_blocks=10)
    w26 = tilts.index[(tilts.index >= "2026-06-01")]

    def window_dd(x):
        w = (1 + x.loc[w26]).cumprod()
        return float((w / np.maximum.accumulate(np.concatenate([[1.0], w.to_numpy()]))[1:] - 1).min()) if len(w) else float("nan")
    dd26 = {"composite": window_dd(comp), "momentum": window_dd(tilts["momentum"])}
    n = reg.n_trials("H1_H2_factor_tilts") if log else TILT_FAMILY_SIZE
    active = comp - mkt
    ev = Evidence(net_excess_return=float(active.mean() * 12),
                  net_excess_return_2x_costs=float((comp2 - mkt.reindex(comp2.index)).mean() * 12),
                  primary_metric_passed=primary, dsr=_dsr(active, n, 12), pbo=pbo["pbo"],
                  alpha_t_ff5_mom=fr.attribution(comp, f.fac_m, "FF5+Mom", periods_per_year=12)["alpha_t"],
                  stable_subperiods=bool(dd26["composite"] > dd26["momentum"]) if len(w26) else None)
    return {"composite": cs, "singles": singles, "market": msummary(mkt, f.rf), "pbo": pbo,
            "drawdown_2026_jun_sep": dd26, "corr": tilts.corr().round(3).to_dict(), "n_trials": n,
            "dsr": ev.dsr, "rubric": judge(ev), "evidence": ev.__dict__}


def h11(f: FrenchData) -> dict:
    lo = "2023-01-01"
    out = {}
    for label, vw, ew, hi, low in (("value", f.bm_vw, f.bm_ew, "HiBM", "LoBM"),
                                   ("profitability", f.op_vw, f.op_ew, "HiOP", "LoOP"),
                                   ("momentum", f.pr_vw, f.pr_ew, "HiPRIOR", "LoPRIOR")):
        a, b = vw[vw.index >= lo], ew[ew.index >= lo]
        ann = lambda x: float((1 + x).prod() ** (12 / len(x)) - 1)  # noqa: E731
        out[label] = {"big_hi_vw": ann(a[f"BIG {hi}"]), "big_hi_ew": ann(b[f"BIG {hi}"]),
                      "spread_vw": float(_hilo(a, hi, low).mean() * 12), "spread_ew": float(_hilo(b, hi, low).mean() * 12)}
        out[label]["material"] = bool(abs(out[label]["big_hi_vw"] - out[label]["big_hi_ew"]) > 0.03 or
                                      abs(out[label]["spread_vw"] - out[label]["spread_ew"]) > 0.03)
    out["window"] = f"{lo} to {f.last}"
    out["limitation"] = "top-10 exclusion needs stock-level data; only weighting sensitivity is tested"
    return out


# ---------------------------------------------------------------------------
# H3: trend / cash overlay on the 1926+ market
# ---------------------------------------------------------------------------
def trend_overlay(mkt: pd.Series, rf: pd.Series, lookback: int = 10, cost: float = config.COST_PER_SIDE) -> pd.DataFrame:
    idx_level = (1 + mkt).cumprod()
    sig = (idx_level > idx_level.rolling(lookback).mean()).astype(float)
    sig[idx_level.rolling(lookback).mean().isna()] = np.nan
    pos = sig.shift(1)                                 # decided at month-end t, held in t+1
    switch = pos.diff().abs().fillna(0.0)
    r = pos * mkt + (1 - pos) * rf - switch * cost
    return pd.DataFrame({"r": r, "pos": pos}).dropna()


def after_tax_trend(mkt: pd.Series, rf: pd.Series, pos: pd.Series) -> float:
    """Terminal wealth multiple after tax: gains taxed at each exit (22% <=12 months, else 15%);
    T-bill interest taxed yearly at 22%."""
    w, basis, months_in = 1.0, None, 0
    for d in pos.index:
        if pos[d] == 1.0:
            if basis is None:
                basis, months_in = w, 0
            w *= 1 + mkt[d]
            months_in += 1
        else:
            if basis is not None:
                gain = w - basis
                w -= max(gain, 0.0) * (ST_RATE if months_in <= 12 else LT_RATE)
                basis = None
            w *= 1 + rf[d] * (1 - ST_RATE)
    if basis is not None:
        w -= max(w - basis, 0.0) * (ST_RATE if months_in <= 12 else LT_RATE)
    return w


def h3(f: FrenchData, reg: TrialRegistry, log: bool) -> dict:
    mkt, rf = f.market, f.rf
    base = trend_overlay(mkt, rf, 10)
    r, pos = base["r"], base["pos"]
    m = mkt.reindex(r.index)
    rfx = rf.reindex(r.index)
    w_eq = float(pos.mean())
    blend_eq = w_eq * m + (1 - w_eq) * rfx
    w_vol = float(r.std() / m.std())
    blend_vol = w_vol * m + (1 - w_vol) * rfx
    s, se, sv = msummary(r, rf), msummary(blend_eq, rf), msummary(blend_vol, rf)
    gap = s["excess_sharpe"] - se["excess_sharpe"]
    primary = s["max_drawdown"] > se["max_drawdown"] and gap >= -0.10
    sens = {}
    for lb in range(6, 13):
        t = trend_overlay(mkt, rf, lb)
        we = t["pos"].mean()
        b = we * mkt.reindex(t.index) + (1 - we) * rf.reindex(t.index)
        ts, bs = msummary(t["r"], rf), msummary(b, rf)
        sens[lb] = {"dd_gap": ts["max_drawdown"] - bs["max_drawdown"], "sharpe_gap": ts["excess_sharpe"] - bs["excess_sharpe"]}
        if log:
            reg.record("H3_trend", f"trend_{lb}m", {"lookback_months": lb}, sens[lb], f.hash,
                       kind="confirmatory" if lb == 10 else "exploratory")
    crises = {"1929-1932": ("1929-09-01", "1932-12-31"), "2007-2009": ("2007-10-01", "2009-03-31")}
    excl = {}
    for name, (a, b_) in crises.items():
        keep = ~((r.index >= a) & (r.index <= b_))
        excl[name] = msummary(r[keep], rf)["max_drawdown"] - msummary(blend_eq[keep], rf)["max_drawdown"]
    boot = paired_gap(r.to_numpy(), blend_eq.to_numpy(), rfx.to_numpy(), samples=2000, mean_block=12,
                      periods_per_year=12)
    # pre-registered: falsified if the drawdown edge disappears without one crisis, or under most look-backs
    robust = all(v > 0 for v in excl.values()) and sum(v["dd_gap"] > 0 for v in sens.values()) >= 4
    n = reg.n_trials("H3_trend") if log else 7
    ev = Evidence(net_excess_return=float((r - rfx).mean() * 12),
                  net_excess_return_2x_costs=float((trend_overlay(mkt, rf, 10, 2 * config.COST_PER_SIDE)["r"]
                                                    - rfx).mean() * 12),
                  primary_metric_passed=primary and robust, dsr=_dsr(r - blend_eq, n, 12),
                  pbo=None,
                  stable_neighbourhood=bool(sum(v["dd_gap"] > 0 for v in sens.values()) >= 5),
                  stable_subperiods=bool(all(v > 0 for v in excl.values())),
                  notes=["net excess is versus T-bills; the relative claim is judged by the primary metric",
                         "primary metric includes the pre-registered crisis-removal and look-back robustness"])
    bh_after = after_tax_trend(mkt, rf, pd.Series(1.0, index=r.index))
    return {"primary_point_estimate": bool(primary), "robust": bool(robust),
            "strategy": s, "blend_equity_matched": se, "blend_vol_matched": sv, "equity_weight": w_eq,
            "vol_matched_weight": w_vol, "sharpe_gap": gap, "lookback_sensitivity": sens,
            "drawdown_gap_excluding_crisis": excl, "bootstrap": boot,
            "after_tax_multiple": {"trend": after_tax_trend(mkt, rf, pos), "buy_and_hold": bh_after,
                                   "pretax_trend": float((1 + r).prod()), "pretax_buy_hold": float((1 + m).prod())},
            "switches_per_year": float(pos.diff().abs().sum() / (len(pos) / 12)), "n_trials": n,
            "dsr_vs_blend": ev.dsr, "rubric": judge(ev), "evidence": ev.__dict__}


# ---------------------------------------------------------------------------
# H4 (+H8 baseline): volatility timing on SPY
# ---------------------------------------------------------------------------
def h4(md: MarketData, reg: TrialRegistry, log: bool) -> dict:
    spy = md.subset(["SPY"])
    rv = rv_mod.realized_variance(spy)
    fc = {"naive": rv_mod.forecast_naive(rv), "ewma": rv_mod.forecast_ewma(spy), "har": rv_mod.forecast_har(rv),
          "garch": rv_mod.forecast_garch(spy)}
    losses = rv_mod.evaluate_forecasts(rv, fc, start="2002-01-01")
    out = {"forecast_losses": losses.round(6).to_dict(orient="index"),
           "forecast_window": f"{losses.attrs['start']} to {losses.attrs['end']}"}
    results = {}
    for name in ("har", "garch"):
        ann = np.sqrt(fc[name] * config.PERIODS_PER_YEAR)
        w = np.floor((config.VOL_TARGET_ANNUAL / ann).clip(upper=1.0) / config.VOL_SCALE_STEP + 1e-9) * config.VOL_SCALE_STEP
        dec = pd.DataFrame({"SPY": w}).where(w.notna())
        dec = dec[dec.index >= "2002-01-01"]
        # a SPY/cash allocation (as pre-registered: weight up to 1); the 50% cap governs the trading book
        res = run_backtest(spy, dec.reindex(spy.index), f"H4_{name}", max_weight=1.0)
        eq_w = float(res.equity_weight.mean())
        blend = matched_blend(md, eq_w, res.returns.index[0])
        cash = md.cash_return.reindex(res.returns.index).fillna(0.0)
        boot = paired_gap(res.returns.to_numpy(), blend.returns.to_numpy(), cash.to_numpy())
        s, b = summarize(res.returns, md.cash_return, res.equity_weight, res.traded, res.costs), summarize(blend.returns, md.cash_return)
        gamma = 4.0
        ce = lambda x: float(x.mean() * 252 - gamma / 2 * x.var() * 252)  # noqa: E731
        results[name] = {"strategy": s, "matched_blend": b, "bootstrap": boot,
                         "ce_gain_gamma4": ce(res.returns) - ce(blend.returns),
                         "diff": (res.returns - blend.returns).to_numpy()}
        if log:
            reg.record("H4_vol_timing", f"spy_{name}_overlay", {"forecaster": name, "target": config.VOL_TARGET_ANNUAL},
                       {"sharpe": s["excess_sharpe"], "blend_sharpe": b["excess_sharpe"]}, md.meta.get("data_hash"),
                       kind="confirmatory" if name == "har" else "exploratory")
    diff = np.column_stack([results[k].pop("diff") for k in ("har", "garch")])
    out["spa_vs_constant_mix"] = st.hansen_spa(diff, samples=1000, seed=1)
    out["overlays"] = results
    har = results["har"]
    n = reg.n_trials("H4_vol_timing") if log else 2
    cash_h = md.cash_return.reindex(spy.index).fillna(0.0)
    ev = Evidence(net_excess_return=har["strategy"]["cagr"] - float((1 + cash_h[cash_h.index >= "2002-01-01"]).prod()
                                                                   ** (252 / max((cash_h.index >= "2002-01-01").sum(), 1)) - 1),
                  primary_metric_passed=bool(har["bootstrap"]["prob_sharpe_gap_above_0"] >= 0.95),
                  dsr=None, pbo=None,
                  notes=["primary metric: bootstrap P(Sharpe gap > 0) >= 0.95"])
    out["rubric"] = judge(ev)
    out["n_trials"] = n
    return out


# ---------------------------------------------------------------------------
# H5: risk-based allocation across the ETFs vs 1/N
# ---------------------------------------------------------------------------
def erc_weights(cov: np.ndarray) -> np.ndarray:
    """Equal risk contribution (Spinu 2013 convex form): min 1/2 w'Sw - (1/n) sum log w."""
    from scipy.optimize import minimize
    n = cov.shape[0]
    c = cov / np.trace(cov) * n            # ERC weights are scale-invariant; rescale for the solver
    res = minimize(lambda w: 0.5 * w @ c @ w - np.sum(np.log(w)) / n, np.full(n, 1 / n),
                   jac=lambda w: c @ w - 1 / (n * w), bounds=[(1e-9, None)] * n, method="L-BFGS-B",
                   options={"ftol": 1e-15, "gtol": 1e-12, "maxiter": 1000})
    w = res.x / res.x.sum()
    return w


def allocation_targets(md: MarketData, method: str, window: int = 252) -> pd.DataFrame:
    close = md.close[list(config.UNIVERSE)]
    rets = close.pct_change()
    months = close.index.to_period("M")
    month_end = pd.Series(months, index=close.index) != pd.Series(months, index=close.index).shift(-1)
    out = pd.DataFrame(np.nan, index=close.index, columns=close.columns)
    cur = None
    first = rets.dropna().index[0]
    start_i = close.index.get_loc(first) + window
    for i in range(start_i, len(close)):
        if month_end.iloc[i] or cur is None:
            hist = rets.iloc[i - window + 1: i + 1].to_numpy()
            n = hist.shape[1]
            if method == "equal":
                w = np.full(n, 1 / n)
            elif method == "inverse_vol":
                v = hist[-63:].std(axis=0, ddof=1)
                w = (1 / v) / (1 / v).sum()
            elif method == "erc":
                w = erc_weights(sh_mod.sample_cov(hist))
            elif method == "minvar_sample":
                w = sh_mod.min_variance(sh_mod.sample_cov(hist), cap=config.MAX_WEIGHT)
            elif method == "minvar_lw":
                w = sh_mod.min_variance(sh_mod.ledoit_wolf(hist)[0], cap=config.MAX_WEIGHT)
            else:
                raise ValueError(method)
            w = np.minimum(w, config.MAX_WEIGHT)
            cur = w / w.sum() * min(1.0, w.sum())
        out.iloc[i] = cur
    return out


def h5(md: MarketData, reg: TrialRegistry, log: bool) -> dict:
    methods = ("equal", "inverse_vol", "erc", "minvar_sample", "minvar_lw")
    res = {}
    for m in methods:
        dec = allocation_targets(md, m)
        res[m] = run_backtest(md, dec, f"H5_{m}", rebalance="monthly")   # back to target every month
    common = res["equal"].returns.index
    for m in methods:
        common = common.intersection(res[m].returns.index)
    cash = md.cash_return.reindex(common).fillna(0.0)
    table, diffs = {}, []
    for m in methods:
        r = res[m]
        s = summarize(r.returns.reindex(common), md.cash_return, r.equity_weight, r.traded, r.costs)
        table[m] = s
        if m != "equal":
            diffs.append((r.returns.reindex(common) - res["equal"].returns.reindex(common)).to_numpy())
            table[m]["bootstrap_vs_equal"] = paired_gap(r.returns.reindex(common).to_numpy(),
                                                        res["equal"].returns.reindex(common).to_numpy(),
                                                        cash.to_numpy(), samples=1000)
        if log:
            reg.record("H5_allocation", m, {"method": m, "window": 252, "cap": config.MAX_WEIGHT},
                       {"sharpe": s["excess_sharpe"], "max_drawdown": s["max_drawdown"]}, md.meta.get("data_hash"),
                       kind="confirmatory")
    d = np.column_stack(diffs)
    spa = st.hansen_spa(d, samples=1000, seed=2)
    rw = st.romano_wolf(d, samples=1000, seed=2)
    names = [m for m in methods if m != "equal"]
    better_both = [m for m in names if table[m]["excess_sharpe"] > table["equal"]["excess_sharpe"]
                   and table[m]["max_drawdown"] > table["equal"]["max_drawdown"]]
    cash_cagr = float((1 + cash).prod() ** (252 / len(cash)) - 1)
    ev = Evidence(net_excess_return=max(table[m]["cagr"] for m in names) - cash_cagr,   # vs T-bills
                  primary_metric_passed=bool(spa["p_value"] < 0.05 and better_both), dsr=None, pbo=None,
                  notes=["primary metric: SPA p < 0.05 against 1/N and better Sharpe and drawdown"])
    return {"table": table, "spa": spa, "romano_wolf_rejected": [names[i] for i in rw["rejected"]],
            "better_on_sharpe_and_drawdown": better_both, "rubric": judge(ev),
            "window": f"{common[0].date()} to {common[-1].date()}"}


# ---------------------------------------------------------------------------
# Driver and report
# ---------------------------------------------------------------------------
def run_hypotheses(cache: Path, out: Path, log_trials: bool = True, registry: TrialRegistry | None = None) -> dict:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    reg = registry or TrialRegistry()
    f = FrenchData(cache)
    md = load_market_data(cache)
    res = {"meta": {"french_hash": f.hash, "french_last": f.last, "etf_data_hash": md.meta["data_hash"],
                    "prereg": "prereg/hypotheses_2026-12.md"}}
    res["calibration"] = calibration(f, md)
    if log_trials:
        register_tilt_family(f, reg)
        reg.record("calibration", "rebuild_UMD_HML_RMW", {}, {k: v.get("corr") for k, v in res["calibration"].items()
                                                              if isinstance(v, dict)}, f.hash, kind="calibration")
    res["H1"] = h1(f, reg, log_trials)
    res["H2"] = h2(f, reg, log_trials)
    res["H11"] = h11(f)
    res["H3"] = h3(f, reg, log_trials)
    res["H4"] = h4(md, reg, log_trials)
    res["H5"] = h5(md, reg, log_trials)
    (out / "summary.json").write_text(json.dumps(res, indent=1, default=_jd))
    (out / "REPORT.md").write_text(render(res))
    return res


def _jd(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def _p(x):
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{100 * x:.2f}%"


def _row(name, s):
    return f"| {name} | {_p(s['cagr'])} | {_p(s['volatility'])} | {s['excess_sharpe']:.2f} | {_p(s['max_drawdown'])} |"


def render(r: dict) -> str:
    H = "| Series | CAGR | Volatility | Excess Sharpe | Max drawdown |\n|---|---|---|---|---|"
    c = r["calibration"]
    L = ["# Hypothesis tests H1–H5, H8 baseline, H11 (pre-registered)", "",
         f"Pre-registration: `{r['meta']['prereg']}`. French data through {r['meta']['french_last']} "
         f"(hash `{r['meta']['french_hash']}`); ETF data hash `{r['meta']['etf_data_hash']}`. "
         "Cost drags are assumptions (see the pre-registration). Simulated results; not investment advice.", "",
         "## Calibration: does the pipeline reproduce known answers?", "",
         "| Check | Months | Correlation | Median abs diff | Passed |", "|---|---|---|---|---|"]
    for k in ("UMD", "HML", "RMW"):
        L.append(f"| {k} rebuilt from 6 portfolios vs published | {c[k]['months']} | {c[k]['corr']:.4f} | "
                 f"{c[k]['median_abs_diff'] * 1e4:.2f} bp | {'yes' if c[k]['passed'] else 'no'} |")
    s = c["SPY_vs_market"]
    L += [f"| SPY total return vs French market | {s['months']} | {s['corr']:.4f} | mean diff {_p(s['mean_annual_diff'])}/yr | "
          f"{'yes' if s['passed'] else 'no'} |", ""]

    h = r["H1"]
    L += ["## H1 — long-only profitability tilt (BIG HiOP, value-weighted)", "", H,
          _row("Profitability tilt (net of assumed costs)", h["strategy"]), _row("Market", h["market"]), "",
          f"- Net excess over the market {_p(h['excess_annual'])}/yr (Newey-West t {h['excess_t_nw']:.2f}); "
          f"before 2013 {_p(h['excess_pre_2013'])}, after publication (2013+) {_p(h['excess_post_2013'])}; "
          f"equal-weighted version {_p(h['excess_equal_weighted'])}.",
          f"- FF5+momentum alpha {_p(h['attribution']['alpha_annual'])}/yr (t {h['attribution']['alpha_t']:.2f}); "
          f"RMW loading {h['attribution']['betas']['RMW']:.2f} (t {h['attribution']['t']['RMW']:.1f}).",
          f"- Deflated Sharpe of the active return with {h['n_trials']} logged trials: {h['dsr']:.2f}.",
          f"- **Verdict: {h['rubric']['verdict']}**. " + "; ".join(h["rubric"]["failures"] + h["rubric"]["weaknesses"]), ""]

    h = r["H2"]
    L += ["## H2 — value + profitability + momentum composite (big caps)", "", H,
          _row("Equal-weight composite", h["composite"])]
    for k, v in h["singles"].items():
        L.append(_row(f"{k} alone", v))
    L += [_row("Market", h["market"]), "",
          f"- PBO over the 15-point weight grid: {h['pbo']['pbo']:.2f} ({h['pbo']['n_splits']} splits).",
          f"- 2026 Jun–Sep drawdown: composite {_p(h['drawdown_2026_jun_sep']['composite'])} vs momentum alone "
          f"{_p(h['drawdown_2026_jun_sep']['momentum'])}.",
          f"- **Verdict: {h['rubric']['verdict']}**. " + "; ".join(h["rubric"]["failures"] + h["rubric"]["weaknesses"]), ""]

    h = r["H11"]
    L += [f"## H11 — weighting sensitivity, {h['window']}", "",
          "| Factor | Big-Hi VW | Big-Hi EW | Hi−Lo VW | Hi−Lo EW | Material (>3 pts) |", "|---|---|---|---|---|---|"]
    for k in ("value", "profitability", "momentum"):
        v = h[k]
        L.append(f"| {k} | {_p(v['big_hi_vw'])} | {_p(v['big_hi_ew'])} | {_p(v['spread_vw'])} | {_p(v['spread_ew'])} | "
                 f"{'yes' if v['material'] else 'no'} |")
    L += ["", f"Limitation: {h['limitation']}.", ""]

    h = r["H3"]
    L += ["## H3 — 10-month trend/cash overlay on the US market, 1926+", "", H,
          _row("Trend overlay", h["strategy"]),
          _row(f"Market/T-bill blend at the same equity weight ({h['equity_weight']:.0%})", h["blend_equity_matched"]),
          _row(f"Volatility-matched blend ({h['vol_matched_weight']:.0%} market)", h["blend_vol_matched"]), "",
          f"- Sharpe gap vs the matched blend {h['sharpe_gap']:+.2f}; bootstrap 5–95%: "
          f"{h['bootstrap']['sharpe_gap']['p5']:+.2f} to {h['bootstrap']['sharpe_gap']['p95']:+.2f}; shallower drawdown in "
          f"{_p(h['bootstrap']['prob_shallower_drawdown'])} of resamples.",
          "- Drawdown gap by look-back (months): " + ", ".join(f"{k}: {_p(v['dd_gap'])}" for k, v in h["lookback_sensitivity"].items()) + ".",
          "- Drawdown gap excluding a crisis: " + ", ".join(f"without {k}: {_p(v)}" for k, v in h["drawdown_gap_excluding_crisis"].items()) + ".",
          f"- After tax (22%/15%, taxed at each exit): trend ×{h['after_tax_multiple']['trend']:.1f} vs buy-and-hold "
          f"×{h['after_tax_multiple']['buy_and_hold']:.1f} (pre-tax ×{h['after_tax_multiple']['pretax_trend']:.1f} vs "
          f"×{h['after_tax_multiple']['pretax_buy_hold']:.1f}); {h['switches_per_year']:.1f} switches a year.",
          f"- **Verdict: {h['rubric']['verdict']}**. " + "; ".join(h["rubric"]["failures"] + h["rubric"]["weaknesses"]), ""]

    h = r["H4"]
    L += ["## H4 — volatility timing on SPY (with the H8 forecasting baseline)", "",
          "A SPY/cash allocation test (SPY weight up to 100%, as pre-registered), like the matched blend; "
          "the 50% single-name cap applies to the trading book.", "",
          f"Out-of-sample next-day variance forecasts, {h['forecast_window']} (lower QLIKE is better):", "",
          "| Forecaster | QLIKE | MSE of annualised vol | MZ slope |", "|---|---|---|---|"]
    for k, v in h["forecast_losses"].items():
        L.append(f"| {k} | {v['qlike']:.4f} | {v['mse_vol_annualised']:.5f} | {v['mz_slope']:.3f} |")
    L += ["", H]
    for k, v in h["overlays"].items():
        L += [_row(f"SPY {k.upper()} overlay", v["strategy"]), _row("  its matched SPY/cash blend", v["matched_blend"])]
    L += ["", "- " + "; ".join(f"{k.upper()}: P(Sharpe gap > 0) {_p(v['bootstrap']['prob_sharpe_gap_above_0'])}, "
                               f"certainty-equivalent gain (γ=4) {_p(v['ce_gain_gamma4'])}/yr" for k, v in h["overlays"].items()) + ".",
          f"- Hansen SPA against the constant mix: p = {h['spa_vs_constant_mix']['p_value']:.3f}.",
          f"- **Verdict: {h['rubric']['verdict']}**. " + "; ".join(h["rubric"]["failures"] + h["rubric"]["weaknesses"]), ""]

    h = r["H5"]
    L += [f"## H5 — risk-based allocation across the 10 ETFs vs 1/N, {h['window']}", "",
          "| Method | CAGR | Volatility | Excess Sharpe | Max drawdown | Turnover/yr |", "|---|---|---|---|---|---|"]
    for k, v in h["table"].items():
        L.append(f"| {k} | {_p(v['cagr'])} | {_p(v['volatility'])} | {v['excess_sharpe']:.2f} | {_p(v['max_drawdown'])} | "
                 f"{_p(v['turnover_one_way_per_year'])} |")
    L += ["", f"- Hansen SPA vs 1/N p = {h['spa']['p_value']:.3f}; Romano-Wolf rejections: {h['romano_wolf_rejected'] or 'none'}; "
          f"better on both Sharpe and drawdown: {h['better_on_sharpe_and_drawdown'] or 'none'}.",
          f"- **Verdict: {h['rubric']['verdict']}**. " + "; ".join(h["rubric"]["failures"] + h["rubric"]["weaknesses"]), ""]
    return "\n".join(L)
