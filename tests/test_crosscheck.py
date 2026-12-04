"""Cross-checks against independent implementations and established libraries.

* Engine vs a share-and-dollar accounting simulator written separately here.
* Ledoit-Wolf vs scikit-learn's ``LedoitWolf``.
* HAR refit vs statsmodels OLS.
* Garman-Klass vs a hand calculation.
* Engle-Granger selection: false-positive rate on independent random walks and
  power / hedge ratio on a constructed cointegrated pair.
* Metrics vs plain pandas formulas.
* Bootstrap block length and coverage.
"""

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm

from yardstick import config
from yardstick.bootstrap import stationary_indices
from yardstick.candidates import pairs as pairs_mod
from yardstick.candidates import realized_vol as rv_mod
from yardstick.candidates import shrinkage as sh_mod
from yardstick.data import MarketData, synthetic_market
from yardstick.engine import run_backtest
from yardstick.metrics import summarize
from yardstick.signals import trend_momentum_targets


# ---------------------------------------------------------------------------
# Independent simulator: tracks share counts and cash dollars, never weights.
# ---------------------------------------------------------------------------
def share_simulator(md: MarketData, decisions: pd.DataFrame, cost_per_side: float) -> pd.Series:
    tick = list(decisions.columns)
    O = md.open[tick]
    C = md.close[tick]
    cash_r = md.cash_return.reindex(md.index).fillna(0.0)
    exec_t = decisions.reindex(md.index).shift(1)
    start = exec_t.dropna(how="all").index[0]
    shares = pd.Series(0.0, index=tick)
    cash = 1.0
    last = None
    prev_value = 1.0
    out = {}
    for d in md.index[md.index >= start]:
        half = (1.0 + cash_r[d]) ** 0.5
        cash *= half                                   # cash interest, first half
        held = shares[shares != 0]
        v_open = float((held * O.loc[d, held.index]).sum()) + cash
        tgt = exec_t.loc[d]
        if not tgt.isna().all():
            tgt = tgt.fillna(0.0)
            if last is None or not np.allclose(tgt.to_numpy(), last.to_numpy(), atol=1e-12):
                cur_w = (shares * O.loc[d].fillna(0.0)) / v_open
                fee = cost_per_side * float((tgt - cur_w).abs().sum()) * v_open
                v_after = v_open - fee
                dollars = tgt * v_after
                shares = (dollars / O.loc[d]).where(dollars > 0, 0.0).fillna(0.0)
                cash = v_after - float(dollars.sum())
                last = tgt
        cash *= half                                   # cash interest, second half
        held = shares[shares != 0]
        v_close = float((held * C.loc[d, held.index]).sum()) + cash
        out[d] = v_close / prev_value - 1.0
        prev_value = v_close
    return pd.Series(out)


@pytest.fixture(scope="module")
def md():
    return synthetic_market(1300, seed=11)


def _random_targets(md: MarketData, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    cols = list(md.close.columns)
    rows, cur = [], None
    for i in range(len(md.index)):
        if cur is None or rng.random() < 0.05:
            k = rng.integers(0, 4)
            names = rng.choice(cols, size=k, replace=False)
            w = rng.dirichlet(np.ones(k)) * rng.uniform(0.3, 1.0) if k else np.array([])
            w = np.minimum(w, config.MAX_WEIGHT)
            cur = pd.Series(0.0, index=cols)
            cur[list(names)] = w
        rows.append(cur.to_numpy())
    return pd.DataFrame(rows, index=md.index, columns=cols)


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_engine_matches_share_simulator_random_targets(md, seed):
    dec = _random_targets(md, seed)
    res = run_backtest(md, dec, "x")
    ref = share_simulator(md, dec, config.COST_PER_SIDE)
    pd.testing.assert_series_equal(res.returns, ref.reindex(res.returns.index), check_names=False,
                                   rtol=1e-10, atol=1e-13)


def test_engine_matches_share_simulator_primary(md):
    dec = trend_momentum_targets(md.close, config.PRIMARY)
    res = run_backtest(md, dec, "P")
    ref = share_simulator(md, dec, config.COST_PER_SIDE)
    pd.testing.assert_series_equal(res.returns, ref.reindex(res.returns.index), check_names=False,
                                   rtol=1e-10, atol=1e-13)


# ---------------------------------------------------------------------------
def test_ledoit_wolf_matches_sklearn():
    sk = pytest.importorskip("sklearn.covariance")
    rng = np.random.default_rng(5)
    for T, N in ((40, 30), (252, 10), (60, 10)):
        A = rng.normal(size=(N, N))
        X = rng.normal(size=(T, N)) @ A * 0.01 + 0.0005
        ours, delta = sh_mod.ledoit_wolf(X)
        ref = sk.LedoitWolf(assume_centered=False).fit(X)
        assert delta == pytest.approx(ref.shrinkage_, rel=1e-9, abs=1e-12)
        np.testing.assert_allclose(ours, ref.covariance_, rtol=1e-9, atol=1e-15)


def test_har_matches_statsmodels_ols(md):
    rv = rv_mod.realized_variance(md)
    min_train, every = 400, 21
    fc = rv_mod.forecast_har(rv, min_train=min_train, refit_every=every)
    X = rv_mod._har_design(rv)
    y = np.log(rv).shift(-1)
    for refit_t, use_t in ((min_train, min_train), (min_train + 2 * every, min_train + 2 * every + 7)):
        rows = pd.Series(np.arange(len(rv)) < refit_t, index=rv.index)
        ok = rows & X.notna().all(axis=1) & np.isfinite(y)
        fit = sm.OLS(y[ok], X[ok]).fit()
        s2 = float(np.var(fit.resid, ddof=X.shape[1]))
        manual = float(np.exp(X.iloc[use_t] @ fit.params + 0.5 * s2))
        assert fc.iloc[use_t] == pytest.approx(manual, rel=1e-10)


def test_garman_klass_by_hand():
    idx = pd.bdate_range("2021-01-01", periods=2)
    f = lambda v: pd.DataFrame({"SPY": v}, index=idx)  # noqa: E731
    md = MarketData(f([100.0, 102.0]), f([101.0, 105.0]), f([99.0, 101.0]), f([100.0, 104.0]),
                    pd.Series(0.0, index=idx))
    rv = rv_mod.realized_variance(md)
    o, h, l, c, pc = map(np.log, (102.0, 105.0, 101.0, 104.0, 100.0))
    expected = 0.5 * (h - l) ** 2 - (2 * np.log(2) - 1) * (c - o) ** 2 + (o - pc) ** 2
    assert rv.iloc[1] == pytest.approx(expected, rel=1e-12)


# ---------------------------------------------------------------------------
def test_engle_granger_false_positive_rate():
    rng = np.random.default_rng(42)
    trials, hits = 300, 0
    for _ in range(trials):
        x = np.cumsum(rng.normal(0, 0.01, 252))
        y = np.cumsum(rng.normal(0, 0.01, 252))
        hits += len(pairs_mod.formation(pd.DataFrame({"A": y, "B": x}), 0.05)) > 0
    rate = hits / trials
    assert 0.02 <= rate <= 0.09, rate  # nominal 5%


def test_engle_granger_power_and_hedge_ratio():
    rng = np.random.default_rng(7)
    found, betas = 0, []
    for _ in range(100):
        b = np.cumsum(rng.normal(0, 0.01, 252))
        e = np.zeros(252)
        for t in range(1, 252):
            e[t] = 0.5 * e[t - 1] + rng.normal(0, 0.003)
        a = 0.5 + 1.3 * b + e
        res = pairs_mod.formation(pd.DataFrame({"A": a, "B": b}), 0.05)
        if res:
            found += 1
            betas.append(res[0]["beta"])
    assert found >= 95
    assert np.median(betas) == pytest.approx(1.3, abs=0.05)


# ---------------------------------------------------------------------------
def test_metrics_match_plain_pandas():
    rng = np.random.default_rng(9)
    idx = pd.bdate_range("2010-01-01", periods=1000)
    r = pd.Series(rng.normal(0.0004, 0.012, 1000), index=idx)
    c = pd.Series(0.00008, index=idx)
    s = summarize(r, c)
    wealth = (1 + r).cumprod()
    assert s["cagr"] == pytest.approx(wealth.iloc[-1] ** (252 / 1000) - 1, rel=1e-12)
    assert s["volatility"] == pytest.approx(r.std() * 252 ** 0.5, rel=1e-12)
    ex = r - c
    assert s["excess_sharpe"] == pytest.approx(ex.mean() / ex.std() * 252 ** 0.5, rel=1e-12)
    dd = wealth / pd.concat([pd.Series([1.0]), wealth]).cummax().iloc[1:].to_numpy() - 1
    assert s["max_drawdown"] == pytest.approx(dd.min(), rel=1e-12)


def test_bootstrap_block_length_and_coverage():
    rng = np.random.default_rng(0)
    n, L = 200_000, 63
    idx = stationary_indices(n, L, rng)
    breaks = np.flatnonzero(np.diff(idx) % n != 1)
    mean_block = n / (len(breaks) + 1)
    assert mean_block == pytest.approx(L, rel=0.05)
    counts = np.bincount(idx % 100, minlength=100)
    assert counts.min() > 0.9 * n / 100 and counts.max() < 1.1 * n / 100
