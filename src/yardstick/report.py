"""One shared evaluation harness for PRIMARY, ablations, and candidates."""
from datetime import datetime, timezone
import importlib.metadata
import json
from pathlib import Path
import subprocess
import numpy as np
import pandas as pd
from .freeze import ROOT, settings, verify
from .primary import primary_targets
from .engine import Backtest, simulate, benchmark_targets
from .candidates import har_forecasts, forecast_scores, c1_targets, pairs_targets, c3_targets, covariance_oos
from .metrics import metrics, bootstrap, judge


def git_info():
    def command(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()
    return {"code_commit":command("rev-parse", "HEAD"), "freeze_commit":command("log", "--reverse", "--format=%H", "--", "preregistration/SHA256").splitlines()[0], "branch":command("branch", "--show-current"), "working_tree_dirty":bool(command("status", "--porcelain"))}


def run(market, output, progress=print):
    config = settings()
    fingerprint = verify(real=not market.metadata["synthetic"])
    close = market.close
    primary = primary_targets(close, config["primary"])
    start = primary.dropna().index[0]
    plans = {"PRIMARY":primary}
    for name, changes in config["ablations"].items():
        plans["A_"+name] = primary_targets(close, config["primary"] | changes, start=start, spy_only=name == "spy_only")
    progress("Computing expanding HAR forecasts")
    forecasts, rv = har_forecasts(market.fields, config["c1"])
    plans["C1_HAR_overlay"] = c1_targets(primary, forecasts, config["c1"])
    progress("Computing Engle–Granger formation windows")
    plans["C2_pairs"], pair_counts = pairs_targets(close, config["c2"], start)
    progress("Computing Ledoit–Wolf allocations")
    plans["C3_shrinkage"] = c3_targets(close, primary, config["c3"])
    books, gross_books, summaries, comparisons = {}, {}, {}, {}

    def evaluate(name, target, cap=.5, force=None, sample_start=None):
        book = simulate(market.open, close, market.cash, target, cap=cap, force=force, start=sample_start)
        gross = simulate(market.open, close, market.cash, target, cap=cap, force=force, start=sample_start, rate=0)
        books[name], gross_books[name] = book, gross
        summaries[name] = metrics(book, market.cash, gross)
        return book

    for name, target in plans.items():
        progress(f"Evaluating {name} and its matched blend")
        book = evaluate(name, target)
        average = book.daily.equity_weight.mean()
        blend_target, flags = benchmark_targets(close, average, book.daily.index[0])
        blend = evaluate(name+"_blend", blend_target, cap=1, force=flags, sample_start=book.daily.index[0])
        summaries[name+"_blend"]["target_equity_weight"] = float(average)
        comparisons[name+"_vs_blend"] = {"judgement":judge(book.daily["return"], blend.daily["return"], market.cash.loc[book.daily.index]), "bootstrap":bootstrap(book.daily["return"], blend.daily["return"], market.cash, **config["bootstrap"])}
        if name.startswith("C"):
            idx = book.daily.index.intersection(books["PRIMARY"].daily.index)
            a,b,c = book.daily.loc[idx,"return"], books["PRIMARY"].daily.loc[idx,"return"], market.cash.loc[idx]
            comparisons[name+"_vs_PRIMARY"] = {"common_start":str(idx[0].date()), "common_end":str(idx[-1].date()), "judgement":judge(a,b,c), "bootstrap":bootstrap(a,b,c, **config["bootstrap"])}
    sample_start = books["PRIMARY"].daily.index[0]
    for name, weight in [("SPY_buy_hold", 1.0), ("cash", 0.0)]:
        target, _ = benchmark_targets(close, weight, sample_start)
        evaluate(name, target, cap=1, sample_start=sample_start)
    subperiods = {}
    for label, begin, end in [("2000-2009","2000-01-01","2009-12-31"), ("2010-2019","2010-01-01","2019-12-31"), ("2020-latest","2020-01-01","2100-01-01")]:
        subperiods[label] = {}
        for name, book in books.items():
            daily = book.daily.loc[begin:end]
            if len(daily) < 2:
                continue
            before = close.index[close.index.get_loc(daily.index[0])-1]
            sliced = Backtest(daily, book.weights.loc[daily.index], before)
            gross = gross_books[name]
            subgross = Backtest(gross.daily.loc[daily.index], gross.weights.loc[daily.index], before)
            subperiods[label][name] = metrics(sliced, market.cash, subgross)
    progress("Computing separate covariance out-of-sample diagnostic")
    covariance = covariance_oos(market, config["c3"])
    summary = {"title":"Frozen ETF backtest yardstick", "synthetic":market.metadata["synthetic"], "run_utc":datetime.now(timezone.utc).isoformat(), "fingerprint":fingerprint, "git":git_info(), "data":market.metadata,
               "versions":{pkg:importlib.metadata.version(pkg) for pkg in ["numpy","pandas","scipy","scikit-learn","statsmodels","yfinance","exchange-calendars"]},
               "series":summaries, "comparisons":comparisons, "subperiods_context_only":subperiods, "C1_forecasts":forecast_scores(forecasts, rv), "C2_formation_windows":pair_counts, "C3_covariance_oos":covariance,
               "limitations":["Fixed present-day ETF universe; survivor/selection bias remains.", "Revised Yahoo total-return adjustments and FRED rates are not point-in-time vintages.", "Fractional-share $1,000 account; no taxes, minimum trade size, or slippage beyond fixed 2 bp per side.", "50% cap applies to targets; passive drift is reported and does not trigger extra trades.", "Matched exposure is ex-post; blend is a diagnostic, not an implementable ex-ante allocation.", "Bootstrap assumes local dependence and stationarity; no guarantee of future loss reduction.", "Candidates and ablations involve multiple comparisons; no post-result selection or retuning."]}
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    (output/"summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False)+"\n")
    pd.DataFrame({name:book.daily["return"] for name,book in books.items()}).to_csv(output/"daily_returns.csv", index_label="Date")
    (output/"report.md").write_text(render(summary))
    return summary


def number(value, percent=False):
    if value is None:
        return "undefined"
    return f"{value:.2%}" if percent else f"{value:.3f}"


def metrics_table(series):
    text = ["| Series | CAGR | Volatility | Excess Sharpe | Max DD | Avg equity | One-way turnover/yr | Fee sum | CAGR cost drag | Fill days/yr |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name,s in series.items():
        text.append("| "+name+" | "+" | ".join(number(s[k], p) for k,p in [("cagr",True),("annualised_volatility",True),("excess_sharpe",False),("max_drawdown",True),("average_equity_weight",True),("one_way_turnover_per_year",False),("cost_fraction_sum",True),("cost_drag_cagr",True),("fill_days_per_year",False)])+" |")
    return "\n".join(text)


def render(s):
    primary = s["series"]["PRIMARY"]
    result = s["comparisons"]["PRIMARY_vs_blend"]["judgement"]
    lines = ["# Frozen ETF backtest yardstick", "", "**SYNTHETIC TEST ONLY — no historical evidence.**" if s["synthetic"] else "**Historical evaluation — fixed, pre-registered protocol.**", "",
             f"PRIMARY dates: {primary['start']} through {primary['end']}. Outcome: **{'PASS' if result['success'] else 'FAIL'}** against the frozen success target (shallower drawdown and excess-Sharpe gap ≥ −0.20).",
             f"Observed Sharpe gap: {number(result['excess_sharpe_gap'])}; signed drawdown gap: {number(result['max_drawdown_gap'],True)} (positive means shallower).",
             "", "This is a research yardstick, not a recommendation to trade. Maximising wealth is not the objective.", "", "## Integrity", "",
             f"- Freeze commit: `{s['git']['freeze_commit']}`", f"- Evaluated code: `{s['git']['code_commit']}`", f"- Fingerprint: `{s['fingerprint']}`", f"- Run UTC: {s['run_utc']}", f"- Dirty working tree at run: {s['git']['working_tree_dirty']}", "", "## Full-sample metrics", "", metrics_table(s["series"]), "",
             "Average equity is the mean of overnight-start and intraday-start exposures. Fee sum is summed pretrade-NAV fee fractions; CAGR cost drag compares the identical targets without fees. Turnover is half gross ETF turnover per calendar year. SPY and blend are comparison mixes exempt from the 50% target cap.", "", "## Drawdown dates and drift", "", "| Series | Peak | Trough | Recovery | Largest realised name weight | Days >50% |", "|---|---|---|---|---:|---:|"]
    for name,m in s["series"].items():
        lines.append(f"| {name} | {m['drawdown_peak']} | {m['drawdown_trough']} | {m['drawdown_recovery'] or 'not recovered'} | {m['maximum_realised_name_weight']:.2%} | {m['days_with_passive_name_weight_over_50pct']} |")
    lines += ["", "## Paired stationary bootstrap", "", "2,000 draws; geometric mean block length 63; seed 20261204. Percentiles are 5 / 25 / 50 / 75 / 95. Drawdown gaps use signed negative drawdowns; positive is shallower. PASS applies the frozen point-estimate criterion, not a bootstrap confidence threshold. Ablations are reported only.", "", "| Comparison | Point judgement | Sharpe gap percentiles | DD gap percentiles | P(S gap > −.20) | P(S gap > 0) | P(shallower DD) | Valid Sharpe draws |", "|---|---|---|---|---:|---:|---:|---:|"]
    for name,comp in s["comparisons"].items():
        b = comp["bootstrap"]
        sg = " / ".join(number(x) for x in b["sharpe_gap_percentiles"].values())
        dg = " / ".join(number(x,True) for x in b["max_drawdown_gap_percentiles"].values())
        lines.append(f"| {name} | {'PASS' if comp['judgement']['success'] else 'FAIL'} | {sg} | {dg} | {number(b['share_sharpe_above_minus_0_20'],True)} | {number(b['share_sharpe_above_zero'],True)} | {number(b['share_shallower_drawdown'],True)} | {b['valid_sharpe_resamples']} |")
    lines += ["", "## Candidate diagnostics", "", "### C1: common out-of-sample forecasts", "", "Mincer–Zarnowitz regresses realised daily variance on forecast daily variance with an intercept. Forecast dates and observation counts are in summary.json.", "", "| Forecast | N | QLIKE | Annualised-vol MSE | MZ intercept | MZ slope |", "|---|---:|---:|---:|---:|---:|"]
    for name,m in s["C1_forecasts"].items():
        lines.append(f"| {name} | {m['n']} | {m['qlike']:.5f} | {m['annualised_vol_mse']:.6f} | {m['mz_intercept']:.8f} | {m['mz_slope']:.5f} |")
    lines += ["", "### C2: pair tests per window", "", "Expected under the nominal null: 45 × .05 = 2.25; tests are dependent and unadjusted for multiplicity.", "", "| Formation close | Passed / 45 | Chance expectation |", "|---|---:|---:|"]
    lines += [f"| {r['formation_close']} | {r['passed']} | 2.25 |" for r in s["C2_formation_windows"]]
    lines += ["", "### C3: next-21-session covariance diagnostic", "", "Complete, nonoverlapping forward windows; net next-open harness returns. Each diagnostic window starts in cash. All window-level observations are stored in summary.json.", "", "| Estimation days | Windows | Method | Mean realised vol | Median realised vol |", "|---|---:|---|---:|---:|"]
    for window,m in s["C3_covariance_oos"]["summary"].items():
        for name in m["mean_vol"]:
            lines.append(f"| {window} | {m['windows']} | {name} | {m['mean_vol'][name]:.2%} | {m['median_vol'][name]:.2%} |")
    for window,m in s["C3_covariance_oos"]["summary"].items():
        lines += ["", f"{window}-day shrinkage win share: {m['shrunk_lower_than_sample']:.2%} vs sample covariance; {m['shrunk_lower_than_equal']:.2%} vs equal weights."]
    lines += ["", "## Subperiods — context only"]
    for label,series in s["subperiods_context_only"].items():
        lines += ["", "### "+label, "", metrics_table(series) if series else "No observations in this sample."]
    lines += ["", "## Limitations", ""]+["- "+x for x in s["limitations"]]
    lines += ["", "## Data provenance", "", "Raw data and daily_returns.csv are cached locally and excluded from Git. summary.json contains source URLs, retrieval timestamps, SHA-256 input hashes, package versions, exact metrics, comparison dates and diagnostic windows.", ""]
    return "\n".join(lines)
