"""Compare the tools book with the locked CODMS benchmark.

Run from the repository root:

    python3 -m algorithms.codms.run_tools

The tradable book is ``TOOLS``. Ablations turn one tool off. None of them
is allowed to replace ``TOOLS`` after the result is seen. The dollar-neutral
spread is printed as a diagnostic because the account cannot short.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from algorithms.codms.data import load_panel, load_ranges
from algorithms.codms.engine import RunResult, run
from algorithms.codms.metrics import block_bootstrap_diff, probabilistic_sharpe, sharpe_standard_error, summarize
from algorithms.codms.run_backtest import _blend, _stress_windows
from algorithms.codms.spec import PRIMARY, PRIMARY_TICKERS, SHARPE_GAP_TOLERANCE
from algorithms.codms.tools import run_pairs_diagnostic, run_tools
from algorithms.codms.tools_spec import TOOLS, ToolsSpec

RESULTS = Path(__file__).resolve().parent / "results" / "tools_summary.json"


def main() -> None:
    panel, sources = load_panel(PRIMARY_TICKERS)
    high, low, range_sources = load_ranges(panel)
    sources = dict(sources)
    sources["ranges"] = range_sources
    books = {
        "TOOLS": run_tools(panel, high, low, TOOLS),
        "no_har": run_tools(panel, high, low, ToolsSpec(use_har=False)),
        "no_shrink": run_tools(panel, high, low, ToolsSpec(use_shrink=False)),
        "no_pairs": run_tools(panel, high, low, ToolsSpec(use_pairs=False)),
        "primary": run(panel, PRIMARY),
    }
    diagnostic = run_pairs_diagnostic(panel, TOOLS)
    overlap = _overlap_report(books["TOOLS"], books["primary"])
    payload = {
        "tradable_book": "TOOLS",
        "account": "long-only, no leverage, no short sale in the tradable book",
        "sharpe_gap_tolerance": SHARPE_GAP_TOLERANCE,
        "n_trials_preregistered": 1,
        "n_trials_if_reader_counts_ablations": 4,
        "data": {
            "start": panel.dates[0].isoformat(),
            "end": panel.dates[-1].isoformat(),
            "sessions": len(panel.dates),
            "sources": sources,
        },
        "books": {name: _report(result) for name, result in books.items()},
        "overlap_versus_primary": overlap,
        "tools_benchmarks": _benchmarks(books["TOOLS"]),
        "stress_windows": _stress_windows(books["TOOLS"]),
        "pairs_diagnostic": _diagnostic_report(diagnostic),
    }
    payload["verdict"] = _verdict(overlap, payload["tools_benchmarks"])
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(payload, indent=2, sort_keys=True))
    _print(payload)


def _report(result: RunResult) -> dict[str, object]:
    stats = summarize(result.returns, result.cash_returns, result.spec.periods_per_year)
    stats["sharpe_se"] = sharpe_standard_error(stats["sharpe"], stats["years"])
    stats["psr_above_zero"] = probabilistic_sharpe(
        stats["sharpe_daily"], stats["sessions"], stats["skew"], stats["kurtosis"]
    )
    stats["average_equity_weight"] = float(np.mean(result.equity_weight)) if result.equity_weight.size else float("nan")
    stats["annual_turnover"] = float(np.mean(result.turnover) * result.spec.periods_per_year) if result.turnover.size else float("nan")
    stats["average_daily_cost"] = float(np.mean(result.costs)) if result.costs.size else float("nan")
    if result.dates:
        stats["first_session"] = result.dates[0].isoformat()
        stats["last_session"] = result.dates[-1].isoformat()
    for key in ("har_forecast_share", "vetoed_name_sessions", "decision_sessions", "average_gross"):
        if key in result.notes:
            stats[key] = result.notes[key]
    return stats


def _benchmarks(result: RunResult) -> dict[str, dict[str, object]]:
    cash = result.cash_returns
    out = {
        "spy": summarize(result.spy_returns, cash, result.spec.periods_per_year),
        "full_sample_matched": summarize(_blend(result, "full"), cash, result.spec.periods_per_year),
        "expanding_matched": summarize(_blend(result, "expanding"), cash, result.spec.periods_per_year),
    }
    for item in out.values():
        item["sharpe_se"] = sharpe_standard_error(item["sharpe"], item["years"])
    return out


def _overlap_report(tools: RunResult, primary: RunResult) -> dict[str, object]:
    common = sorted(set(tools.dates) & set(primary.dates))
    tools_index = {day: i for i, day in enumerate(tools.dates)}
    primary_index = {day: i for i, day in enumerate(primary.dates)}
    left = np.array([tools_index[day] for day in common])
    right = np.array([primary_index[day] for day in common])
    tools_slice = _slice(tools, left)
    primary_slice = _slice(primary, right)
    tools_stats = summarize(tools_slice.returns, tools_slice.cash_returns, tools.spec.periods_per_year)
    primary_stats = summarize(primary_slice.returns, primary_slice.cash_returns, primary.spec.periods_per_year)
    matched = summarize(_blend(tools_slice, "full"), tools_slice.cash_returns, tools.spec.periods_per_year)
    difference = block_bootstrap_diff(
        tools_slice.returns - tools_slice.cash_returns,
        primary_slice.returns - primary_slice.cash_returns,
    )
    return {
        "sessions": len(common),
        "first_session": common[0].isoformat() if common else None,
        "last_session": common[-1].isoformat() if common else None,
        "tools": tools_stats,
        "primary": primary_stats,
        "tools_matched_blend": matched,
        "sharpe_gap_versus_matched": matched["sharpe"] - tools_stats["sharpe"],
        "bootstrap_sharpe_tools_minus_primary": difference,
    }


def _slice(result: RunResult, index: np.ndarray) -> RunResult:
    return RunResult(
        dates=[result.dates[i] for i in index],
        returns=result.returns[index],
        cash_returns=result.cash_returns[index],
        spy_returns=result.spy_returns[index],
        equity_weight=result.equity_weight[index],
        turnover=result.turnover[index],
        costs=result.costs[index],
        weights=[result.weights[i] for i in index],
        held=[result.held[i] for i in index],
        spec=result.spec,
    )


def _verdict(overlap: dict[str, object], _benchmarks: dict[str, dict[str, object]]) -> dict[str, object]:
    tools = overlap["tools"]
    primary = overlap["primary"]
    drawdown_ok = tools["max_drawdown"] >= primary["max_drawdown"]
    wealth_ok = tools["ending_wealth"] > primary["ending_wealth"]
    sharpe_ok = overlap["sharpe_gap_versus_matched"] <= SHARPE_GAP_TOLERANCE
    return {
        "rule": (
            "On the common sessions, TOOLS clears CODMS when its max drawdown "
            "is shallower or equal, its ending wealth is higher, and its Sharpe "
            f"is no more than {SHARPE_GAP_TOLERANCE:.2f} below its own equity-weight-matched blend."
        ),
        "drawdown_shallower_or_equal": bool(drawdown_ok),
        "wealth_higher": bool(wealth_ok),
        "sharpe_gap_within_tolerance": bool(sharpe_ok),
        "clears_benchmark": bool(drawdown_ok and wealth_ok and sharpe_ok),
    }


def _diagnostic_report(result: RunResult) -> dict[str, object]:
    stats = _report(result)
    stats["average_gross"] = result.notes.get("average_gross")
    stats["borrow_annual"] = result.notes.get("borrow_annual")
    stats["tradable_in_this_account"] = False
    stats["reason"] = "Dollar-neutral spreads require a short sale and a borrow. This account is long-only."
    return stats


def _print(payload: dict[str, object]) -> None:
    print(f"TOOLS {payload['data']['start']} to {payload['data']['end']}")
    print(f"{'book':<14} {'CAGR':>8} {'Sharpe':>8} {'MaxDD':>8} {'Wealth':>8} {'Turn':>8}")
    for name, stats in payload["books"].items():
        print(
            f"{name:<14} {_pct(stats['cagr']):>8} {stats['sharpe']:8.2f} "
            f"{_pct(stats['max_drawdown']):>8} {stats['ending_wealth']:8.2f} "
            f"{stats['annual_turnover']:8.2f}"
        )
    overlap = payload["overlap_versus_primary"]
    print(
        "overlap",
        overlap["sessions"],
        "tools wealth",
        f"{overlap['tools']['ending_wealth']:.2f}",
        "primary wealth",
        f"{overlap['primary']['ending_wealth']:.2f}",
    )
    print("verdict", json.dumps(payload["verdict"]))
    diagnostic = payload["pairs_diagnostic"]
    print(
        "pairs diagnostic",
        _pct(diagnostic["cagr"]),
        f"sharpe {diagnostic['sharpe']:.2f}",
        "gross",
        diagnostic["average_gross"],
    )
    print("wrote", RESULTS)


def _pct(value: float) -> str:
    if value is None or not np.isfinite(value):
        return "na"
    return f"{100 * value:.1f}%"


if __name__ == "__main__":
    main()
