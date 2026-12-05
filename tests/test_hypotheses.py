import io
import zipfile

import numpy as np
import pandas as pd
import pytest

from yardstick import french as fr
from yardstick.bootstrap import paired_gap
from yardstick.data import synthetic_market
from yardstick.hypotheses import (_hilo, after_tax_trend, allocation_targets, erc_weights, msummary,
                                  trend_overlay)
from yardstick.candidates.shrinkage import sample_cov


def test_trend_overlay_uses_previous_month_signal():
    idx = pd.date_range("2000-01-31", periods=30, freq="ME")
    mkt = pd.Series(0.01, index=idx)
    mkt.iloc[15] = -0.30                              # a crash month
    rf = pd.Series(0.001, index=idx)
    t = trend_overlay(mkt, rf, lookback=10, cost=0.0)
    # the crash month itself is still held (signal from the prior month-end was 'in')
    assert t.loc[idx[15], "pos"] == 1.0 and t.loc[idx[15], "r"] == pytest.approx(-0.30)
    # the month after the crash is in T-bills
    assert t.loc[idx[16], "pos"] == 0.0 and t.loc[idx[16], "r"] == pytest.approx(0.001)


def test_after_tax_trend_simple():
    idx = pd.date_range("2000-01-31", periods=3, freq="ME")
    mkt = pd.Series([0.10, 0.10, 0.0], index=idx)
    rf = pd.Series([0.0, 0.0, 0.0], index=idx)
    pos = pd.Series([1.0, 1.0, 0.0], index=idx)
    # gain 0.21 realised after 2 months -> short-term 22%
    assert after_tax_trend(mkt, rf, pos) == pytest.approx(1.21 - 0.21 * 0.22)


def test_erc_equalises_risk_contributions():
    rng = np.random.default_rng(0)
    cov = sample_cov(rng.normal(size=(500, 6)) @ rng.normal(size=(6, 6)) * 0.01)
    w = erc_weights(cov)
    rc = w * (cov @ w)
    assert w.sum() == pytest.approx(1.0) and np.ptp(rc / rc.sum()) < 1e-4


def test_allocation_targets_respect_constraints():
    md = synthetic_market(700, seed=8)
    for m in ("equal", "inverse_vol", "erc", "minvar_lw"):
        t = allocation_targets(md, m).dropna()
        assert (t >= -1e-12).all().all() and (t <= 0.5 + 1e-9).all().all()
        assert np.allclose(t.sum(axis=1), 1.0)
        assert t.diff().abs().sum(axis=1).gt(1e-12).sum() <= 40   # changes only at month-ends


def test_hilo_formula():
    df = pd.DataFrame({"SMALL Hi": [0.04], "BIG Hi": [0.02], "SMALL Lo": [0.01], "BIG Lo": [0.03]})
    assert _hilo(df, "Hi", "Lo").iloc[0] == pytest.approx(0.01)


def test_msummary_matches_manual():
    idx = pd.date_range("2000-01-31", periods=24, freq="ME")
    r = pd.Series(np.r_[[0.02] * 12, [-0.01] * 12], index=idx)
    s = msummary(r, pd.Series(0.0, index=idx))
    assert s["cagr"] == pytest.approx((1.02 ** 12 * 0.99 ** 12) ** 0.5 - 1)
    assert s["max_drawdown"] == pytest.approx(0.99 ** 12 - 1)


def test_paired_gap_annualisation_respects_frequency():
    rng = np.random.default_rng(1)
    a = rng.normal(0.01, 0.04, 400)
    b = rng.normal(0.005, 0.04, 400)
    c = np.zeros(400)
    g12 = paired_gap(a, b, c, samples=50, mean_block=6, periods_per_year=12)["sharpe_gap"]["p50"]
    g252 = paired_gap(a, b, c, samples=50, mean_block=6, periods_per_year=252)["sharpe_gap"]["p50"]
    assert g252 / g12 == pytest.approx(np.sqrt(21), rel=1e-9)


def _zip(text: str) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("x.csv", text)
    return buf.getvalue()


def test_french_parser_sections_units_missing():
    text = ("This file was created using the 202609 CRSP database.\n\n"
            "  Average Value Weighted Returns -- Monthly\n,SMALL LoBM,BIG HiBM\n"
            "202601,   1.00,  -2.50\n202602, -99.99,   0.50\n\n"
            "  Average Value Weighted Returns -- Annual\n,SMALL LoBM,BIG HiBM\n2025,  10.00,  20.00\n")
    sec = fr.parse(_zip(text))
    m = sec["Average Value Weighted Returns -- Monthly"]
    assert m.index[0] == pd.Timestamp("2026-01-31") and m.iloc[0, 0] == pytest.approx(0.01)
    assert np.isnan(m.iloc[1, 0])
    a = sec["Average Value Weighted Returns -- Annual"]
    assert a.index[0] == pd.Timestamp("2025-12-31") and a.iloc[0, 1] == pytest.approx(0.20)
