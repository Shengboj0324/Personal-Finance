"""One frozen evaluation of CODMS and its pre-registered comparisons.

Run from the repository root:

    python3 -m algorithms.codms.run_backtest

The script does not search parameters. Ablations are printed beside the
primary book. A better ablation does not replace the primary spec.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import date
from pathlib import Path

import numpy as np

from algorithms.codms.data import load_panel
from algorithms.codms.engine import RunResult, run
from algorithms.codms.metrics import (
    block_bootstrap_diff,
    max_drawdown,
    probabilistic_sharpe,
    sharpe_standard_error,
    summarize,
)
from algorithms.codms.spec import PRIMARY, PRIMARY_TICKERS, SHARPE_GAP_TOLERANCE, Spec

RESULTS = Path(__file__).resolve().parent / "results" / "summary.json"


def main() -> None:
    panel, sources = load_panel(PRIMARY_TICKERS)
    variants = _variants()
    runs = {name: run(panel, spec) for name, spec in variants.items()}
    payload = {
        "primary_name": "CODMS",
        "sharpe_gap_tolerance": SHARPE_GAP_TOLERANCE,
        "n_trials_preregistered": 1,
        "n_trials_if_reader_counts_variants": len(variants),
        "data": {
            "start": panel.dates[0].isoformat(),
            "end": panel.dates[-1].isoformat(),
            "sessions": len(panel.dates),
            "tickers": list(panel.tickers),
            "sources": sources,
        },
        "variants": {name: _report(result) for name, result in runs.items()},
        "benchmarks": _benchmarks(runs["primary"]),
    }
    primary = runs["primary"]
    matched = _blend(primary, mode="full")
    payload["comparison"] = _comparison(primary, matched)
    payload["hypothesis"] = _hypothesis(payload)
    payload["stress_windows"] = _stress_windows(primary)
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(payload, indent=2, sort_keys=True))
    _print(payload)


def _variants() -> dict[str, Spec]:
    return {
        "primary": PRIMARY,
        "A1_no_vol_scale": Spec(vol_target=100.0),
        "A2_no_buffer": Spec(mom_buffer=0.0),
        "A3_monthly_10m": Spec(
            sma_window=210,
            mom_lookback=210,
            mom_skip=0,
            decision_calendar="month_end",
            min_hold=0,
            mom_buffer=0.0,
        ),
        "A4_placebo_rank": Spec(placebo=True, placebo_seed=7),
        "A5_month_end": Spec(decision_calendar="month_end"),
        "bottom_rank": Spec(rank_side="bottom"),
    }


def _report(result: RunResult) -> dict[str, object]:
    stats = summarize(result.returns, result.cash_returns, result.spec.periods_per_year)
    stats["sharpe_se"] = sharpe_standard_error(stats["sharpe"], stats["years"])
    stats["psr_above_zero"] = probabilistic_sharpe(
        stats["sharpe_daily"],
        stats["sessions"],
        stats["skew"],
        stats["kurtosis"],
        0.0,
    )
    stats["average_equity_weight"] = float(np.mean(result.equity_weight)) if result.equity_weight.size else float("nan")
    stats["average_one_way_turnover"] = float(np.mean(result.turnover)) if result.turnover.size else float("nan")
    stats["annual_turnover"] = stats["average_one_way_turnover"] * result.spec.periods_per_year
    stats["average_daily_cost"] = float(np.mean(result.costs)) if result.costs.size else float("nan")
    stats["spec"] = asdict(result.spec)
    if result.dates:
        stats["first_session"] = result.dates[0].isoformat()
        stats["last_session"] = result.dates[-1].isoformat()
    return stats


def _benchmarks(result: RunResult) -> dict[str, dict[str, object]]:
    cash = result.cash_returns
    spy = result.spy_returns
    out = {
        "spy": summarize(spy, cash, result.spec.periods_per_year),
        "full_sample_matched": summarize(_blend(result, "full"), cash, result.spec.periods_per_year),
        "expanding_matched": summarize(_blend(result, "expanding"), cash, result.spec.periods_per_year),
    }
    for item in out.values():
        item["sharpe_se"] = sharpe_standard_error(item["sharpe"], item["years"])
    return out


def _blend(result: RunResult, mode: str) -> np.ndarray:
    """SPY/cash mix at the strategy's equity weight. Full-sample weight looks ahead; expanding does not."""

    weight = result.equity_weight
    if mode == "full":
        mix = float(np.mean(weight)) if weight.size else 0.0
        return mix * result.spy_returns + (1.0 - mix) * result.cash_returns
    prior = np.zeros(weight.shape, dtype=float)
    if weight.size > 1:
        prior[1:] = np.cumsum(weight)[:-1] / np.arange(1, weight.size)
    return prior * result.spy_returns + (1.0 - prior) * result.cash_returns


def _comparison(result: RunResult, matched: np.ndarray) -> dict[str, float]:
    strategy_excess = result.returns - result.cash_returns
    matched_excess = matched - result.cash_returns
    return block_bootstrap_diff(strategy_excess, matched_excess)


def _hypothesis(payload: dict[str, object]) -> dict[str, object]:
    primary = payload["variants"]["primary"]
    matched = payload["benchmarks"]["full_sample_matched"]
    drawdown_smaller = primary["max_drawdown"] > matched["max_drawdown"]
    # Drawdowns are negative. "Shallower" means a larger number, closer to zero.
    sharpe_gap = matched["sharpe"] - primary["sharpe"]
    sharpe_ok = sharpe_gap <= SHARPE_GAP_TOLERANCE
    return {
        "statement": (
            "After costs, primary max drawdown is shallower than the full-sample "
            "equity-weight-matched SPY/cash blend, and primary Sharpe is not more "
            f"than {SHARPE_GAP_TOLERANCE:.2f} below that blend."
        ),
        "drawdown_shallower": bool(drawdown_smaller and np.isfinite(primary["max_drawdown"])),
        "sharpe_gap_vs_matched": sharpe_gap,
        "sharpe_not_meaningfully_lower": bool(sharpe_ok),
        "joint_pass": bool(drawdown_smaller and sharpe_ok),
        "note": (
            "The full-sample matched weight is an evaluation control. It uses the "
            "average equity weight over the whole test, so it is not a tradable signal. "
            "A constant mix of SPY and cash has the same excess Sharpe as SPY, because "
            "both the excess mean and the excess volatility scale by that weight. "
            "The Sharpe leg of this test is therefore the comparison with SPY. "
            "The drawdown leg is the comparison that the mix can change. "
            "The expanding blend is the tradable version of the same idea, and its "
            "weight is not constant, so its Sharpe can differ."
        ),
    }


def _stress_windows(result: RunResult) -> list[dict[str, object]]:
    """Crisis windows named in the dossier before this backtest existed.

    They are a report of one path. They are not a set of trials to maximize.
    """

    windows = (
        ("dotcom", date(2000, 3, 1), date(2002, 10, 31)),
        ("gfc", date(2007, 10, 1), date(2009, 3, 31)),
        ("covid", date(2020, 2, 1), date(2020, 3, 31)),
        ("year_2022", date(2022, 1, 1), date(2022, 12, 31)),
        ("year_2026", date(2026, 1, 1), date(2026, 12, 31)),
    )
    rows: list[dict[str, object]] = []
    for name, start, end in windows:
        mask = np.array([(start <= day <= end) for day in result.dates])
        if int(mask.sum()) < 5:
            continue
        strategy = result.returns[mask]
        spy = result.spy_returns[mask]
        rows.append(
            {
                "name": name,
                "start": start.isoformat(),
                "end": end.isoformat(),
                "sessions": int(mask.sum()),
                "strategy_total": float(np.prod(1.0 + strategy) - 1.0),
                "spy_total": float(np.prod(1.0 + spy) - 1.0),
                "strategy_max_drawdown": max_drawdown(np.cumprod(1.0 + strategy))[0],
                "spy_max_drawdown": max_drawdown(np.cumprod(1.0 + spy))[0],
                "average_equity_weight": float(np.mean(result.equity_weight[mask])),
            }
        )
    return rows


def _print(payload: dict[str, object]) -> None:
    data = payload["data"]
    print(f"CODMS {data['start']} to {data['end']}  sessions={data['sessions']}")
    print(f"cash: {data['sources'].get('cash')}")
    header = f"{'variant':<18} {'CAGR':>8} {'Sharpe':>8} {'MaxDD':>8} {'EqWt':>8} {'Turn':>8}"
    print(header)
    for name, stats in payload["variants"].items():
        print(
            f"{name:<18} {_pct(stats['cagr']):>8} {stats['sharpe']:8.2f} "
            f"{_pct(stats['max_drawdown']):>8} {_pct(stats['average_equity_weight']):>8} "
            f"{stats['annual_turnover']:8.2f}"
        )
    print("-- benchmarks")
    for name, stats in payload["benchmarks"].items():
        print(
            f"{name:<18} {_pct(stats['cagr']):>8} {stats['sharpe']:8.2f} "
            f"{_pct(stats['max_drawdown']):>8}"
        )
    print("hypothesis", json.dumps(payload["hypothesis"]))
    print("-- stress windows")
    for row in payload["stress_windows"]:
        print(
            f"{row['name']:<12} strat {_pct(row['strategy_total']):>8} "
            f"spy {_pct(row['spy_total']):>8} "
            f"eq {_pct(row['average_equity_weight']):>8}"
        )
    print("wrote", RESULTS)


def _pct(value: float) -> str:
    if value is None or not np.isfinite(value):
        return "na"
    return f"{100 * value:.1f}%"


if __name__ == "__main__":
    main()
