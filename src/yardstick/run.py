"""End-to-end run: PRIMARY, matched blend, ablations and candidates."""

from __future__ import annotations

import datetime as dt
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from . import config
from .candidates import codms as codms_mod
from .candidates import pairs as pairs_mod
from .candidates import realized_vol as rv_mod
from .candidates import shrinkage as sh_mod
from .data import MarketData
from .engine import run_backtest
from .evaluate import buy_and_hold, compare_pair, compare_to_matched_blend, stats, subperiods
from .metrics import extended_metrics, summarize
from . import robustness
from .report import render_markdown
from .signals import trend_momentum_targets


def _log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def run_all(md: MarketData, samples: int = config.BOOTSTRAP_SAMPLES,
            ablation_samples: int = 500, with_candidates: bool = True, with_robustness: bool = True) -> dict:
    if config.PRIMARY.fingerprint() != config.PRIMARY_FINGERPRINT:
        raise RuntimeError("PRIMARY has changed since it was frozen; add an ablation instead")
    out: dict = {"meta": {**md.meta, "primary_fingerprint": config.PRIMARY_FINGERPRINT,
                          "run_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                          "primary_rule": config.PRIMARY.__dict__ | {"universe": list(config.PRIMARY.universe)},
                          "cost_per_side": config.COST_PER_SIDE, "max_weight": config.MAX_WEIGHT,
                          "bootstrap": {"samples": samples, "mean_block": config.BOOTSTRAP_MEAN_BLOCK,
                                        "seed": config.BOOTSTRAP_SEED}}}
    returns: dict[str, pd.Series] = {}

    _log("PRIMARY")
    prim_dec = trend_momentum_targets(md.close, config.PRIMARY)
    prim = run_backtest(md, prim_dec, "PRIMARY")
    cmp_ = compare_to_matched_blend(md, prim, samples=samples)
    start = prim.returns.index[0]
    spy = buy_and_hold(md, "SPY", start)
    cash_r = md.cash_return.reindex(prim.returns.index).fillna(0.0)
    out["primary"] = {
        "strategy": cmp_.strategy_stats,
        "matched_blend": cmp_.blend_stats,
        "spy_buy_hold": stats(spy, md),
        "cash": summarize(cash_r, md.cash_return),
        "bootstrap": cmp_.bootstrap,
        "verdict": cmp_.verdict,
        "subperiods": subperiods(prim, cmp_.blend, md),
        "holdings_share": prim.weights.drop(columns="CASH").gt(0).mean().round(3).to_dict(),
        "extended": extended_metrics(prim.returns, md.cash_return, benchmark=cmp_.blend.returns,
                                     weights=prim.weights, n_trials=1 + len(config.ABLATIONS) + 3),
        "extended_blend": extended_metrics(cmp_.blend.returns, md.cash_return),
    }
    if with_robustness:
        _log("robustness panel: PRIMARY")
        out["primary"]["robustness"] = robustness.panel(md)
    returns.update({"PRIMARY": prim.returns, "matched_blend": cmp_.blend.returns,
                    "SPY": spy.returns, "cash": cash_r})

    _log("ablations")
    abl = []
    for rule in config.ABLATIONS:
        dec = trend_momentum_targets(md.close, rule)
        res = run_backtest(md, dec, rule.name, start=start)
        c = compare_to_matched_blend(md, res, samples=ablation_samples)
        abl.append({"name": rule.name, "strategy": c.strategy_stats, "matched_blend": c.blend_stats,
                    "verdict": c.verdict, "bootstrap": c.bootstrap})
        returns[rule.name] = res.returns
    out["ablations"] = abl

    if with_candidates:
        out["candidates"] = {}
        _log("candidate: realised volatility")
        rv = rv_mod.realized_variance(md)
        fc = {"naive": rv_mod.forecast_naive(rv), "ewma": rv_mod.forecast_ewma(md),
              "har": rv_mod.forecast_har(rv)}
        losses = rv_mod.evaluate_forecasts(rv, fc, start=start)
        dec = rv_mod.vol_overlay_targets(prim_dec, fc["har"])
        res = run_backtest(md, dec, "C1_PRIMARY_har_vol_overlay", start=start)
        out["candidates"]["C1_vol_overlay"] = _candidate_block(md, res, prim, samples)
        if with_robustness:
            _log("robustness panel: C1")
            har = fc["har"]
            out["candidates"]["C1_vol_overlay"]["robustness"] = robustness.panel(
                md, transform=lambda d: rv_mod.vol_overlay_targets(d, har))
        out["candidates"]["C1_vol_overlay"]["forecast_losses"] = {
            "table": losses.round(6).to_dict(orient="index"), **losses.attrs}
        returns[res.name] = res.returns

        _log("candidate: cointegrated pairs (long-only)")
        dec = pairs_mod.pairs_targets(md.close, start_after=start - pd.Timedelta(days=1))
        flog = dec.attrs.get("formation_log", [])
        res = run_backtest(md, dec, "C2_pairs_long_only", start=start)
        block = _candidate_block(md, res, prim, samples)
        sig = np.array([f["significant"] for f in flog])
        block["formation"] = {"windows": len(flog), "mean_significant": float(sig.mean()) if len(sig) else 0.0,
                              "expected_by_chance": flog[0]["expected_by_chance"] if flog else None,
                              "share_windows_above_chance": float(np.mean(sig > flog[0]["expected_by_chance"])) if flog else None,
                              "most_frequent_pairs": pd.Series([p for f in flog for p in f["pairs"]]).value_counts().head(8).to_dict()}
        out["candidates"]["C2_pairs"] = block
        returns[res.name] = res.returns

        _log("candidate: Ledoit-Wolf shrinkage")
        dec = sh_mod.shrinkage_minvar_targets(prim_dec, md.close)
        res = run_backtest(md, dec, "C3_PRIMARY_lw_minvar_sleeve", start=start)
        block = _candidate_block(md, res, prim, samples)
        delta = dec.attrs.get("shrinkage_intensity")
        block["mean_shrinkage_intensity"] = float(delta.mean()) if delta is not None and len(delta) else None
        block["covariance_oos_test"] = sh_mod.covariance_oos_test(md.close, start=start).round(5).to_dict(orient="records")
        out["candidates"]["C3_shrinkage"] = block
        returns[res.name] = res.returns

        _log("external comparison: CODMS (ported, not a candidate)")
        ext = codms_mod.comparison(md, start, samples=samples)
        returns["CODMS_ported"] = ext.pop("_returns")
        out["external"] = {"CODMS": ext}

    out["_returns"] = pd.DataFrame(returns)
    return out


def _candidate_block(md: MarketData, res, prim, samples: int) -> dict:
    c = compare_to_matched_blend(md, res, samples=samples)
    vs = compare_pair(md, res, prim, samples=samples)
    common = res.returns.index.intersection(prim.returns.index)
    return {"strategy": c.strategy_stats, "matched_blend": c.blend_stats, "verdict": c.verdict,
            "bootstrap_vs_blend": c.bootstrap, "bootstrap_vs_primary": vs,
            "primary_same_dates": summarize(prim.returns.reindex(common), md.cash_return,
                                            prim.equity_weight, prim.traded, prim.costs)}


def write_outputs(result: dict, out_dir: Path) -> dict[str, Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rets = result.pop("_returns")
    paths = {
        "json": out_dir / "summary.json",
        "markdown": out_dir / "report.md",
        "returns": out_dir / "daily_returns.csv",
    }
    paths["json"].write_text(json.dumps(result, indent=2, default=_json_default))
    paths["markdown"].write_text(render_markdown(result))
    rets.to_csv(paths["returns"], float_format="%.8f")
    result["_returns"] = rets
    return paths


def _json_default(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, (pd.Timestamp, dt.date)):
        return str(o)
    raise TypeError(type(o))
