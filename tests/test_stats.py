"""Statistics: reproduce the dossier's worked numbers and cross-check libraries."""

import math

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

from yardstick import stats as st


# --- dossier Section 8 numbers -------------------------------------------------
@pytest.mark.parametrize("sr,years50,years80,years_t3", [(0.3, 45, 91, 105), (0.4, 26, 53, 61), (0.5, 17, 35, 41)])
def test_years_needed_table(sr, years50, years80, years_t3):
    assert st.years_for_significance(sr) == pytest.approx(years50, abs=1.0)
    assert st.years_for_significance(sr, power=0.8) == pytest.approx(years80, abs=1.0)
    assert st.years_for_significance(sr, z_alpha=3.0) == pytest.approx(years_t3, abs=1.0)


def test_sharpe_interval_and_information_ratio():
    lo, hi = st.sharpe_ci(0.5, 10)
    assert (lo, hi) == pytest.approx((-0.16, 1.16), abs=0.01)
    # information ratio 0.2 needs ~96 years to reach t = 1.96
    assert st.years_for_significance(0.2, include_sr_term=False) == pytest.approx(96, abs=0.5)


def test_expected_max_sharpe_dossier_examples():
    # 20 zero-skill trials over 10 years -> best Sharpe about 0.61
    assert st.expected_max_sharpe_noise(20, 10) == pytest.approx(0.60, abs=0.02)
    # ~45 trials with 5 years -> in-sample Sharpe near 1 (minimum backtest length)
    assert st.min_backtest_length(45, 1.0) == pytest.approx(5.0, abs=0.1)


def test_overlapping_labels():
    assert st.effective_sample_size(2520, 20) == 126
    assert st.naive_t_inflation(20) == pytest.approx(4.47, abs=0.01)


# --- PSR / DSR / MinTRL ---------------------------------------------------------
def test_psr_normal_case_matches_formula():
    rng = np.random.default_rng(0)
    x = rng.normal(0.05, 1.0, 4000)
    sr = x.mean() / x.std(ddof=1)
    psr = st.probabilistic_sharpe(x, 0.0)
    # near-normal data: PSR ~ Phi(SR sqrt(T-1) / sqrt(1 + SR^2/2))
    approx = st.sps.norm.cdf(sr * math.sqrt(len(x) - 1) / math.sqrt(1 + sr ** 2 / 2))
    assert psr == pytest.approx(approx, abs=0.01)


def test_dsr_falls_with_more_trials():
    rng = np.random.default_rng(1)
    x = rng.normal(0.0006, 0.01, 2520)
    d1 = st.deflated_sharpe(x, 1)["dsr"]
    d100 = st.deflated_sharpe(x, 100)["dsr"]
    assert d100 < d1
    assert st.deflated_sharpe(x, 1)["dsr"] == pytest.approx(st.probabilistic_sharpe(x, 0.0))


def test_min_track_record_length_normal():
    # SR 0.1 per period, normal (kurtosis 3): 1 + (1 + SR^2/2) * (z_0.95 / SR)^2
    assert st.min_track_record_length(0.1) == pytest.approx(1 + 1.005 * (1.6448536 / 0.1) ** 2, rel=1e-6)
    assert st.min_track_record_length(0.0) == math.inf


def test_lo_factor_iid_is_sqrt_q():
    rng = np.random.default_rng(2)
    x = rng.normal(size=200_000)
    assert st.lo_annualisation_factor(x, 12) == pytest.approx(math.sqrt(12), rel=0.02)
    # positive autocorrelation lowers the factor (Sharpe overstated by naive sqrt(q))
    ar = np.zeros(200_000)
    e = rng.normal(size=200_000)
    for i in range(1, len(ar)):
        ar[i] = 0.3 * ar[i - 1] + e[i]
    assert st.lo_annualisation_factor(ar, 12) < math.sqrt(12) * 0.85


# --- HAC ------------------------------------------------------------------------
def test_newey_west_matches_statsmodels():
    rng = np.random.default_rng(3)
    e = rng.normal(size=1500)
    x = 0.02 + np.convolve(e, np.ones(5) / 5, mode="same")
    lags = 8
    fit = sm.OLS(x, np.ones_like(x)).fit(cov_type="HAC", cov_kwds={"maxlags": lags, "use_correction": False})
    assert st.newey_west_tstat(x, lags) == pytest.approx(float(fit.tvalues[0]), rel=1e-9)


# --- multiple testing -------------------------------------------------------------
@pytest.mark.parametrize("ours,theirs", [("bonferroni", "bonferroni"), ("sidak", "sidak"), ("holm", "holm"),
                                         ("bh", "fdr_bh"), ("by", "fdr_by")])
def test_adjust_pvalues_matches_statsmodels(ours, theirs):
    p = np.array([0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205, 0.212, 0.216])
    ref = multipletests(p, method=theirs)[1]
    np.testing.assert_allclose(st.adjust_pvalues(p, ours), ref, rtol=1e-10)


def test_haircut_sharpe():
    h = st.haircut_sharpe(0.5, 20, n_tests=1)
    assert h["sr_haircut"] == pytest.approx(0.5, rel=1e-9) and h["haircut_share"] == pytest.approx(0, abs=1e-9)
    h10 = st.haircut_sharpe(0.5, 20, n_tests=10)
    assert 0 < h10["sr_haircut"] < 0.5
    assert h10["passes_t3"] is False  # t = 2.24
    # Bonferroni over 50 tests removes a t of 2.24 entirely
    assert st.haircut_sharpe(0.5, 20, n_tests=50)["sr_haircut"] == 0.0
    # marginal results are cut proportionally more than strong ones (Harvey & Liu)
    strong = st.haircut_sharpe(1.0, 20, n_tests=10)
    assert strong["haircut_share"] < h10["haircut_share"]


# --- PBO ------------------------------------------------------------------------
def test_pbo_noise_is_about_half_on_average():
    # one noise matrix gives a noisy PBO (its splits overlap); the average is ~0.5
    vals = []
    for seed in range(12):
        m = np.random.default_rng(100 + seed).normal(0, 0.01, (1600, 20))
        r = st.pbo_cscv(m, n_blocks=10)
        vals.append(r["pbo"])
    assert r["n_splits"] == math.comb(10, 5)
    assert 0.35 <= np.mean(vals) <= 0.65


def test_pbo_real_edge_is_low():
    rng = np.random.default_rng(5)
    m = rng.normal(0, 0.01, (1600, 20))
    m[:, 7] += 0.003
    assert st.pbo_cscv(m, n_blocks=10)["pbo"] < 0.05


# --- best-of-many bootstrap tests ---------------------------------------------------
def test_reality_check_and_spa_null_and_alternative():
    rng = np.random.default_rng(6)
    null = rng.normal(0, 0.01, (1500, 10))
    assert st.reality_check(null, samples=400, seed=1)["p_value"] > 0.05
    assert st.hansen_spa(null, samples=400, seed=1)["p_value"] > 0.05
    alt = null.copy()
    alt[:, 3] += 0.002
    rc = st.reality_check(alt, samples=400, seed=1)
    spa = st.hansen_spa(alt, samples=400, seed=1)
    assert rc["p_value"] < 0.05 and spa["p_value"] < 0.05 and rc["best"] == 3
    # SPA is at least as powerful as RC when poor models are added
    bad = np.hstack([alt, rng.normal(-0.003, 0.01, (1500, 30))])
    assert st.hansen_spa(bad, samples=400, seed=1)["p_value"] <= st.reality_check(bad, samples=400, seed=1)["p_value"]


def test_romano_wolf_finds_only_true_edges():
    rng = np.random.default_rng(7)
    d = rng.normal(0, 0.01, (2000, 8))
    d[:, [1, 5]] += 0.0015
    r = st.romano_wolf(d, samples=400, seed=2)
    assert r["rejected"] == [1, 5]
