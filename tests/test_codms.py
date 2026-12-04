"""Mechanics of CODMS, locked before any market-data result is used to edit rules."""

from __future__ import annotations

import math
from datetime import date, timedelta

import numpy as np
import pytest

from algorithms.codms.engine import Panel, run
from algorithms.codms.metrics import (
    expected_max_sharpe,
    probabilistic_sharpe,
    sharpe_standard_error,
    summarize,
)
from algorithms.codms.portfolio import (
    CASH,
    account_day,
    choose_names,
    target_weights,
    update_budget,
)
from algorithms.codms.signals import equity_budget, momentum, simple_moving_average
from algorithms.codms.spec import PRIMARY, SHARPE_GAP_TOLERANCE, Spec


def test_primary_rules_stay_locked():
    assert PRIMARY.mom_lookback == 252
    assert PRIMARY.mom_skip == 21
    assert PRIMARY.sma_window == 200
    assert PRIMARY.top_k == 2
    assert PRIMARY.max_name_weight == 0.50
    assert PRIMARY.vol_lookback == 63
    assert PRIMARY.vol_target == 0.16
    assert PRIMARY.vol_band == 0.10
    assert PRIMARY.min_hold == 10
    assert PRIMARY.mom_buffer == 0.02
    assert PRIMARY.cost_per_side == 0.0002
    assert PRIMARY.rank_side == "top"
    assert PRIMARY.decision_calendar == "daily"
    assert PRIMARY.placebo is False
    assert SHARPE_GAP_TOLERANCE == 0.20


def test_momentum_uses_the_skipped_window_only():
    close = np.full((260, 1), 100.0)
    close[0, 0] = 100.0
    close[231, 0] = 150.0
    spec = Spec()
    mom = momentum(close, spec)
    assert mom[251, 0] != mom[251, 0]  # still NaN; window ends at 252
    assert mom[252, 0] == pytest.approx(0.50)
    # A later price must not change the value already fixed at t=252.
    shocked = close.copy()
    shocked[259, 0] = 999.0
    assert momentum(shocked, spec)[252, 0] == pytest.approx(0.50)


def test_sma_is_the_trailing_window_and_resumes_after_a_gap():
    close = np.ones((210, 1))
    close[199, 0] = 201.0
    sma = simple_moving_average(close, 200)
    assert np.isnan(sma[198, 0])
    assert sma[199, 0] == pytest.approx(2.0)
    gapped = np.ones((30, 1))
    gapped[10, 0] = np.nan
    out = simple_moving_average(gapped, 5)
    assert np.isnan(out[10, 0])
    assert np.isnan(out[14, 0])
    assert out[15, 0] == pytest.approx(1.0)


def test_risk_exit_overrides_the_minimum_hold():
    chosen = choose_names(
        ("A",),
        {"A": 5},
        5,
        ("B",),
        {"B": 0.2},
        top_k=1,
        min_hold=10,
        buffer=0.02,
    )
    assert chosen == ("B",)


def test_minimum_hold_blocks_a_better_name():
    chosen = choose_names(
        ("A",),
        {"A": 5},
        6,
        ("B", "A"),
        {"A": 0.01, "B": 0.99},
        top_k=1,
        min_hold=10,
        buffer=0.02,
    )
    assert chosen == ("A",)


def test_buffer_blocks_a_small_rank_change_and_allows_a_large_one():
    small = choose_names(
        ("A",),
        {"A": 0},
        20,
        ("B", "A"),
        {"A": 0.10, "B": 0.11},
        top_k=1,
        min_hold=10,
        buffer=0.02,
    )
    large = choose_names(
        ("A",),
        {"A": 0},
        20,
        ("B", "A"),
        {"A": 0.10, "B": 0.13},
        top_k=1,
        min_hold=10,
        buffer=0.02,
    )
    assert small == ("A",)
    assert large == ("B",)


def test_empty_book_fills_the_top_slots_and_cash_when_nobody_qualifies():
    filled = choose_names(
        (),
        {},
        0,
        ("A", "B", "C"),
        {"A": 0.3, "B": 0.2, "C": 0.1},
        top_k=2,
        min_hold=10,
        buffer=0.02,
    )
    empty = choose_names((), {}, 30, (), {}, top_k=2, min_hold=10, buffer=0.02)
    assert filled == ("A", "B")
    assert empty == ()


def test_weights_are_long_only_capped_and_sum_to_one():
    two = target_weights(("A", "B"), 1.0, 0.50)
    one = target_weights(("A",), 1.0, 0.50)
    none = target_weights((), 0.8, 0.50)
    assert two == {"A": 0.5, "B": 0.5, CASH: 0.0}
    assert one["A"] == pytest.approx(0.5)
    assert one[CASH] == pytest.approx(0.5)
    assert none == {CASH: 1.0}
    assert sum(two.values()) == pytest.approx(1.0)
    assert max(two.values()) <= 0.50 + 1e-12


def test_vol_budget_never_leveres_and_ignores_a_small_change():
    assert equity_budget(0.10, PRIMARY) == 1.0
    assert equity_budget(0.32, PRIMARY) == pytest.approx(0.5)
    assert equity_budget(float("nan"), PRIMARY) == 1.0
    assert update_budget(0.50, 0.55, 0.10, False) == 0.50
    assert update_budget(0.50, 0.61, 0.10, False) == pytest.approx(0.61)
    assert update_budget(0.50, 0.55, 0.10, True) == pytest.approx(0.55)


def test_gap_is_earned_by_the_old_book_and_cost_is_paid_at_the_open():
    gap = {"SPY": 0.10, CASH: 0.0}
    intra = {"SPY": 0.0, CASH: 0.0}
    gross, cost = account_day(gap, intra, {"SPY": 1.0}, {CASH: 1.0}, 0.0002)
    assert cost == pytest.approx(0.0004)
    assert gross == pytest.approx(1.10 * (1.0 - 0.0004) - 1.0)

    same = {"SPY": 0.5, CASH: 0.5}
    gap = {"SPY": 0.02, CASH: 0.0}
    intra = {"SPY": 0.03, CASH: 0.0001}
    # Target weights are restored at the open, so this is not the share-weighted
    # close-to-close return. Gap drift is reset and, by the pre-registered
    # turnover definition, not charged when the targets themselves do not change.
    gap_return = 0.5 * 0.02
    intra_return = 0.5 * 0.03 + 0.5 * 0.0001
    gross, cost = account_day(gap, intra, same, same, 0.0002)
    assert cost == pytest.approx(0.0)
    assert gross == pytest.approx((1.0 + gap_return) * (1.0 + intra_return) - 1.0)


def test_cost_lowers_wealth_when_the_book_trades():
    panel = _trend_panel()
    free = run(panel, _short(cost_per_side=0.0))
    paid = run(panel, _short(cost_per_side=0.01))
    assert paid.costs.sum() > 0
    assert np.prod(1.0 + paid.returns) < np.prod(1.0 + free.returns)


def test_downtrend_stays_in_cash_and_uptrend_avoids_the_loser():
    down = _geometric("SPY", 180, 0.997)
    cash_book = run(_panel({"SPY": down}), _short())
    assert cash_book.equity_weight.max() == 0.0

    up = _geometric("SPY", 180, 1.001)
    loser = _geometric("DN", 180, 0.999)
    book = run(_panel({"SPY": up, "DN": loser}), _short())
    assert max(row.get("SPY", 0.0) for row in book.weights) > 0.2
    assert all(row.get("DN", 0.0) == 0.0 for row in book.weights)
    assert all(abs(sum(row.values()) - 1.0) < 1e-9 for row in book.weights)
    assert all(weight >= -1e-12 for row in book.weights for weight in row.values())
    assert all(row.get(name, 0.0) <= 0.50 + 1e-12 for row in book.weights for name in row)


def test_a_held_day_matches_close_to_close_weights():
    book = run(_panel({"SPY": _geometric("SPY", 180, 1.001)}), _short())
    matched = False
    for i in range(len(book.returns)):
        if book.turnover[i] != 0:
            continue
        row = book.weights[i]
        expected = row.get("SPY", 0.0) * book.spy_returns[i] + row.get(CASH, 0.0) * book.cash_returns[i]
        assert book.returns[i] == pytest.approx(expected)
        matched = True
    assert matched


def test_crash_overrides_the_hold_and_ends_in_cash():
    close = np.empty(160)
    close[0] = 100.0
    for t in range(1, 90):
        close[t] = close[t - 1] * 1.01
    for t in range(90, 160):
        close[t] = close[t - 1] * 0.97
    book = run(
        _panel({"SPY": close}),
        _short(max_name_weight=1.0, vol_target=100.0, min_hold=8),
    )
    assert book.equity_weight.max() > 0.5
    assert book.equity_weight[-1] == 0.0


def test_future_prices_do_not_change_past_targets():
    panel = _panel(
        {
            "SPY": _geometric("SPY", 240, 1.0008),
            "XLE": _geometric("XLE", 240, 1.0012),
            "XLU": _geometric("XLU", 240, 0.9995),
        }
    )
    base = run(panel, _short())
    shocked = Panel(
        dates=list(panel.dates),
        tickers=panel.tickers,
        open=panel.open.copy(),
        close=panel.close.copy(),
        cash_close=panel.cash_close.copy(),
    )
    shocked.close[-10:, :] *= 3.0
    shocked.open[-10:, :] *= 3.0
    later = run(shocked, _short())
    assert later.held[:-12] == base.held[:-12]
    assert later.weights[:-12] == base.weights[:-12]


def test_placebo_is_deterministic_for_a_fixed_seed():
    panel = _panel(
        {
            "SPY": _geometric("SPY", 160, 1.001),
            "XLE": _geometric("XLE", 160, 1.002),
            "XLU": _geometric("XLU", 160, 1.0015),
        }
    )
    spec = _short(placebo=True, placebo_seed=7)
    first = run(panel, spec)
    second = run(panel, spec)
    assert np.array_equal(first.returns, second.returns)


def test_month_end_book_does_not_trade_every_session():
    panel = _panel({"SPY": _geometric("SPY", 400, 1.001), "XLE": _geometric("XLE", 400, 1.0005)})
    book = run(panel, _short(decision_calendar="month_end", min_hold=0))
    trade_days = int(np.sum(book.turnover > 1e-12))
    assert trade_days < 40
    assert trade_days >= 1


def test_fred_observation_date_column_is_a_yield(tmp_path):
    from algorithms.codms.data import _read_yields

    path = tmp_path / "DGS3MO.csv"
    path.write_text("observation_date,DGS3MO\n2000-01-03,5.48\n2000-01-04,\n")
    yields = _read_yields(path)
    assert yields[date(2000, 1, 3)] == pytest.approx(0.0548)
    assert date(2000, 1, 4) not in yields


def test_cash_earns_the_lagged_bill_before_bil():
    from algorithms.codms.data import _cash_index

    days = [date(2000, 1, 3), date(2000, 1, 4), date(2000, 1, 5)]
    index, source = _cash_index(days, {}, {date(2000, 1, 3): 0.05})
    daily = (1.05) ** (1.0 / 252) - 1.0
    assert index[1] == pytest.approx(1.0 + daily)
    assert index[2] == pytest.approx((1.0 + daily) ** 2)
    assert "DGS3MO" in source


def test_inference_helpers_move_in_the_right_direction():
    assert sharpe_standard_error(0.5, 10) == pytest.approx(math.sqrt(1.125 / 10))
    assert expected_max_sharpe(1.0, 1) == 0.0
    assert 1.0 < expected_max_sharpe(1.0, 20) < 3.0
    rng = np.random.default_rng(1)
    strong = rng.normal(0.002, 0.01, 1500)
    weak = rng.normal(-0.002, 0.01, 1500)
    normal = rng.normal(0.0, 0.01, 20000)
    strong_stats = summarize(strong, np.zeros_like(strong), 252)
    weak_stats = summarize(weak, np.zeros_like(weak), 252)
    normal_stats = summarize(normal, np.zeros_like(normal), 252)
    assert probabilistic_sharpe(
        strong_stats["sharpe_daily"], strong_stats["sessions"], strong_stats["skew"], strong_stats["kurtosis"]
    ) > 0.99
    assert probabilistic_sharpe(
        weak_stats["sharpe_daily"], weak_stats["sessions"], weak_stats["skew"], weak_stats["kurtosis"]
    ) < 0.05
    assert 2.6 < normal_stats["kurtosis"] < 3.4


def _short(**overrides: object) -> Spec:
    base = dict(
        mom_lookback=30,
        mom_skip=5,
        sma_window=10,
        vol_lookback=10,
        vol_target=1.0,
        vol_band=0.10,
        min_hold=3,
        mom_buffer=0.02,
        top_k=1,
        max_name_weight=0.50,
        cost_per_side=0.0002,
    )
    base.update(overrides)
    return Spec(**base)


def _geometric(name: str, n: int, growth: float) -> np.ndarray:
    del name
    return 100.0 * growth ** np.arange(n)


def _panel(closes: dict[str, np.ndarray]) -> Panel:
    tickers = tuple(closes)
    stacked = np.column_stack([np.asarray(closes[name], dtype=float) for name in tickers])
    opens = stacked.copy()
    opens[1:] = stacked[:-1]
    n = stacked.shape[0]
    return Panel(
        dates=[date(2018, 1, 1) + timedelta(days=i) for i in range(n)],
        tickers=tickers,
        open=opens,
        close=stacked,
        cash_close=np.ones(n),
    )


def _trend_panel() -> Panel:
    return _panel({"SPY": _geometric("SPY", 180, 1.002), "XLE": _geometric("XLE", 180, 1.0002)})
