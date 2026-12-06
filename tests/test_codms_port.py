"""Tests for the CODMS port (an external comparison, not a candidate).

The port was checked once against CODMS's own code on the frozen cache:
identical decisions on all 6,777 sessions, and ``reset_to_target_returns``
equal to its accounting to 4e-16 (docs/CROSS_IMPLEMENTATION.md).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from yardstick import config
from yardstick.candidates import codms
from yardstick.data import MarketData, synthetic_market
from yardstick.engine import run_backtest


@pytest.fixture(scope="module")
def md():
    return synthetic_market(1500, seed=3)


def test_rule_card_matches_the_codms_primary():
    r = codms.CODMS
    assert (r.top_k, r.min_hold, r.mom_buffer, r.vol_lookback, r.vol_target, r.vol_band) == (2, 10, 0.02, 63, 0.16, 0.10)
    assert (r.mom_lookback, r.mom_skip, r.sma_window, r.max_name_weight) == (252, 21, 200, 0.5)
    assert r.universe == config.UNIVERSE


def test_risk_exit_overrides_the_minimum_hold():
    got = codms.choose_names(("A", "B"), {"A": 0, "B": 0}, 3, ("B", "C"), {"B": 0.1, "C": 0.3},
                             top_k=2, min_hold=10, buffer=0.02)
    assert "A" not in got and set(got) == {"B", "C"}


def test_minimum_hold_blocks_a_better_name():
    got = codms.choose_names(("A",), {"A": 5}, 8, ("C", "A"), {"A": 0.05, "C": 0.5},
                             top_k=1, min_hold=10, buffer=0.02)
    assert got == ("A",)


def test_buffer_blocks_a_small_edge_and_allows_a_large_one():
    small = codms.choose_names(("A",), {"A": 0}, 50, ("C", "A"), {"A": 0.10, "C": 0.115},
                               top_k=1, min_hold=10, buffer=0.02)
    large = codms.choose_names(("A",), {"A": 0}, 50, ("C", "A"), {"A": 0.10, "C": 0.13},
                               top_k=1, min_hold=10, buffer=0.02)
    assert small == ("A",) and large == ("C",)


def test_targets_are_long_only_capped_and_never_levered(md):
    t = codms.codms_targets(md.close).dropna()
    assert len(t) > 500
    assert (t >= 0).all().all()
    assert (t <= 0.5 + 1e-12).all().all()
    assert (t.sum(axis=1) <= 1 + 1e-12).all()
    assert ((t > 0).sum(axis=1) <= 2).all()


def test_targets_use_past_closes_only(md):
    full = codms.codms_targets(md.close)
    cut = md.close.index[1000]
    part = codms.codms_targets(md.close.loc[:cut])
    pd.testing.assert_frame_equal(full.loc[:cut], part)


def test_vol_scale_only_shrinks_the_book():
    n = 400
    idx = pd.bdate_range("2010-01-01", periods=n)
    rng = np.random.default_rng(0)
    # steady uptrend with 30% annualised noise on every ETF: budget = 0.16 / ~0.30
    r = 0.0008 + rng.normal(0, 0.30 / np.sqrt(252), (n, len(config.UNIVERSE)))
    close = pd.DataFrame(100 * np.exp(np.cumsum(r, axis=0)), index=idx, columns=config.UNIVERSE)
    t = codms.codms_targets(close).dropna()
    eq = t.sum(axis=1)
    assert eq.max() < 0.8 and eq.min() > 0.3


def test_reset_accounting_does_not_charge_for_drift_but_the_engine_does(md):
    # A constant 50/50 target: CODMS's accounting resets it every day for free;
    # the engine's daily rebalance pays for the same resets.
    idx = md.index
    dec = pd.DataFrame(0.0, index=idx, columns=list(config.UNIVERSE))
    dec[["XLK", "XLE"]] = 0.5
    free = codms.reset_to_target_returns(md, dec)
    eng0 = run_backtest(md, dec, "x", rebalance="daily", cost_per_side=0.0)
    paid = run_backtest(md, dec, "y", rebalance="daily")
    common = free.index.intersection(eng0.returns.index)[1:]
    assert paid.costs.iloc[1:].gt(0).all()
    gap = np.log1p(eng0.returns.loc[common]).sum() - np.log1p(paid.returns.loc[common]).sum()
    assert gap > 0
    # CODMS's accounting is the same with or without costs once the target stops changing
    free0 = codms.reset_to_target_returns(md, dec, cost_per_side=0.0)
    assert np.allclose(free.loc[common], free0.loc[common], atol=1e-15)


def test_reset_accounting_charges_the_cash_leg(md):
    idx = md.index
    dec = pd.DataFrame(0.0, index=idx, columns=list(config.UNIVERSE))
    dec.iloc[100:, 0] = 0.5  # cash -> 50% SPY once
    md0 = MarketData(md.open, md.high, md.low, md.close, md.cash_return * 0.0, md.meta)
    with_cash = codms.reset_to_target_returns(md0, dec)
    without = codms.reset_to_target_returns(md0, dec, charge_cash_leg=False)
    day = idx[101]
    assert with_cash.loc[day] < without.loc[day]
    ratio = (1 - (1 + with_cash.loc[day]) / (1 + without.loc[day]))
    assert ratio == pytest.approx(0.5 * config.COST_PER_SIDE, rel=1e-3)
