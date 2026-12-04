import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from yardstick.freeze import fingerprint, verify, settings, ROOT
from yardstick.primary import primary_targets
from yardstick.data import cash_returns, adjust, synthetic_market, latest_completed_session
from yardstick.engine import simulate, fee_and_turnover, validate_target, benchmark_targets, monthly_flags
from yardstick.candidates import (har_forecasts, variance_proxy, c1_targets, pairs_targets, shrunk_covariance, min_variance, c3_targets)
from yardstick.metrics import bootstrap, stationary_indices, metrics, drawdown

CFG = settings()


@pytest.fixture(scope="module")
def market():
    return synthetic_market(CFG["universe"], n=1000)


def test_frozen_fingerprint():
    assert verify() == fingerprint() == (ROOT/"preregistration/SHA256").read_text().strip()
    assert fingerprint() == "4e35ecc28dc48783e51dcc3111024996a5737abb2eca00f0d9fe6054b7cac93c"


def test_primary_no_lookahead(market):
    a = primary_targets(market.close, CFG["primary"])
    altered = market.close.copy()
    altered.iloc[650:] *= np.linspace(1.01,5,len(altered)-650)[:,None]
    b = primary_targets(altered, CFG["primary"])
    pd.testing.assert_frame_equal(a.iloc[:650], b.iloc[:650])


def test_har_no_lookahead_and_first_fit(market):
    a, rv = har_forecasts(market.fields, CFG["c1"])
    altered = {key:value.copy() for key,value in market.fields.items()}
    for value in altered.values():
        value.iloc[850:] *= np.linspace(1.01,4,len(value)-850)[:,None]
    b, _ = har_forecasts(altered, CFG["c1"])
    pd.testing.assert_frame_equal(a.iloc[:850], b.iloc[:850])
    assert a.har.first_valid_index() == market.close.index[778]
    # Independent first-fit reconstruction; only labels through the decision close.
    i = 778
    x = np.column_stack([np.ones(len(rv)), *[np.log(rv.rolling(n).mean()) for n in [1,5,22]]])
    y = np.log(rv.shift(-1)).to_numpy()
    valid = np.isfinite(x[:i]).all(axis=1) & np.isfinite(y[:i])
    assert valid.sum() == 756
    coef = np.linalg.lstsq(x[:i][valid], y[:i][valid], rcond=None)[0]
    residual = y[:i][valid]-x[:i][valid]@coef
    expected = np.exp(x[i]@coef + .5*(residual@residual)/(756-4))
    assert a.har.iloc[i] == pytest.approx(expected)


def test_pairs_no_lookahead(market):
    close = market.close.iloc[:390]
    a, counts = pairs_targets(close, CFG["c2"], close.index[252])
    changed = close.copy()
    changed.iloc[330:] *= np.exp(np.arange(len(changed)-330)[:,None]*.01)
    b, counts_b = pairs_targets(changed, CFG["c2"], close.index[252])
    pd.testing.assert_frame_equal(a.iloc[:330], b.iloc[:330])
    assert counts[:2] == counts_b[:2]
    assert all(row['tested'] == 45 and row['expected_by_chance'] == 2.25 for row in counts)
    for w in a.dropna().to_numpy():
        validate_target(w)
        assert np.allclose(w/.25, np.round(w/.25))


def tiny_market():
    index = pd.bdate_range("2020-01-01", periods=4)
    close = pd.DataFrame({"SPY":[100,100,121,121], "XLB":[100,100,90,90]}, index=index)
    open_ = pd.DataFrame({"SPY":[100,100,110,121], "XLB":[100,100,100,90]}, index=index)
    cash = pd.Series(0.0, index=index)
    return open_,close,cash


def test_hand_gap_next_open():
    op,cl,cash = tiny_market()
    targets = pd.DataFrame([[.5,0],[0,.5],[0,.5],[0,.5]], index=cl.index, columns=cl.columns)
    book = simulate(op,cl,cash,targets,rate=0)
    # Start day1: 50% SPY. Day2 old SPY earns +10% gap => NAV 1.05.
    # Then hold 50% XLB, which loses 10% intraday => NAV 1.05*.95.
    assert book.daily['return'].iloc[0] == 0
    assert book.daily['return'].iloc[1] == pytest.approx(1.05*.95-1)
    assert book.weights.iloc[1].XLB == pytest.approx(.45/.95)
    # Identical target does not reset drift on third session.
    assert not book.daily['fill'].iloc[2]
    assert book.weights.iloc[2].XLB == pytest.approx(.45/.95)


def test_two_bp_per_side_and_self_financing():
    for old,target in [(np.array([0.,0]),np.array([.5,.5])), (np.array([.5,.5]), np.array([0.,0.])), (np.array([.5,0]),np.array([0.,.5]))]:
        fee,gross = fee_and_turnover(old,target,.0002)
        assert fee == pytest.approx(.0002*gross, abs=1e-15)
        assert gross == pytest.approx(np.abs((1-fee)*target-old).sum())
    buy,_ = fee_and_turnover(np.zeros(2),np.array([.5,.5]),.0002)
    assert buy == pytest.approx(.0002/1.0002)
    sell,_ = fee_and_turnover(np.array([.5,.5]),np.zeros(2),.0002)
    assert sell == pytest.approx(.0002)


def test_cash_switch_and_lag():
    dates = pd.to_datetime(["2007-05-25","2007-05-29","2007-05-30","2007-05-31","2007-06-01"])
    dtb = pd.Series([3.,4.,5.,6.,7.], index=dates)
    bil = pd.Series([np.nan,np.nan,100,101,102], index=dates)
    cash = cash_returns(dates,dtb,bil)
    assert cash.iloc[1] == pytest.approx(.03*4/360)
    assert cash.iloc[2] == pytest.approx(.04/360)
    assert cash.iloc[3] == pytest.approx(.01)
    assert cash.iloc[4] == pytest.approx(102/101-1)


def test_geometric_cash_split():
    op,cl,cash = tiny_market()
    op[:] = 100
    cl[:] = 100
    cash[:] = .21
    targets = pd.DataFrame([[0,0],[.5,0],[.5,0],[.5,0]],index=cl.index,columns=cl.columns)
    book = simulate(op,cl,cash,targets,rate=0)
    assert book.daily['return'].iloc[0] == pytest.approx(.21)
    assert book.daily['return'].iloc[1] == pytest.approx(1.1*(.5+.5*1.1)-1)


@pytest.mark.parametrize("w", [[-.1,.4],[.6,.1],[.5,.5,.1],[np.nan,0]])
def test_invalid_constraints(w):
    with pytest.raises(ValueError):
        validate_target(np.array(w))


def test_adjust_all_fields():
    raw = pd.DataFrame({"Open":[90],"High":[110],"Low":[80],"Close":[100],"Adj Close":[50]})
    result = adjust(raw)
    assert result.iloc[0].tolist() == [45,55,40,50,50]


def test_primary_start_hysteresis_and_slot_sizes():
    idx = pd.bdate_range("1998-01-01",periods=256)
    columns = list("ABCDEFGHIJ")
    cl = pd.DataFrame(np.exp(np.arange(256)[:,None]*np.linspace(.0001,.001,10)),index=idx,columns=columns)
    p = primary_targets(cl,CFG['primary'])
    assert p.dropna().index[0] == idx[252]
    assert set(p.iloc[252][p.iloc[252]>0].index) == set("HIJ")
    assert p.iloc[252].sum() == pytest.approx(1)
    # G jumps ahead in momentum but H is retained at rank 4.
    cl.loc[idx[232],"G"] *= 1.5
    p2 = primary_targets(cl,CFG['primary'])
    assert p2.loc[idx[253],"H"] == pytest.approx(1/3)
    assert p2.loc[idx[253],"G"] == 0


def test_matched_blend_weight_and_schedule(market):
    p = primary_targets(market.close, CFG['primary'])
    book = simulate(market.open,market.close,market.cash,p)
    average = book.daily.equity_weight.mean()
    targets,flags = benchmark_targets(market.close,average,book.daily.index[0])
    assert np.allclose(targets.SPY,average)
    blend = simulate(market.open,market.close,market.cash,targets,cap=1,force=flags,start=book.daily.index[0])
    fills = blend.daily.index[blend.daily['fill']]
    expected = [book.daily.index[0]]+[d for d in book.daily.index[1:] if d.month != market.close.index[market.close.index.get_loc(d)-1].month]
    assert list(fills) == expected
    assert blend.daily.index.equals(book.daily.index)


def test_bootstrap_reproducible_zero():
    rng = np.random.default_rng(3)
    a = rng.normal(.001,.01,300)
    c = np.full(300,.0001)
    left = bootstrap(a,a,c,resamples=50)
    assert left == bootstrap(a,a,c,resamples=50)
    assert set(left['sharpe_gap_percentiles'].values()) == {0}
    assert set(left['max_drawdown_gap_percentiles'].values()) == {0}
    assert left['share_sharpe_above_minus_0_20'] == 1
    assert left['share_shallower_drawdown'] == 0
    assert left['share_sharpe_above_zero'] == 0


def test_stationary_expected_restart_rate():
    ix = stationary_indices(100000,np.random.default_rng(17),63)
    breaks = (np.diff(ix) % len(ix)) != 1
    assert breaks.mean() == pytest.approx(1/63,abs=.001)


def test_shrinkage_identity_target_and_minvariance(market):
    from sklearn.covariance import LedoitWolf
    x = market.close.pct_change(fill_method=None).dropna().iloc[:252].to_numpy()
    lw = LedoitWolf().fit(x)
    empirical = np.cov(x,rowvar=False,ddof=0)
    expected = (1-lw.shrinkage_)*empirical+lw.shrinkage_*np.trace(empirical)/10*np.eye(10)
    np.testing.assert_allclose(shrunk_covariance(x),expected)
    assert np.linalg.eigvalsh(expected).min() >= 0
    w = min_variance(np.diag([1.,4.,9.]),sleeve=.6)
    expected_w = .6*np.array([1,1/4,1/9])/sum([1,1/4,1/9])
    np.testing.assert_allclose(w,expected_w,atol=1e-6)
    validate_target(w)
    with pytest.raises(ValueError):
        min_variance(np.eye(1),1,.5)


def test_candidate_weight_constraints(market):
    p = primary_targets(market.close,CFG['primary'])
    f,_ = har_forecasts(market.fields,CFG['c1'])
    c1 = c1_targets(p,f,CFG['c1'])
    c3 = c3_targets(market.close,p,CFG['c3'])
    for candidate in [p,c1,c3]:
        for w in candidate.dropna().to_numpy():
            validate_target(w)
    np.testing.assert_allclose(c3.dropna().sum(axis=1),p.dropna().sum(axis=1))
    assert ((c3.fillna(0)>0) <= (p.fillna(0)>0)).all().all()
    assert (c1.sum(axis=1) <= p.sum(axis=1)+1e-10).all()


def test_max_drawdown_includes_initial_nav():
    dd,peak,trough,recovery = drawdown([-.2,.1,.2])
    assert dd == pytest.approx(-.2)
    assert (peak,trough,recovery) == (0,1,3)


def test_latest_completed_session_early_close():
    # Black Friday 2025: 18:00 UTC close, not standard 21:00 UTC.
    assert latest_completed_session("2025-11-28T17:59:00Z") == pd.Timestamp("2025-11-26")
    assert latest_completed_session("2025-11-28T18:01:00Z") == pd.Timestamp("2025-11-28")
