"""Paper book, watcher, replay: timing, accounting, settlement, idempotence and recovery."""

import datetime as dt
import json
import plistlib

import numpy as np
import pandas as pd
import pytest

from yardstick import config
from yardstick.costs import CostModel
from yardstick.data import snapshot, revisions_since, synthetic_paper_data
from yardstick.engine import run_backtest
from yardstick.paper import PaperBook, StopRules
from yardstick.watcher import (backup, complete_sessions, launchd_plist, run_once, stop_rules_from_history,
                               verify_backup)

LOOSE = StopRules(max_drawdown=-0.99, max_days_underwater=10_000, max_exec_cost_bps=100.0)
ZERO_COST = CostModel(half_spread_bps={}, default_half_spread_bps=0.0, impact_y=0.0)


@pytest.fixture(scope="module")
def data():
    return synthetic_paper_data(900, seed=4, dividend=("XLK", 700, 1.25))


def _book(tmp_path, data, name="b", start_i=400, **kw):
    return PaperBook.create(tmp_path / name, name, "PRIMARY", data.index[start_i], kw.pop("stop", LOOSE), **kw)


def _run(book, data, until_i):
    for d in data.index[data.index <= data.index[until_i]]:
        book.step(data, d)
    book.save()
    return book


def test_book_trades_and_respects_constraints(tmp_path, data):
    b = _run(_book(tmp_path, data), data, 899)
    eq = b.equity_curve()
    assert len(b.fills()) > 0 and (eq["cash"] > -1e-9).all()
    for _, row in eq.iterrows():
        pos = json.loads(row["positions"])
        assert all(s >= 0 for s in pos.values())             # never short
    t = b.targets().drop(columns=[], errors="ignore")
    assert (t.to_numpy() <= config.MAX_WEIGHT + 1e-12).all() and (t.sum(axis=1) <= 1 + 1e-12).all()


def test_decisions_do_not_use_future_prices(tmp_path, data):
    a = _run(_book(tmp_path, data, "a"), data, 650)
    shocked = synthetic_paper_data(900, seed=4, dividend=("XLK", 700, 1.25))
    for panel in (shocked.adj.close, shocked.adj.open, shocked.raw_close, shocked.raw_open):
        panel.loc[panel.index > data.index[650]] *= 1.8
    b = _run(_book(tmp_path, shocked, "b"), shocked, 650)
    pd.testing.assert_frame_equal(a.targets(), b.targets())
    pd.testing.assert_frame_equal(a.equity_curve(), b.equity_curve())


def test_step_is_idempotent_and_catch_up_equals_one_shot(tmp_path, data):
    root1, root2 = tmp_path / "one", tmp_path / "two"
    PaperBook.create(root1 / "x", "x", "PRIMARY", data.index[400], LOOSE)
    PaperBook.create(root2 / "x", "x", "PRIMARY", data.index[400], LOOSE)
    late = dt.datetime(2030, 1, 1, tzinfo=dt.timezone.utc)
    run_once(root1, data, now=late)                                   # one shot
    run_once(root2, data, now=late, through=data.index[500])          # laptop slept...
    run_once(root2, data, now=late, through=data.index[500])          # duplicate run: no-op
    s = run_once(root2, data, now=late)                               # ...and caught up later
    pd.testing.assert_frame_equal(PaperBook.load(root1 / "x").equity_curve(),
                                  PaperBook.load(root2 / "x").equity_curve())
    assert s["books"]["x"]["missed_sessions_caught_up"] > 0
    hb = [json.loads(l) for l in (root2 / "heartbeat.jsonl").read_text().splitlines()]
    assert len(hb) == 3 and hb[1]["books"]["x"]["processed"] == 0
    assert (root2 / "STATUS.md").exists()


def test_resume_from_disk_matches_continuous(tmp_path, data):
    a = _run(_book(tmp_path, data, "cont"), data, 800)
    b = _run(_book(tmp_path, data, "split"), data, 600)
    b = PaperBook.load(tmp_path / "split")
    b = _run(b, data, 800)
    pd.testing.assert_frame_equal(a.equity_curve(), b.equity_curve())
    assert a.tax.realized_frame().equals(b.tax.realized_frame())   # ledger rebuilt from logs


def test_dividend_is_paid_in_cash(tmp_path, data):
    b = _run(_book(tmp_path, data), data, 899)
    d = pd.read_csv(tmp_path / "b" / "dividends.csv") if (tmp_path / "b" / "dividends.csv").exists() else None
    held = json.loads(b.equity_curve().loc[data.index[699], "positions"]).get("XLK", 0.0)
    if held > 0:
        assert d is not None and d.iloc[0]["amount"] == pytest.approx(held * 1.25)
    else:
        assert d is None


def test_whole_share_mode(tmp_path, data):
    b = _run(_book(tmp_path, data, "w", fractional=False), data, 700)
    f = b.fills()
    filled = f[f["status"] == "filled"]
    assert np.allclose(filled["shares"], np.round(filled["shares"]))


def test_frictionless_book_tracks_engine_on_same_decisions(tmp_path, data):
    b = PaperBook.create(tmp_path / "f", "f", "PRIMARY", data.index[400], LOOSE, costs=ZERO_COST)
    _run(b, data, 899)
    t = b.targets()
    dec = t.reindex(data.index).ffill()
    dec = dec[dec.index >= t.index[0]]
    eng = run_backtest(data.adj, dec, "e", cost_per_side=0.0).returns
    eq = b.equity_curve()["equity"]
    paper = eq.pct_change().dropna()
    diff = (paper - eng.reindex(paper.index)).dropna()
    # sizing at the decision close vs exact weights at the open is the only difference
    assert abs(diff.mean()) * 252 < 0.005 and diff.std() * np.sqrt(252) < 0.01


def test_limit_orders_need_trade_through(tmp_path, data):
    b = _book(tmp_path, data, "lim", start_i=420)
    d = data.index[421]
    low = float(data.raw_low.at[d, "SPY"])
    b.s.pending = [{"decision_date": str(data.index[420].date()), "ticker": "SPY", "side": "buy", "shares": 1.0,
                    "type": "limit", "limit": low, "decision_price": 100.0, "target_weight": 0.1}]
    b.s.last_date = str(data.index[420].date())
    b.step(data, d)
    f = b.fills()
    assert f.iloc[-1]["status"] == "missed"          # touching the low is not a fill
    b.s.pending = [{"decision_date": str(d.date()), "ticker": "SPY", "side": "buy", "shares": 1.0, "type": "limit",
                    "limit": float(data.raw_high.at[data.index[422], "SPY"]) + 1, "decision_price": 100.0,
                    "target_weight": 0.1}]
    b.step(data, data.index[422])
    assert b.fills().iloc[-1]["status"] == "filled"


def test_good_faith_violation_is_detected(tmp_path, data):
    b = _book(tmp_path, data, "gfv", start_i=420)
    b.s.positions = {"XLB": 5.0}
    b.tax.buy(data.index[300], "XLB", 5.0, 100.0)       # an old, settled position
    b.s.cash = 0.0
    b.s.last_date = str(data.index[420].date())
    d1, d2 = data.index[421], data.index[422]
    b.s.pending = [{"decision_date": "x", "ticker": "XLB", "side": "sell", "shares": 5.0, "type": "market",
                    "limit": None, "decision_price": 100.0, "target_weight": 0.0},
                   {"decision_date": "x", "ticker": "XLE", "side": "buy", "shares": 1.0, "type": "market",
                    "limit": None, "decision_price": 100.0, "target_weight": 0.2}]
    b.s.halted = True                                  # isolate the order flow from the strategy
    b.step(data, d1)                                   # sale settles T+1; XLE bought with unsettled cash
    assert "XLE" in b.s.funded_by_unsettled
    b.s.pending = [{"decision_date": "x", "ticker": "XLE", "side": "sell", "shares": 1.0, "type": "market",
                    "limit": None, "decision_price": 100.0, "target_weight": 0.0}]
    b.s.unsettled = [[str(d2.date() + pd.Timedelta(days=3)), 1.0]]
    b.s.funded_by_unsettled["XLE"] = str(d2.date() + pd.Timedelta(days=3))
    b.step(data, d2)
    assert len(b.s.good_faith_violations) == 1


def test_stop_rule_halts_and_alerts(tmp_path, data):
    tight = StopRules(max_drawdown=-0.0001, max_days_underwater=10_000, max_exec_cost_bps=100.0)
    b = _run(_book(tmp_path, data, "halt", stop=tight), data, 899)
    assert b.s.halted and "drawdown" in b.s.halt_reasons[0]
    assert "STOP RULE" in (tmp_path / "halt" / "alerts.log").read_text()
    halted_at = b.s.last_date
    n_orders = len(pd.read_csv(tmp_path / "halt" / "orders.csv"))
    _run(b, data, 899)
    assert len(pd.read_csv(tmp_path / "halt" / "orders.csv")) == n_orders and b.s.last_date >= halted_at


def test_stop_rules_use_only_pre_start_history():
    idx = pd.bdate_range("2000-01-03", periods=1500)
    r = pd.Series(np.random.default_rng(0).normal(0.0004, 0.01, 1500), index=idx)
    start = idx[1000]
    a = stop_rules_from_history(r, start, samples=300)
    r2 = r.copy()
    r2[idx >= start] = -0.05
    assert a == stop_rules_from_history(r2, start, samples=300)
    assert -0.6 < a.max_drawdown < 0 and a.max_days_underwater > 0


def test_complete_sessions_excludes_partial_today():
    idx = pd.bdate_range("2026-12-01", "2026-12-04")
    morning = dt.datetime(2026, 12, 4, 15, 0, tzinfo=dt.timezone.utc)   # 10:00 ET
    evening = dt.datetime(2026, 12, 4, 23, 30, tzinfo=dt.timezone.utc)  # 18:30 ET
    assert complete_sessions(idx, morning)[-1] == pd.Timestamp("2026-12-03")
    assert complete_sessions(idx, evening)[-1] == pd.Timestamp("2026-12-04")


def test_launchd_plist_is_valid():
    p = plistlib.loads(launchd_plist("/py", "/repo").encode())
    assert p["Label"] == "com.yardstick.watcher"
    assert sorted(x["Weekday"] for x in p["StartCalendarInterval"]) == [1, 2, 3, 4, 5]
    assert "run" in p["ProgramArguments"]


def test_backup_and_tamper_detection(tmp_path):
    src = tmp_path / "paper"
    (src / "book").mkdir(parents=True)
    (src / "book" / "equity.csv").write_text("a,b\n1,2\n")
    out = backup([src], tmp_path / "dest")
    assert verify_backup(out) == []
    (out / "paper" / "book" / "equity.csv").write_text("tampered")
    assert verify_backup(out) == ["paper/book/equity.csv"]


def test_snapshot_detects_vendor_revisions(tmp_path):
    cache = tmp_path / "cache"
    cache.mkdir()
    pd.DataFrame({"Date": ["2026-01-02", "2026-01-05"], "Close": [1.0, 2.0]}).to_csv(cache / "SPY.csv", index=False)
    snap = snapshot(cache, tmp_path / "snaps")
    assert json.loads((snap / "MANIFEST.json").read_text())["files"]["SPY.csv"]["rows"] == 2
    pd.DataFrame({"Date": ["2026-01-02", "2026-01-05"], "Close": [1.0, 2.5]}).to_csv(cache / "SPY.csv", index=False)
    assert revisions_since(snap, cache) == {"SPY": 1}


def test_first_day_has_no_interest_and_starts_at_initial_cash(tmp_path, data):
    b = _book(tmp_path, data, "first")
    b.step(data, data.index[400])
    assert b.equity_curve()["equity"].iloc[0] == pytest.approx(1000.0)


def test_validate_flags_stale_prices():
    from yardstick.data import validate
    idx = pd.bdate_range("2026-01-01", periods=8)
    df = pd.DataFrame({"Open": 1.0, "High": 1.0, "Low": 1.0, "Close": [1, 2, 2, 2, 2, 3, 4, 5.0],
                       "Adj Close": 1.0}, index=idx)
    assert validate({"X": df})["X"]["stale_runs_3plus"] == 1
