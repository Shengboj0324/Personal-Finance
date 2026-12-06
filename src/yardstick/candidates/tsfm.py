"""H8: zero-shot time-series foundation model (Chronos-Bolt) vs HAR-RV for next-day variance.

Pre-registered in ``prereg/H8_tsfm.md``. Every choice below (model, context
length, input transform, point-forecast mapping, windows, pass rule) is fixed
there. Change it only with a new pre-registration.

Design
------
* The model is a *quantile predictor*: a callable mapping a float array of
  contexts, shape (batch, length) with NaN for missing values, to the nine
  predicted quantiles (0.1, ..., 0.9) of the next value, shape (batch, 9).
  ``chronos_predictor`` wraps the real model. Tests pass a mock, so the suite
  never needs torch or the weights.
* ``forecast_tsfm`` builds each context from ``rv`` at positions <= t only.
  The forecast made at close t is indexed by t and scored against ``rv[t+1]``,
  the same convention as ``realized_vol.forecast_har``.
* ``compare`` scores the TSFM against each baseline with per-day QLIKE and MSE
  losses and a Diebold-Mariano test (``stats.diebold_mariano``), then applies
  the pre-registered verdict rule.
* ``leakage_probe`` regresses the loss gap on a post-cutoff dummy (HAC).
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from .. import stats as st

# ---------------------------------------------------------------------------
# Pre-registered constants (prereg/H8_tsfm.md)
# ---------------------------------------------------------------------------
MODEL_ID = "amazon/chronos-bolt-small"
MODEL_REVISION = "772f3d25d38aec6d914c8949dab4462e2d46f5d8"
MODEL_SHA256 = {
    "model.safetensors": "06a6a19bbe74bc10a9cd193bd4bf2bf638ae07f7e0d51653ae7ab8ea968a21dd",
    "config.json": "9ca0ebbe049ccebacb0546361e8aa728f0cf104cd18d1838d78d296aa317bd21",
}
DEFAULT_MODEL_DIR = Path(os.environ.get("YARDSTICK_MODEL_DIR",
                                        Path.home() / ".cache" / "yardstick-models" / "chronos-bolt-small"))
#: Upper bound on the training cutoff: the weights' Hub commit date.
TRAINING_CUTOFF = "2024-11-13"
TEST_WINDOW = ("2025-01-02", "2026-12-02")
PROBE_MATCHED = ("2023-01-03", "2024-11-12")
PROBE_LONG = ("2005-01-03", "2024-11-12")
CONTEXT = 512
#: A forecast needs at least this share of the context present (400 of 512).
MIN_PRESENT_SHARE = 400 / 512
BATCH = 256
QUANTILES = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)
Z90 = 1.2815515655446004            # standard-normal 0.9 quantile
NI_MARGIN = 1.05                    # non-inferiority margin on mean QLIKE
ALPHA = 0.05

QuantilePredictor = Callable[[np.ndarray], np.ndarray]

#: Point-forecast mappings: name -> (input transform, mapping).
VARIANTS = {
    "tsfm": ("log", "lognormal"),          # primary
    "tsfm_median": ("log", "median"),
    "tsfm_level": ("level", "level_mean"),
}


# ---------------------------------------------------------------------------
# Model loading (real model only; never imported by the tests)
# ---------------------------------------------------------------------------
def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while block := fh.read(chunk):
            h.update(block)
    return h.hexdigest()


def verify_model(model_dir: Path = DEFAULT_MODEL_DIR) -> dict:
    """Check the local weights against the pre-registered SHA-256 values; raise on mismatch."""
    model_dir = Path(model_dir)
    got = {name: sha256_file(model_dir / name) for name in MODEL_SHA256}
    bad = [n for n, h in got.items() if h != MODEL_SHA256[n]]
    if bad:
        raise RuntimeError(f"model files differ from the pre-registered hashes: {bad}")
    return got


def chronos_predictor(model_dir: Path = DEFAULT_MODEL_DIR) -> QuantilePredictor:  # pragma: no cover - needs torch
    import torch
    from chronos import BaseChronosPipeline

    verify_model(model_dir)
    torch.set_num_threads(max(1, (os.cpu_count() or 2) // 2))
    pipe = BaseChronosPipeline.from_pretrained(str(model_dir), device_map="cpu", dtype=torch.float32)

    def predict(contexts: np.ndarray) -> np.ndarray:
        x = torch.tensor(np.asarray(contexts, float), dtype=torch.float32)
        with torch.no_grad():
            q, _ = pipe.predict_quantiles(x, prediction_length=1, quantile_levels=list(QUANTILES))
        return q[:, 0, :].double().numpy()

    return predict


# ---------------------------------------------------------------------------
# Forecasts
# ---------------------------------------------------------------------------
def point_forecast(q: np.ndarray, mapping: str, floor: np.ndarray | None = None) -> np.ndarray:
    """Map predicted quantiles (batch, 9) to a variance forecast."""
    q = np.asarray(q, float)
    if mapping == "lognormal":       # quantiles of log rv -> lognormal mean
        mu = q[:, QUANTILES.index(0.5)]
        sigma = (q[:, QUANTILES.index(0.9)] - q[:, QUANTILES.index(0.1)]) / (2 * Z90)
        return np.exp(mu + 0.5 * np.maximum(sigma, 0.0) ** 2)
    if mapping == "median":          # quantiles of log rv -> exp(median)
        return np.exp(q[:, QUANTILES.index(0.5)])
    if mapping == "level_mean":      # quantiles of rv -> mean of the quantiles, floored positive
        f = q.mean(axis=1)
        return np.maximum(f, floor) if floor is not None else f
    raise ValueError(mapping)


def forecast_tsfm(rv: pd.Series, predictor: QuantilePredictor, dates=None, context: int = CONTEXT,
                  transform: str = "log", mapping: str = "lognormal", batch: int = BATCH,
                  name: str = "tsfm") -> pd.Series:
    """Zero-shot forecast of rv[t+1] made at close t from rv[t-context+1 .. t]; indexed by t.

    ``dates`` restricts the forecast dates (default: all). A date gets no
    forecast if fewer than ``context`` observations precede it, or if under
    ``MIN_PRESENT_SHARE`` of its context is present.
    """
    rv = rv.astype(float)
    vals = rv.to_numpy()
    series = np.log(vals) if transform == "log" else vals.copy()
    series[~np.isfinite(series)] = np.nan
    idx = rv.index
    pos = np.arange(len(idx)) if dates is None else idx.get_indexer(pd.DatetimeIndex(dates))
    if (pos < 0).any():
        raise KeyError("forecast dates not in the rv index")
    min_present = math.ceil(MIN_PRESENT_SHARE * context)
    keep = [p for p in pos if p + 1 >= context and np.isfinite(series[p - context + 1: p + 1]).sum() >= min_present]
    out = np.full(len(idx), np.nan)
    for i in range(0, len(keep), batch):
        chunk = keep[i: i + batch]
        ctx = np.stack([series[p - context + 1: p + 1] for p in chunk])   # positions <= t only
        q = np.asarray(predictor(ctx), float)
        if q.shape != (len(chunk), len(QUANTILES)):
            raise ValueError(f"predictor returned shape {q.shape}")
        q = np.sort(q, axis=1)                                            # guard against crossing
        floor = np.nanmin(np.where(ctx > 0, ctx, np.nan), axis=1) if mapping == "level_mean" else None
        out[chunk] = point_forecast(q, mapping, floor)
    return pd.Series(out, index=idx, name=name)


# ---------------------------------------------------------------------------
# Losses, comparison and verdict
# ---------------------------------------------------------------------------
def qlike(y, f) -> np.ndarray:
    r = np.asarray(y, float) / np.asarray(f, float)
    return r - np.log(r) - 1.0


def mse(y, f) -> np.ndarray:
    return (np.asarray(y, float) - np.asarray(f, float)) ** 2


def aligned(rv: pd.Series, forecasts: dict[str, pd.Series], start=None, end=None) -> pd.DataFrame:
    """Forecasts made at t with the target rv[t+1], on dates where every one of them exists."""
    df = pd.DataFrame(dict(forecasts))
    df["target"] = rv.shift(-1)
    df = df.dropna()
    df = df[(df > 0).all(axis=1)]
    if start is not None:
        df = df[df.index >= pd.Timestamp(start)]
    if end is not None:
        df = df[df.index <= pd.Timestamp(end)]
    return df


def verdict(dm: dict, ni: dict, alpha: float = ALPHA) -> str:
    """Pre-registered order: FAIL, then BEAT, then MATCH, else INCONCLUSIVE."""
    if dm["p_greater"] < alpha:
        return "FAIL"
    if dm["p_less"] < alpha:
        return "BEAT"
    if ni["p_less"] < alpha:
        return "MATCH"
    return "INCONCLUSIVE"


def compare(df: pd.DataFrame, model: str = "tsfm", benchmarks=("har", "garch", "ewma")) -> dict:
    """QLIKE and MSE comparison of ``model`` against each benchmark on the aligned frame ``df``."""
    y = df["target"].to_numpy()
    Lq = {k: qlike(y, df[k].to_numpy()) for k in [model, *benchmarks]}
    Lm = {k: mse(y, df[k].to_numpy()) for k in [model, *benchmarks]}
    out = {"n": int(len(df)), "start": str(df.index[0].date()), "end": str(df.index[-1].date()),
           "mean_qlike": {k: float(v.mean()) for k, v in Lq.items()},
           "mean_mse": {k: float(v.mean()) for k, v in Lm.items()}, "vs": {}}
    for b in benchmarks:
        dm = st.diebold_mariano(Lq[model], Lq[b])
        ni = st.diebold_mariano(Lq[model], Lq[b], margin=NI_MARGIN)
        dm_mse = st.diebold_mariano(Lm[model], Lm[b])
        out["vs"][b] = {"qlike_ratio": float(Lq[model].mean() / Lq[b].mean()), "dm_qlike": dm,
                        "noninferiority_qlike": ni, "verdict": verdict(dm, ni),
                        "mse_ratio": float(Lm[model].mean() / Lm[b].mean()), "dm_mse": dm_mse}
    p2 = np.array([out["vs"][b]["dm_qlike"]["p_two_sided"] for b in benchmarks])
    for b, p in zip(benchmarks, st.adjust_pvalues(p2, "holm")):
        out["vs"][b]["dm_qlike_p_two_sided_holm"] = float(p)
    out["mincer_zarnowitz"] = {k: dict(zip(("slope", "intercept"), map(float, np.polyfit(df[k], y, 1))))
                               for k in [model, *benchmarks]}
    return out


def leakage_probe(df_pre: pd.DataFrame, df_post: pd.DataFrame, model: str = "tsfm", bench: str = "har") -> dict:
    """Regress d_t = QLIKE_model - QLIKE_bench on [1, post] with Bartlett HAC errors.

    A positive, significant ``post`` coefficient means the model's skill relative
    to the benchmark fell after the training cutoff (consistent with memorisation).
    """
    import statsmodels.api as sm
    from scipy import stats as sps

    d = np.concatenate([qlike(df_pre["target"], df_pre[model]) - qlike(df_pre["target"], df_pre[bench]),
                        qlike(df_post["target"], df_post[model]) - qlike(df_post["target"], df_post[bench])])
    post = np.r_[np.zeros(len(df_pre)), np.ones(len(df_post))]
    lags = st.newey_west_lags(len(d))
    fit = sm.OLS(d, sm.add_constant(post)).fit(cov_type="HAC", cov_kwds={"maxlags": lags, "use_correction": False})
    t = float(fit.tvalues[1])
    p_greater = float(1 - sps.norm.cdf(t))
    ratio_pre = float(qlike(df_pre["target"], df_pre[model]).mean() / qlike(df_pre["target"], df_pre[bench]).mean())
    ratio_post = float(qlike(df_post["target"], df_post[model]).mean() / qlike(df_post["target"], df_post[bench]).mean())
    return {"n_pre": int(len(df_pre)), "n_post": int(len(df_post)), "mean_d_pre": float(fit.params[0]),
            "post_shift": float(fit.params[1]), "t_post": t, "p_post_greater": p_greater, "lags": lags,
            "qlike_ratio_pre": ratio_pre, "qlike_ratio_post": ratio_post,
            "flag_memorisation": bool(p_greater < ALPHA and fit.params[1] > 0)}


# ---------------------------------------------------------------------------
# Runner (yardstick h8)
# ---------------------------------------------------------------------------
def run_h8(cache: Path, out_dir: Path, log_trials: bool = True, predictor: QuantilePredictor | None = None,
           md=None, registry=None) -> dict:  # pragma: no cover - exercised end to end on real data
    from .. import config
    from ..data import load_market_data
    from ..registry import TrialRegistry, provenance
    from . import realized_vol as rv_mod

    md = md if md is not None else load_market_data(cache)
    spy = md.subset([config.BENCHMARK])
    rv = rv_mod.realized_variance(spy)
    predictor = predictor or chronos_predictor()
    idx = rv.index
    in_win = lambda w: idx[(idx >= w[0]) & (idx <= w[1])]  # noqa: E731

    base = {"har": rv_mod.forecast_har(rv), "garch": rv_mod.forecast_garch(spy), "ewma": rv_mod.forecast_ewma(spy),
            "naive": rv_mod.forecast_naive(rv)}
    primary_dates = idx[(idx >= PROBE_LONG[0]) & (idx <= TEST_WINDOW[1])]
    tsfm = forecast_tsfm(rv, predictor, primary_dates, name="tsfm")

    test = aligned(rv, {"tsfm": tsfm, **base}, *TEST_WINDOW)
    res = {"meta": {"prereg": "prereg/H8_tsfm.md", "model": MODEL_ID, "revision": MODEL_REVISION,
                    "training_cutoff": TRAINING_CUTOFF, "data_hash": md.meta.get("data_hash"),
                    "context": CONTEXT, "provenance": provenance(md.meta.get("data_hash"))}}
    res["primary"] = compare(test)
    res["primary"]["mean_qlike"]["naive"] = float(qlike(test["target"], test["naive"]).mean())
    res["verdict"] = res["primary"]["vs"]["har"]["verdict"]

    # sub-periods of the test window
    res["subperiods"] = {}
    for label, w in (("2025", ("2025-01-02", "2025-12-31")), ("2026", ("2026-01-01", TEST_WINDOW[1]))):
        res["subperiods"][label] = compare(aligned(rv, {"tsfm": tsfm, **base}, *w))

    # leakage probe
    res["leakage"] = {}
    for label, w in (("matched", PROBE_MATCHED), ("long", PROBE_LONG)):
        pre = aligned(rv, {"tsfm": tsfm, **base}, *w)
        res["leakage"][label] = {"probe": leakage_probe(pre, test), "pre_window": compare(pre)}

    # exploratory variants on the test window
    test_dates = in_win(TEST_WINDOW)
    variants = {}
    for name, (transform, mapping) in VARIANTS.items():
        if name != "tsfm":
            variants[name] = dict(transform=transform, mapping=mapping, context=CONTEXT)
    for ctx in (256, 1024):
        variants[f"tsfm_ctx{ctx}"] = dict(transform="log", mapping="lognormal", context=ctx)
    res["variants"] = {}
    for name, spec in variants.items():
        fc = forecast_tsfm(rv, predictor, test_dates, name=name, **spec)
        c = compare(aligned(rv, {name: fc, **base}, *TEST_WINDOW), model=name)
        res["variants"][name] = {"spec": spec, **c}

    if log_trials:
        reg = registry or TrialRegistry()
        dh = md.meta.get("data_hash")

        def rec(name, spec, c, kind):
            v = c["vs"]["har"]
            reg.record("H8_tsfm", name, {"model": MODEL_ID, "revision": MODEL_REVISION, **spec,
                                         "window": list(TEST_WINDOW)},
                       {"qlike": c["mean_qlike"][name], "qlike_har": c["mean_qlike"]["har"],
                        "qlike_ratio_vs_har": v["qlike_ratio"], "dm_p_greater": v["dm_qlike"]["p_greater"],
                        "dm_p_less": v["dm_qlike"]["p_less"], "ni_p_less": v["noninferiority_qlike"]["p_less"],
                        "verdict_vs_har": v["verdict"], "n": c["n"]}, dh, kind=kind)
        rec("tsfm", {"transform": "log", "mapping": "lognormal", "context": CONTEXT}, res["primary"], "confirmatory")
        for name, v in res["variants"].items():
            rec(name, v["spec"], v, "exploratory")
        res["n_trials"] = reg.n_trials("H8_tsfm")

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "H8_tsfm.json").write_text(json.dumps(res, indent=1, default=_jd))
    (out_dir / "H8_tsfm.md").write_text(render(res))
    return res


def _jd(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.bool_):
        return bool(o)
    return str(o)


def _f(x, d=3):
    return f"{x:.{d}f}"


def _p(x):
    return "<0.001" if x < 0.001 else f"{x:.3f}"


def render(r: dict) -> str:
    p = r["primary"]
    L = ["# H8: zero-shot TSFM vs HAR-RV for next-day SPY variance (pre-registered)", "",
         f"Pre-registration: `{r['meta']['prereg']}`. Model `{r['meta']['model']}` at revision "
         f"`{r['meta']['revision'][:12]}`. Training cutoff (upper bound) {r['meta']['training_cutoff']}. "
         f"Data hash `{r['meta']['data_hash']}`. Generated {dt.date.today().isoformat()}.", "",
         f"## Verdict: **{r['verdict']}**", "",
         f"Test window {p['start']} to {p['end']} ({p['n']} forecasts, all after the cutoff).", "",
         "| Forecaster | Mean QLIKE | QLIKE ÷ TSFM's | Mean MSE (×1e8) | MZ slope |",
         "|---|---|---|---|---|"]
    for k in ("tsfm", "har", "garch", "ewma"):
        L.append(f"| {k} | {_f(p['mean_qlike'][k], 4)} | {_f(p['mean_qlike'][k] / p['mean_qlike']['tsfm'])} | "
                 f"{_f(p['mean_mse'][k] * 1e8)} | {_f(p['mincer_zarnowitz'][k]['slope'], 2)} |")
    L.append(f"| naive | {_f(p['mean_qlike']['naive'], 4)} | | | |")
    L += ["", "Diebold-Mariano on the per-day QLIKE gap d = L(TSFM) − L(benchmark): Bartlett HAC, HLN correction. "
          "Non-inferiority uses a 5% margin.", "",
          "| vs | QLIKE ratio TSFM/bench | DM stat | p (TSFM better) | p (TSFM worse) | Holm p (2-sided) | "
          "Non-inferiority p | MSE ratio | DM-MSE p (2-sided) | Verdict |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for b, v in p["vs"].items():
        L.append(f"| {b} | {_f(v['qlike_ratio'])} | {_f(v['dm_qlike']['stat'], 2)} | {_p(v['dm_qlike']['p_less'])} | "
                 f"{_p(v['dm_qlike']['p_greater'])} | {_p(v['dm_qlike_p_two_sided_holm'])} | "
                 f"{_p(v['noninferiority_qlike']['p_less'])} | {_f(v['mse_ratio'])} | "
                 f"{_p(v['dm_mse']['p_two_sided'])} | {v['verdict']} |")
    L += ["", "Only the row against HAR decides H8. The GARCH and EWMA rows are secondary.", "",
          "## Sub-periods (exploratory)", "",
          "| Period | n | QLIKE ratio vs HAR | DM p (TSFM worse) | Verdict vs HAR | QLIKE ratio vs GARCH |",
          "|---|---|---|---|---|---|"]
    for label, c in r["subperiods"].items():
        h, g = c["vs"]["har"], c["vs"]["garch"]
        L.append(f"| {label} | {c['n']} | {_f(h['qlike_ratio'])} | {_p(h['dm_qlike']['p_greater'])} | {h['verdict']} | "
                 f"{_f(g['qlike_ratio'])} |")
    L += ["", "## Variants (exploratory, test window)", "",
          "| Variant | Spec | Mean QLIKE | QLIKE ratio vs HAR | DM p (worse) | Verdict vs HAR |", "|---|---|---|---|---|---|"]
    for name, c in r["variants"].items():
        h = c["vs"]["har"]
        spec = ", ".join(f"{k}={v}" for k, v in c["spec"].items())
        L.append(f"| {name} | {spec} | {_f(c['mean_qlike'][name], 4)} | {_f(h['qlike_ratio'])} | "
                 f"{_p(h['dm_qlike']['p_greater'])} | {h['verdict']} |")
    L += ["", "## Leakage probe", "",
          "d_t = QLIKE(TSFM) − QLIKE(HAR) is regressed on a constant and a post-cutoff dummy, with Bartlett HAC errors. "
          "A positive, significant shift means the TSFM did relatively worse after its cutoff. That would be "
          "consistent with memorising pre-cutoff data.", "",
          "| Pre-cutoff window | n pre | QLIKE ratio pre | QLIKE ratio post | Shift in mean d | t | p (shift > 0) | Flag |",
          "|---|---|---|---|---|---|---|---|"]
    for label, lk in r["leakage"].items():
        q = lk["probe"]
        w = lk["pre_window"]
        L.append(f"| {label} ({w['start']} to {w['end']}) | {q['n_pre']} | {_f(q['qlike_ratio_pre'])} | "
                 f"{_f(q['qlike_ratio_post'])} | {_f(q['post_shift'], 4)} | {_f(q['t_post'], 2)} | "
                 f"{_p(q['p_post_greater'])} | {'memorisation flag' if q['flag_memorisation'] else 'no flag'} |")
    if "n_trials" in r:
        L += ["", f"Trials logged in family `H8_tsfm`: {r['n_trials']} distinct configurations."]
    return "\n".join(L) + "\n"
