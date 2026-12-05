"""Historical replay: run the paper books day by day over real past data.

The book never sees a price after the day being processed (signals use data
through that close; fills use the next open). After the replay the result is
compared with the vectorised engine run on *the same decisions*, which
isolates execution effects (spread, impact, fees, fractional sizing, cash
dividends, settlement) from the signal: that is hypothesis H12.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import config
from .data import PaperData
from .engine import run_backtest
from .evaluate import matched_blend
from .metrics import summarize
from .paper import PaperBook
from .watcher import backtest_returns, stop_rules_from_history


def replay(data: PaperData, out_root: Path, start, end=None, strategies=("PRIMARY", "C1_vol_overlay"),
           initial_cash: float = 1000.0, fractional: bool = True) -> dict:
    out_root = Path(out_root)
    days = data.index[(data.index >= pd.Timestamp(start)) & ((data.index <= pd.Timestamp(end)) if end else True)]
    results = {}
    for strat in strategies:
        bdir = out_root / strat
        if bdir.exists():
            for f in bdir.iterdir():
                f.unlink()
            bdir.rmdir()
        hist = backtest_returns(data, strat)
        rules = stop_rules_from_history(hist, days[0])
        book = PaperBook.create(bdir, strat, strat, days[0], rules, initial_cash=initial_cash, fractional=fractional)
        for d in days:
            book.step(data, d)
        book.save()
        results[strat] = analyse(book, data, hist)
    (out_root / "replay_summary.json").write_text(json.dumps(results, indent=1, default=float))
    return results


def same_decision_backtest(book: PaperBook, data: PaperData) -> pd.Series:
    """The vectorised engine run on exactly the targets the paper book decided (frictions: 2 bp/side)."""
    t = book.targets()
    days = book.equity_curve().index
    dec = t.reindex(data.index).loc[: days[-1]].ffill()
    dec = dec[dec.index >= t.index[0]]
    return run_backtest(data.adj, dec, f"{book.s.name}_same_decisions").returns.reindex(days)


def analyse(book: PaperBook, data: PaperData, hist_returns: pd.Series) -> dict:
    eq = book.equity_curve()["equity"]
    paper_r = eq.pct_change()
    paper_r.iloc[0] = eq.iloc[0] / book.s.initial_cash - 1.0
    idx = paper_r.index
    cash = data.adj.cash_return
    fills = book.fills()
    filled = fills[fills["status"] == "filled"] if len(fills) else fills
    # (a) the engine on the paper book's own decisions: isolates execution effects (H12)
    same = same_decision_backtest(book, data).fillna(0.0)
    # (b) the full-history backtest on the same dates (its selection state starts in 1999)
    bt = hist_returns.reindex(idx).fillna(0.0)
    s_paper = summarize(paper_r, cash)
    s_bt = summarize(bt, cash)
    ew = book.equity_curve()["equity_weight"]
    blend = matched_blend(data.adj, float(ew.mean()), idx[0])
    blend_r = blend.returns.reindex(idx).fillna(0.0)
    spy = matched_blend(data.adj, 1.0, idx[0]).returns.reindex(idx).fillna(0.0)
    tax = book.tax.annual_summary()
    out = {
        "start": str(idx[0].date()), "end": str(idx[-1].date()), "sessions": len(idx),
        "initial_cash": book.s.initial_cash, "ending_equity": float(eq.iloc[-1]),
        "ending_equity_spy": float(book.s.initial_cash * (1 + spy).prod()),
        "ending_equity_matched_blend": float(book.s.initial_cash * (1 + blend_r).prod()),
        "paper": s_paper, "engine_same_decisions": summarize(same, cash), "backtest_same_dates": s_bt,
        "matched_blend": summarize(blend_r, cash),
        "tracking_difference_annual": float((paper_r - same).mean() * config.PERIODS_PER_YEAR),
        "tracking_error_annual": float((paper_r - same).std() * np.sqrt(config.PERIODS_PER_YEAR)),
        "fills": int(len(filled)), "missed_orders": int((fills["status"] == "missed").sum()) if len(fills) else 0,
        "avg_exec_cost_bps_per_side": float(filled["exec_cost_bps"].mean()) if len(filled) else 0.0,
        "max_exec_cost_bps_per_side": float(filled["exec_cost_bps"].max()) if len(filled) else 0.0,
        "avg_delay_bps": float(filled["delay_bps"].mean()) if len(filled) else 0.0,
        "fees_paid": float(filled["fees"].sum()) if len(filled) else 0.0,
        "dividends_received": float(sum(a for _, _, a in book.tax.dividends)),
        "good_faith_violations": len(book.s.good_faith_violations),
        "halted": book.s.halted, "halt_reasons": book.s.halt_reasons,
        "stop_rules": book.s.stop.__dict__,
        "tax": tax.reset_index().to_dict(orient="records") if len(tax) else [],
        "h12_exec_cost_within_model": bool((filled["exec_cost_bps"].mean() if len(filled) else 0.0)
                                           <= config.COST_PER_SIDE * 1e4),
    }
    return out


def render(results: dict) -> str:
    L = ["# Paper-trading replay on real data", "",
         "Each book starts with $1,000 in cash and is stepped day by day: decisions use data through that close, "
         "orders fill at the next open with spread, impact and regulatory fees, dividends arrive as cash, "
         "sale proceeds settle T+1, and lots are tracked for tax. Simulated only; nothing is sent to a broker.", ""]
    for name, r in results.items():
        p, e, b, m = r["paper"], r["engine_same_decisions"], r["backtest_same_dates"], r["matched_blend"]
        L += [f"## {name}", "",
              f"{r['start']} to {r['end']} ({r['sessions']} sessions). Ending equity **${r['ending_equity']:,.2f}** "
              f"(SPY buy-and-hold ${r['ending_equity_spy']:,.2f}; matched SPY/cash blend ${r['ending_equity_matched_blend']:,.2f}).", "",
              "| Series | CAGR | Volatility | Excess Sharpe | Max drawdown |", "|---|---|---|---|---|",
              f"| Paper book | {p['cagr']:.2%} | {p['volatility']:.2%} | {p['excess_sharpe']:.2f} | {p['max_drawdown']:.2%} |",
              f"| Engine on the same decisions (2 bp/side, adjusted prices) | {e['cagr']:.2%} | {e['volatility']:.2%} | {e['excess_sharpe']:.2f} | {e['max_drawdown']:.2%} |",
              f"| Full-history backtest, same dates | {b['cagr']:.2%} | {b['volatility']:.2%} | {b['excess_sharpe']:.2f} | {b['max_drawdown']:.2%} |",
              f"| Matched SPY/cash blend | {m['cagr']:.2%} | {m['volatility']:.2%} | {m['excess_sharpe']:.2f} | {m['max_drawdown']:.2%} |", "",
              f"- Fills {r['fills']}, missed {r['missed_orders']}; average execution cost {r['avg_exec_cost_bps_per_side']:.2f} bp per side "
              f"(max {r['max_exec_cost_bps_per_side']:.2f}); fees ${r['fees_paid']:.4f}; dividends ${r['dividends_received']:.2f}.",
              f"- Paper minus engine on the same decisions: {r['tracking_difference_annual']:+.2%} a year (tracking error {r['tracking_error_annual']:.2%}).",
              f"- H12 (execution cost within the 2 bp/side model): **{'holds' if r['h12_exec_cost_within_model'] else 'fails'}** in simulation; "
              "only live fills can confirm it.",
              f"- Good-faith violations {r['good_faith_violations']}; halted: {r['halted']} {r['halt_reasons'] or ''}.",
              f"- Pre-registered stop rules: drawdown {r['stop_rules']['max_drawdown']:.1%}, "
              f"{r['stop_rules']['max_days_underwater']} days under water, {r['stop_rules']['max_exec_cost_bps']:.1f} bp/side.", ""]
        if r["tax"]:
            L += ["| Tax year | Short-term | Long-term | Dividends | Wash-sale disallowed (gross, rolled losses counted each time) | Est. tax (22%/15% assumed) |",
                  "|---|---|---|---|---|---|"]
            for t in r["tax"]:
                L.append(f"| {t['year']} | ${t['short_term']:.2f} | ${t['long_term']:.2f} | ${t['dividends']:.2f} | "
                         f"${t['wash_disallowed']:.2f} | ${t['estimated_tax']:.2f} |")
            L.append("")
    return "\n".join(L)
