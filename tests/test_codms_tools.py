"""Mechanics for HAR, Ledoit-Wolf weights, and the cointegration veto."""

from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pytest

from algorithms.codms.engine import Panel
from algorithms.codms.har import garman_klass, har_variance_forecast
from algorithms.codms.pairs import is_cointegrated, mackinnon_5pct, rich_veto, spread_snapshot
from algorithms.codms.shrinkage import allocate, ledoit_wolf, long_only_min_variance
from algorithms.codms.tools import _spread_weights, run_tools
from algorithms.codms.tools_spec import TOOLS, ToolsSpec


def test_tools_constants_stay_locked():
    assert TOOLS.har_week == 5
    assert TOOLS.har_month == 21
    assert TOOLS.har_ols == 252
    assert TOOLS.cov_lookback == 252
    assert TOOLS.pair_lookback == 252
    assert TOOLS.pair_z_enter == 2.0
    assert TOOLS.pair_z_exit == 0.5
    assert TOOLS.pair_hedge_min == 0.25
    assert TOOLS.pair_hedge_max == 4.0
    assert TOOLS.borrow_annual == 0.005
    assert TOOLS.weight_band == 0.10
    assert TOOLS.max_name_weight == 0.50
    assert TOOLS.vol_target == 0.16
    assert TOOLS.use_har and TOOLS.use_shrink and TOOLS.use_pairs


def test_garman_klass_matches_the_range_formula():
    variance = garman_klass(np.array([100.0]), np.array([110.0]), np.array([100.0]), np.array([100.0]))
    expected = 0.5 * np.log(1.1) ** 2
    assert variance[0] == pytest.approx(expected)
    flat = garman_klass(np.array([100.0]), np.array([100.0]), np.array([100.0]), np.array([100.0]))
    assert flat[0] == pytest.approx(0.0)


def test_har_forecast_does_not_use_later_variance():
    rng = np.random.default_rng(0)
    variance = 1e-4 * (1.0 + rng.random(300))
    base = har_variance_forecast(variance, week=5, month=10, ols_window=40)
    shocked = variance.copy()
    shocked[-5:] *= 20
    later = har_variance_forecast(shocked, week=5, month=10, ols_window=40)
    assert np.isfinite(base[-1])
    assert np.allclose(base[:-8], later[:-8], equal_nan=True)


def test_shrinkage_intensity_stays_inside_the_unit_interval_and_falls_as_the_sample_grows():
    covariance = np.array([[0.4, 0.2], [0.2, 0.8]])
    small = np.random.default_rng(0).multivariate_normal([0.0, 0.0], covariance, size=50)
    large = np.random.default_rng(0).multivariate_normal([0.0, 0.0], covariance, size=4000)
    _, small_intensity = ledoit_wolf(small)
    _, large_intensity = ledoit_wolf(large)
    assert 0.0 <= large_intensity < small_intensity <= 1.0


def test_minimum_variance_puts_more_weight_on_the_calmer_name():
    weights = long_only_min_variance(np.diag([1.0, 4.0]))
    assert weights == pytest.approx(np.array([0.8, 0.2]))


def test_cap_sends_the_excess_to_cash():
    weights = allocate(("A", "B"), np.array([0.8, 0.2]), 1.0, 0.50, "CASH")
    assert weights["A"] == pytest.approx(0.5)
    assert weights["B"] == pytest.approx(0.2)
    assert weights["CASH"] == pytest.approx(0.3)
    assert sum(weights.values()) == pytest.approx(1.0)


def test_mackinnon_finite_sample_gate_is_stricter_than_the_asymptote():
    asymptote = mackinnon_5pct(100_000)
    assert asymptote == pytest.approx(-3.33613, abs=1e-4)
    assert mackinnon_5pct(250) < asymptote


def test_a_stationary_spread_passes_and_two_walks_do_not():
    spec = _short_spec(pair_lookback=200)
    rng = np.random.default_rng(0)
    spy = np.exp(np.cumsum(rng.normal(0.0, 0.01, 260)))
    noise = np.zeros(260)
    for t in range(1, 260):
        noise[t] = 0.15 * noise[t - 1] + rng.normal(0.0, 0.002)
    sector = spy * np.exp(noise)
    _beta, _z, t_stat = spread_snapshot(sector, spy, 259, spec)
    assert is_cointegrated(t_stat, spec.pair_lookback - 2)

    other = np.random.default_rng(1)
    left = np.exp(np.cumsum(other.normal(0.0, 0.01, 260)))
    right = np.exp(np.cumsum(other.normal(0.0, 0.01, 260)))
    _beta, _z, independent = spread_snapshot(left, right, 259, spec)
    assert not is_cointegrated(independent, spec.pair_lookback - 2)


def test_only_a_rich_cointegrated_sector_is_vetoed():
    assert rich_veto(1.0, 2.5, -4.0, 250, TOOLS)
    assert not rich_veto(1.0, -2.5, -4.0, 250, TOOLS)
    assert not rich_veto(1.0, 2.5, -1.0, 250, TOOLS)
    assert not rich_veto(0.05, 3.0, -6.0, 250, TOOLS)


def test_spread_weights_are_hedged_and_funded():
    spec = _short_spec(pair_lookback=80)
    spy = np.exp(np.linspace(0.0, 0.4, 120))
    sector = spy * np.exp(np.sin(np.linspace(0.0, 6.0, 120)) * 0.01)
    panel_close = np.column_stack([spy, sector])
    weights = _spread_weights((1, 1), ("SPY", "XLE"), 0, panel_close, 119, spec)
    assert sum(weights.values()) == pytest.approx(1.0)
    gross = abs(weights["SPY"]) + abs(weights["XLE"])
    assert gross == pytest.approx(1.0)
    assert weights["XLE"] > 0
    assert weights["SPY"] < 0


def test_tools_book_stays_long_only_and_ignores_a_future_price_shock():
    panel, high, low = _market(160)
    spec = _short_spec()
    base = run_tools(panel, high, low, spec)
    shocked_close = panel.close.copy()
    shocked_open = panel.open.copy()
    shocked_high = high.copy()
    shocked_low = low.copy()
    shocked_close[-8:] *= 3
    shocked_open[-8:] *= 3
    shocked_high[-8:] *= 3
    shocked_low[-8:] *= 3
    later = run_tools(
        Panel(list(panel.dates), panel.tickers, shocked_open, shocked_close, panel.cash_close.copy()),
        shocked_high,
        shocked_low,
        spec,
    )
    assert later.weights[:-12] == base.weights[:-12]
    for row in base.weights:
        assert sum(row.values()) == pytest.approx(1.0)
        assert all(weight >= -1e-12 for weight in row.values())
        assert all(weight <= spec.max_name_weight + 1e-12 for name, weight in row.items() if name != "CASH")


def _short_spec(**overrides: object) -> ToolsSpec:
    base = dict(
        mom_lookback=30,
        mom_skip=5,
        sma_window=15,
        vol_lookback_fallback=10,
        har_week=5,
        har_month=10,
        har_ols=30,
        cov_lookback=30,
        pair_lookback=40,
        weight_band=0.10,
        max_name_weight=0.50,
        vol_target=0.16,
    )
    base.update(overrides)
    return ToolsSpec(**base)


def _market(n: int) -> tuple[Panel, np.ndarray, np.ndarray]:
    spy = 100.0 * 1.001 ** np.arange(n)
    sector = 100.0 * 1.0015 ** np.arange(n)
    close = np.column_stack([spy, sector])
    open_ = close.copy()
    open_[1:] = close[:-1]
    high = np.maximum(open_, close) * 1.005
    low = np.minimum(open_, close) * 0.995
    panel = Panel(
        dates=[date(2018, 1, 1) + timedelta(days=i) for i in range(n)],
        tickers=("SPY", "XLE"),
        open=open_,
        close=close,
        cash_close=np.ones(n),
    )
    return panel, high, low
