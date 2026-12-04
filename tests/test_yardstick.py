import numpy as np
import pandas as pd
import pytest

from yardstick import config
from yardstick.bootstrap import paired_gap, stationary_indices
from yardstick.candidates import pairs as pairs_mod
from yardstick.candidates import realized_vol as rv_mod
from yardstick.candidates import shrinkage as sh_mod
from yardstick.data import MarketData, build_cash_returns, synthetic_market
from yardstick.engine import run_backtest
from yardstick.evaluate import compare_to_matched_blend, matched_blend
from yardstick.metrics import excess_sharpe, max_drawdown
from yardstick.signals import check_targets, trend_momentum_targets


@pytest.fixture(scope="module")
def md():
    return synthetic_market(1200, seed=3)


def _one_asset(opens, closes, cash=0.0):
    idx = pd.bdate_range("2020-01-01", periods=len(closes))
    o = pd.DataFrame({"A": opens}, index=idx)
    c = pd.DataFrame({"A": closes}, index=idx)
    return MarketData(o, np.maximum(o, c), np.minimum(o, c), c, pd.Series(cash, index=idx))


# --- frozen benchmark -------------------------------------------------------
def test_primary_is_frozen():
    assert config.PRIMARY.fingerprint() == config.PRIMARY_FINGERPRINT
    assert config.PRIMARY.universe == ("SPY", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY")
    assert (config.PRIMARY.sma_window, config.PRIMARY.mom_lookback, config.PRIMARY.mom_skip,
            config.PRIMARY.top_k, config.PRIMARY.hold_rank) == (200, 252, 21, 3, 5)
    assert config.COST_PER_SIDE == 0.0002 and config.MAX_WEIGHT == 0.5


def test_ablation_does_not_share_fingerprint():
    assert all(a.fingerprint() != config.PRIMARY_FINGERPRINT for a in config.ABLATIONS)


# --- signals ------------------------------------------------------------------
def test_targets_use_only_past_prices(md):
    base = trend_momentum_targets(md.close, config.PRIMARY)
    cut = md.close.index[900]
    shocked = md.close.copy()
    shocked.loc[shocked.index > cut] *= np.linspace(0.3, 3.0, (shocked.index > cut).sum())[:, None]
    alt = trend_momentum_targets(shocked, config.PRIMARY)
    pd.testing.assert_frame_equal(base.loc[:cut], alt.loc[:cut])


def test_targets_respect_constraints(md):
    t = trend_momentum_targets(md.close, config.PRIMARY).dropna()
    assert (t >= 0).all().all()
    assert (t <= config.MAX_WEIGHT + 1e-12).all().all()
    assert (t.sum(axis=1) <= 1 + 1e-12).all()
    assert ((t > 0).sum(axis=1) <= config.PRIMARY.top_k).all()
    assert set(np.round(np.unique(t.to_numpy()), 10)) <= {0.0, round(1 / 3, 10)}


@pytest.mark.parametrize("bad", [{"A": 0.6}, {"A": -0.1}, {"A": 0.5, "B": 0.5, "C": 0.1}])
def test_check_targets_rejects(bad):
    with pytest.raises(ValueError):
        check_targets(pd.DataFrame([bad]))


# --- execution timing and costs ----------------------------------------------
def test_overnight_gap_belongs_to_old_weights():
    # decide 50% at close of day 0, fill at open of day 1
    md = _one_asset(opens=[100, 110, 133.1, 133.1], closes=[100, 121, 133.1, 133.1])
    dec = pd.DataFrame({"A": [0.5, 0.5, 0.5, 0.5]}, index=md.index)
    res = run_backtest(md, dec, "t")
    r = res.returns
    # day 1: gap 100->110 earned by the old (all-cash) book; then buy 0.5 at 2bp; 110->121 intraday
    assert r.iloc[0] == pytest.approx((1 - 0.0002 * 0.5) * (1 + 0.5 * 0.10) - 1)
    # day 2: drifted weight earns the 121->133.1 gap; no trade (target unchanged); flat intraday
    w1 = 0.5 * 1.10 / 1.05
    assert r.iloc[1] == pytest.approx(w1 * 0.10)
    assert res.traded.iloc[1] == 0.0


def test_cost_is_two_bp_per_side():
    idx = pd.bdate_range("2020-01-01", periods=3)
    flat = pd.DataFrame({"A": [100.0] * 3, "B": [50.0] * 3}, index=idx)
    md = MarketData(flat, flat, flat, flat, pd.Series(0.0, index=idx))
    dec = pd.DataFrame({"A": [0.5, 0.0, 0.0], "B": [0.0, 0.5, 0.5]}, index=idx)
    res = run_backtest(md, dec, "t")
    assert res.traded.iloc[0] == pytest.approx(0.5)            # buy A
    assert res.traded.iloc[1] == pytest.approx(1.0)            # sell A, buy B
    assert res.costs.iloc[1] == pytest.approx(0.0002 * 1.0)
    assert res.returns.iloc[1] == pytest.approx(-0.0002)


def test_cash_accrues_when_uninvested():
    md = _one_asset(opens=[100] * 3, closes=[100] * 3, cash=0.001)
    dec = pd.DataFrame({"A": [0.0] * 3}, index=md.index)
    res = run_backtest(md, dec, "t")
    assert res.returns.iloc[0] == pytest.approx(0.001)


# --- cash series ---------------------------------------------------------------
def test_cash_uses_lagged_tbill_then_bil():
    idx = pd.DatetimeIndex(["2007-05-25", "2007-05-29", "2007-05-30", "2007-05-31", "2007-06-01"])
    dtb3 = pd.Series([4.0, 5.0, 6.0, 7.0, 8.0], index=idx)
    bil = pd.Series([100.0, 100.0, 100.0, 100.5, 101.0], index=idx)
    cash = build_cash_returns(idx, bil, dtb3, switch_date="2007-05-30")
    assert cash.loc["2007-05-29"] == pytest.approx(0.04 * 4 / 360)   # yield of 05-25, 4 calendar days
    assert cash.loc["2007-05-30"] == pytest.approx(0.05 * 1 / 360)   # still T-bill on the switch date
    assert cash.loc["2007-05-31"] == pytest.approx(0.005)            # BIL strictly after
    assert cash.loc["2007-06-01"] == pytest.approx(101 / 100.5 - 1)


# --- blend, metrics, bootstrap --------------------------------------------------
def test_matched_blend_matches_equity_weight(md):
    res = run_backtest(md, trend_momentum_targets(md.close, config.PRIMARY), "P")
    cmp_ = compare_to_matched_blend(md, res, bootstrap=False)
    assert cmp_.blend.returns.index.equals(res.returns.index)
    assert cmp_.blend_stats["avg_equity_weight"] == pytest.approx(cmp_.strategy_stats["avg_equity_weight"], abs=0.02)
    assert set(cmp_.verdict) >= {"shallower_max_drawdown", "sharpe_within_0.20", "meets_preregistered_target"}


def test_blend_above_cap_is_allowed_for_comparison(md):
    b = matched_blend(md, 0.8, md.index[300])
    assert b.equity_weight.mean() == pytest.approx(0.8, abs=0.02)


def test_metrics_simple_cases():
    assert max_drawdown(np.array([0.1, -0.5, 0.2])) == pytest.approx(-0.5)
    r = np.array([0.01, -0.01] * 50)
    assert excess_sharpe(r, np.zeros_like(r)) == pytest.approx(0.0, abs=1e-9)


def test_bootstrap_identical_series_has_zero_gap():
    rng = np.random.default_rng(1)
    r = rng.normal(0.0004, 0.01, 800)
    c = np.full(800, 0.0001)
    b = paired_gap(r, r, c, samples=50, mean_block=20, seed=1)
    assert b["sharpe_gap"]["p5"] == pytest.approx(0.0) and b["sharpe_gap"]["p95"] == pytest.approx(0.0)
    assert b == paired_gap(r, r, c, samples=50, mean_block=20, seed=1)


def test_stationary_indices_blocks():
    idx = stationary_indices(1000, 50, np.random.default_rng(0))
    assert idx.min() >= 0 and idx.max() < 1000
    steps = np.diff(idx) % 1000
    assert np.mean(steps == 1) > 0.9  # mostly contiguous


# --- candidates -----------------------------------------------------------------
def test_har_forecast_uses_only_past(md):
    rv = rv_mod.realized_variance(md)
    f1 = rv_mod.forecast_har(rv, min_train=300, refit_every=21)
    cut = rv.index[700]
    rv2 = rv.copy()
    rv2.loc[rv2.index > cut] *= 10
    f2 = rv_mod.forecast_har(rv2, min_train=300, refit_every=21)
    pd.testing.assert_series_equal(f1.loc[:cut], f2.loc[:cut])
    assert f1.dropna().gt(0).all()


def test_vol_overlay_scales_down_on_grid(md):
    prim = trend_momentum_targets(md.close, config.PRIMARY)
    rv = rv_mod.realized_variance(md)
    out = rv_mod.vol_overlay_targets(prim, rv_mod.forecast_har(rv, min_train=300))
    both = out.dropna(how="all").index
    ratio = (out.loc[both].sum(axis=1) / prim.loc[both].sum(axis=1)).dropna()
    assert (ratio <= 1 + 1e-12).all()
    assert np.allclose(np.round(ratio * 10), ratio * 10)
    check_targets(out)


def test_pairs_targets_past_only_and_long_only(md):
    close = md.close[["SPY", "XLB", "XLE", "XLF"]]
    t1 = pairs_mod.pairs_targets(close, formation_days=200, trading_days=50)
    cut = close.index[700]
    c2 = close.copy()
    c2.loc[c2.index > cut] *= 1.7
    t2 = pairs_mod.pairs_targets(c2, formation_days=200, trading_days=50)
    pd.testing.assert_frame_equal(t1.loc[:cut], t2.loc[:cut])
    check_targets(t1)


def test_ledoit_wolf_properties():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(40, 30))  # T < N: sample covariance is singular
    S, d = sh_mod.ledoit_wolf(X)
    assert 0 <= d <= 1
    assert np.linalg.eigvalsh(S).min() > 0
    # far from the identity target and many observations: little shrinkage needed
    Y = rng.normal(size=(5000, 5)) * np.array([1.0, 2.0, 4.0, 8.0, 16.0])
    _, d_big = sh_mod.ledoit_wolf(Y)
    assert d_big < 0.05 < d


def test_min_variance_respects_cap_and_total():
    cov = np.diag([0.01, 0.02, 0.5])
    w = sh_mod.min_variance(cov, total=2 / 3, cap=0.5)
    assert w.sum() == pytest.approx(2 / 3) and (w <= 0.5 + 1e-9).all() and (w >= -1e-12).all()


def test_shrinkage_sleeve_keeps_primary_selection(md):
    prim = trend_momentum_targets(md.close, config.PRIMARY)
    out = sh_mod.shrinkage_minvar_targets(prim, md.close)
    rows = prim.dropna().index
    assert ((out.loc[rows] > 0) <= (prim.loc[rows] > 0)).all().all()
    assert np.allclose(out.loc[rows].sum(axis=1), prim.loc[rows].sum(axis=1))
    check_targets(out)
