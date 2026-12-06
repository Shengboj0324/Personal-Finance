"""Factor attribution of the yardstick strategies and the H1/H2 tilts (dossier Section 8).

Models: CAPM, FF3+momentum, FF5+momentum (Ken French) and the Hou-Xue-Zhang q and
q5 models (global-q.org). Each regression is OLS of excess returns on the
factors with Newey-West (HAC) errors (``french.attribution``). All models for
one strategy are fitted on the same dates, so differences come from the model,
not the sample.

The rubric's "absorbed by known factors" test is alpha t < ``rubric.ALPHA_T_PASS``.

    PYTHONPATH=src python -m yardstick.attribution  [--returns results/daily_returns.csv]

``results/daily_returns.csv`` is written by ``yardstick run`` (git-ignored; regenerate locally).
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import french as fr
from . import qfactors as qf
from .hypotheses import FrenchData, _tilts
from .registry import TrialRegistry
from .rubric import ALPHA_T_PASS

ROOT = Path(__file__).resolve().parents[2]
MODEL_ORDER = ("CAPM", "FF3+Mom", "FF5+Mom", "q", "q5")
Q_MODELS = ("q", "q5")
FAMILY = "attribution"

# Daily strategies from ``yardstick run`` (column in daily_returns.csv -> label). SPY is a sanity row.
DAILY = {"PRIMARY": "PRIMARY", "matched_blend": "Matched SPY/cash blend",
         "C1_PRIMARY_har_vol_overlay": "C1 HAR vol overlay", "SPY": "SPY buy-and-hold (sanity check)"}


def monthly_tilts(f: FrenchData) -> dict[str, pd.Series]:
    """H1 profitability tilt and H2 equal composite, net of fees and drag, as in ``hypotheses``."""
    t = _tilts(f)
    return {"H1 profitability tilt": t["profitability"].dropna(),
            "H2 composite": pd.DataFrame(t).dropna().mean(axis=1)}


def to_monthly(r: pd.Series) -> pd.Series:
    r = r.dropna()
    m = (1 + r).groupby(pd.Grouper(freq="ME")).prod() - 1
    return m.iloc[1:-1]  # first and last months may be partial


def attribute(r: pd.Series, ff: pd.DataFrame, q: pd.DataFrame, ppy: int) -> dict:
    """All five models on the dates every factor set covers."""
    common = r.dropna().index.intersection(ff.dropna().index).intersection(q.dropna().index)
    r = r.loc[common]
    out = {}
    for m in MODEL_ORDER:
        fac = q if m in Q_MODELS else ff
        res = fr.attribution(r, fac.loc[common], m, periods_per_year=ppy)
        res["absorbed"] = bool(res["alpha_t"] < ALPHA_T_PASS)
        res["negative_alpha"] = bool(res["alpha_t"] <= -ALPHA_T_PASS)
        out[m] = res
    return {"start": str(common[0].date()), "end": str(common[-1].date()), "n": int(len(common)), "models": out}


def reading(a: dict) -> str:
    """The rubric's test, plus a flag for alpha that is significantly negative (also 'absorbed' by the rubric)."""
    if not a["absorbed"]:
        return "**alpha survives**"
    return "absorbed (alpha significantly negative)" if a["negative_alpha"] else "absorbed"


def explained_by(models: dict, model: str = "q5", t_min: float = 2.0) -> list[str]:
    a = models[model]
    sig = [(k, a["betas"][k], a["t"][k]) for k in a["betas"] if abs(a["t"][k]) >= t_min]
    return [f"{k} {b:+.2f} (t {t:.1f})" for k, b, t in sorted(sig, key=lambda x: -abs(x[2]))]


def run(cache: Path, returns_csv: Path, out: Path, log_trials: bool = True,
        registry: TrialRegistry | None = None) -> dict:
    f = FrenchData(cache)
    q_d, q_m = qf.load(cache, "daily"), qf.load(cache, "monthly")
    rets = pd.read_csv(returns_csv, index_col=0, parse_dates=True)
    blob = Path(returns_csv).read_bytes()
    hashes = {"french": f.hash, "qfactors": qf.data_hash(cache),
              "daily_returns": hashlib.sha256(blob).hexdigest()[:16]}
    data_hash = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()[:16]
    res: dict = {"meta": {"hashes": hashes, "data_hash": data_hash, "q_vintage": qf.VINTAGE,
                          "q_last_daily": str(q_d.index[-1].date()), "q_last_monthly": str(q_m.index[-1].date()),
                          "french_last_monthly": f.last, "french_last_daily": str(f.fac_d.index[-1].date()),
                          "returns_csv": str(returns_csv), "alpha_t_pass": ALPHA_T_PASS,
                          "hac": "Newey-West, lags = floor(4 (n/100)^(2/9))"},
                 "strategies": {}}
    for col, label in DAILY.items():
        if col not in rets:
            continue
        r = rets[col]
        res["strategies"][label] = {"freq": "daily", "column": col, **attribute(r, f.fac_d, q_d, 252),
                                    "monthly_check": attribute(to_monthly(r), f.fac_m, q_m, 12)}
    for label, r in monthly_tilts(f).items():
        res["strategies"][label] = {"freq": "monthly", **attribute(r, f.fac_m, q_m, 12)}

    if log_trials:
        reg = registry or TrialRegistry()
        for label, s in res["strategies"].items():
            for m, a in s["models"].items():
                reg.record(FAMILY, f"{label}|{m}|{s['freq']}",
                           {"strategy": label, "model": m, "factors": fr.MODELS[m], "freq": s["freq"],
                            "start": s["start"], "end": s["end"], "hac_lags": a["lags"]},
                           {"alpha_annual": a["alpha_annual"], "alpha_t": a["alpha_t"], "r2": a["r2"],
                            "n": a["n"], "absorbed": a["absorbed"]},
                           data_hash, kind="exploratory",
                           note="diagnostic factor attribution; not a strategy configuration")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(res, indent=1, default=_jd))
    (out / "REPORT.md").write_text(render(res))
    return res


def _jd(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.bool_):
        return bool(o)
    return str(o)


def _loadings(a: dict) -> str:
    return ", ".join(f"{k} {a['betas'][k]:+.2f} ({a['t'][k]:.1f})" for k in a["betas"])


def render(res: dict) -> str:
    m = res["meta"]
    L = ["# Factor attribution: CAPM, FF3+Mom, FF5+Mom, q and q5", "",
         "Generated by `python -m yardstick.attribution`. Alpha is annualised; t-statistics use Newey-West (HAC) "
         f"errors ({m['hac']}). The rubric's \"absorbed by known factors\" test is alpha t < {m['alpha_t_pass']:.0f}.",
         "",
         f"- Fama-French factors: Ken French Data Library (daily through {m['french_last_daily']}, monthly through "
         f"{m['french_last_monthly']}).",
         f"- q-factors: global-q.org q5 files, vintage {m['q_vintage']} (daily through {m['q_last_daily']}, monthly "
         f"through {m['q_last_monthly']}). q = MKT, ME, IA, ROE; q5 adds EG.",
         "- Daily strategies: `results/daily_returns.csv` from `yardstick run`. Monthly tilts: `hypotheses._tilts` "
         "(French BIG portfolios, net of fees and drag).",
         "- Within each strategy every model uses the same dates (the overlap of all factor files), so the sample "
         "ends at the q-factor vintage's last date.",
         f"- Data hashes: {', '.join(f'{k} `{v}`' for k, v in m['hashes'].items())}.", "",
         "## Summary", "",
         "| Strategy | Freq | Sample | " + " | ".join(f"{x} alpha (t)" for x in MODEL_ORDER) + " | Rubric, FF5+Mom | Rubric, q5 |",
         "|---|---|---|" + "---|" * len(MODEL_ORDER) + "---|---|"]
    for label, s in res["strategies"].items():
        mods = s["models"]
        cells = [f"{mods[x]['alpha_annual'] * 100:+.2f}% ({mods[x]['alpha_t']:.2f})" for x in MODEL_ORDER]
        ab = " | ".join(reading(mods[x]) for x in ("FF5+Mom", "q5"))
        L.append(f"| {label} | {s['freq']} | {s['start']} – {s['end']} | " + " | ".join(cells) + f" | {ab} |")
    L += ["", "## What explains each return", ""]
    for label, s in res["strategies"].items():
        mods = s["models"]
        q5, ff = mods["q5"], mods["FF5+Mom"]
        pos = [k for k, a in mods.items() if not a["absorbed"]]
        neg = [k for k, a in mods.items() if a["negative_alpha"]]
        verdict = ("absorbed by known factors under every model" if not pos
                   else "alpha t ≥ 2 under " + ", ".join(pos) + ("; absorbed under the others" if len(pos) < len(mods) else ""))
        if neg:
            verdict += f" (alpha t ≤ −2, i.e. significantly negative, under {', '.join(neg)})"
        L.append(f"- **{label}**: {verdict}. q5 alpha {q5['alpha_annual'] * 100:+.2f}%/yr (t {q5['alpha_t']:.2f}), "
                 f"R² {q5['r2']:.2f}; significant q5 loadings: {', '.join(explained_by(mods, 'q5')) or 'none'}. "
                 f"FF5+Mom: {', '.join(explained_by(mods, 'FF5+Mom')) or 'none'} (R² {ff['r2']:.2f}).")
    L += ["", "## Loadings by model", "", "Coefficient (HAC t).", ""]
    for label, s in res["strategies"].items():
        L += [f"### {label} ({s['freq']}, {s['start']} – {s['end']}, n = {s['n']})", "",
              "| Model | Alpha/yr | Alpha t | R² | HAC lags | Loadings |", "|---|---|---|---|---|---|"]
        for x in MODEL_ORDER:
            a = s["models"][x]
            L.append(f"| {x} | {a['alpha_annual'] * 100:+.2f}% | {a['alpha_t']:.2f} | {a['r2']:.2f} | {a['lags']} | "
                     f"{_loadings(a)} |")
        if "monthly_check" in s:
            mc = s["monthly_check"]
            L += ["", f"Monthly check (daily returns compounded to calendar months, {mc['start']} – {mc['end']}, "
                      f"n = {mc['n']}): " + "; ".join(
                          f"{x} alpha {mc['models'][x]['alpha_annual'] * 100:+.2f}% (t {mc['models'][x]['alpha_t']:.2f})"
                          for x in MODEL_ORDER) + "."]
        L.append("")
    L += ["## Caveats", ""]
    spy = res["strategies"].get(DAILY["SPY"])
    if spy:
        a5, aq = spy["models"]["FF5+Mom"], spy["models"]["q5"]
        L.append(f"- The SPY row is a check of the factor data: market loading {a5['betas']['Mkt-RF']:.2f} (FF) and "
                 f"{aq['betas']['MKT']:.2f} (q), R² {a5['r2']:.2f}. FF5+Mom still assigns SPY itself an alpha of "
                 f"{a5['alpha_annual'] * 100:+.2f}%/yr (t {a5['alpha_t']:.2f}), from its RMW/CMA/SMB loadings and fees; "
                 f"q5 gives {aq['alpha_annual'] * 100:+.2f}% (t {aq['alpha_t']:.2f}). A negative FF5+Mom alpha of "
                 "similar size in a strategy that holds SPY is inherited, not earned or lost by the rule.")
    L += [
          "- These are static (unconditional) regressions. PRIMARY and C1 move between equities and cash, so their "
          "market beta varies over time; any gain from timing that beta shows up in alpha, not in a loading. "
          "Factor attribution therefore cannot separate cash timing from ETF selection; the placebo books in the "
          "robustness panel do that.",
          "- The cash leg (BIL / lagged T-bill) differs slightly from each model's risk-free rate; the gap is "
          "small next to the alphas above but is not zero.",
          "- The q-factors are built from US common stocks at the CRSP close; ETF closes are the same session, "
          "so no lead-lag adjustment is applied.",
          "- Each (strategy, model, frequency) is logged in `research_log/trials.jsonl`, family `attribution`.", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="yardstick.attribution")
    ap.add_argument("--cache", default=ROOT / "data/cache", type=Path)
    ap.add_argument("--returns", default=ROOT / "results/daily_returns.csv", type=Path)
    ap.add_argument("--out", default=ROOT / "results/attribution", type=Path)
    ap.add_argument("--no-log", action="store_true", help="do not append to the trial registry")
    a = ap.parse_args(argv)
    res = run(a.cache, a.returns, a.out, log_trials=not a.no_log)
    for label, s in res["strategies"].items():
        print(f"{label:40s} " + "  ".join(f"{m}: t={s['models'][m]['alpha_t']:5.2f}" for m in MODEL_ORDER))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
