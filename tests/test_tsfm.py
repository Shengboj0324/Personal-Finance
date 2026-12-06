"""H8: Diebold-Mariano test and the zero-shot TSFM harness (model mocked; no torch needed)."""

import math

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm
from scipy import stats as sps

from yardstick import stats as st
from yardstick.candidates import tsfm


# --- Diebold-Mariano -----------------------------------------------------------
def test_dm_matches_hand_calculation():
    a = np.array([1.0, 3.0, 2.0, 5.0, 4.0])
    b = np.array([0.5, 1.0, 2.5, 2.0, 1.0])
    d = a - b                                   # [0.5, 2, -0.5, 3, 3], mean 1.6
    u = d - 1.6                                 # [-1.1, 0.4, -2.1, 1.4, 1.4]
    g0 = (1.21 + 0.16 + 4.41 + 1.96 + 1.96) / 5  # 1.94
    g1 = (-1.1 * 0.4 + 0.4 * -2.1 + -2.1 * 1.4 + 1.4 * 1.4) / 5  # -0.452
    lrv = g0 + 2 * 0.5 * g1                     # Bartlett weight 1 - 1/2 at lag 1
    dm = 1.6 / math.sqrt(lrv / 5)
    r = st.diebold_mariano(a, b, lags=1, hln=False)
    assert r["stat"] == pytest.approx(dm, rel=1e-12)
    assert r["p_greater"] == pytest.approx(1 - sps.norm.cdf(dm), rel=1e-12)
    rh = st.diebold_mariano(a, b, lags=1, hln=True)
    assert rh["stat"] == pytest.approx(dm * math.sqrt((5 + 1 - 2) / 5), rel=1e-12)
    assert rh["p_greater"] == pytest.approx(1 - sps.t.cdf(rh["stat"], df=4), rel=1e-12)


@pytest.mark.parametrize("lags", [0, 3, 7])
def test_dm_matches_statsmodels_hac(lags):
    rng = np.random.default_rng(3)
    e = rng.normal(size=800)
    d_series = 0.1 + np.convolve(e, [1, 0.6, 0.3], mode="same")   # autocorrelated loss gap
    b = rng.gamma(2.0, size=800)
    a = b + d_series
    r = st.diebold_mariano(a, b, lags=lags, hln=False)
    fit = sm.OLS(a - b, np.ones(800)).fit(cov_type="HAC", cov_kwds={"maxlags": lags, "use_correction": False})
    assert r["stat"] == pytest.approx(float(fit.tvalues[0]), rel=1e-10)
    assert r["p_two_sided"] == pytest.approx(float(fit.pvalues[0]), rel=1e-8)


def test_dm_default_lags_and_newey_west_agree():
    rng = np.random.default_rng(0)
    a, b = rng.gamma(2, size=300), rng.gamma(2, size=300)
    r = st.diebold_mariano(a, b, hln=False)
    assert r["lags"] == st.newey_west_lags(300)
    assert r["stat"] == pytest.approx(st.newey_west_tstat(a - b), rel=1e-12)


def test_dm_margin_and_input_checks():
    rng = np.random.default_rng(1)
    b = rng.gamma(2, size=500)
    a = b * 1.01 + rng.normal(0, 0.01, 500)        # 1% worse, well inside a 5% margin
    assert st.diebold_mariano(a, b)["p_greater"] < 0.05
    assert st.diebold_mariano(a, b, margin=1.05)["p_less"] < 0.05
    with pytest.raises(ValueError):
        st.diebold_mariano(a[:-1], b)
    with pytest.raises(ValueError):
        st.diebold_mariano(np.r_[a[:-1], np.nan], b)


# --- forecasts -----------------------------------------------------------------
def _rv(n=900, seed=0):
    rng = np.random.default_rng(seed)
    lr = np.empty(n)
    lr[0] = -9.5
    for t in range(1, n):
        lr[t] = -9.5 + 0.9 * (lr[t - 1] + 9.5) + rng.normal(0, 0.5)
    return pd.Series(np.exp(lr), index=pd.bdate_range("2020-01-01", periods=n), name="rv")


class Recorder:
    """Mock model: quantiles of a normal centred on the context's last value."""

    def __init__(self, s=0.4):
        self.s, self.contexts = s, []

    def __call__(self, ctx):
        self.contexts.append(ctx.copy())
        z = sps.norm.ppf(tsfm.QUANTILES)
        return ctx[:, -1:] + self.s * z[None, :]


def test_forecast_uses_only_data_through_t():
    rv = _rv()
    dates = rv.index[600:650]
    m = Recorder()
    f1 = tsfm.forecast_tsfm(rv, m, dates, context=512, batch=16)
    ctx = np.vstack(m.contexts)
    assert ctx.shape == (50, 512)
    # the last value of each context is log rv[t]; the first is log rv[t-511]
    np.testing.assert_allclose(ctx[:, -1], np.log(rv.iloc[600:650].to_numpy()))
    np.testing.assert_allclose(ctx[:, 0], np.log(rv.iloc[600 - 511:650 - 511].to_numpy()))
    # changing every value after t leaves the forecast at t unchanged
    rv2 = rv.copy()
    rv2.iloc[625:] *= 50.0
    f2 = tsfm.forecast_tsfm(rv2, Recorder(), dates, context=512, batch=7)
    pd.testing.assert_series_equal(f1.iloc[:625], f2.iloc[:625])
    assert not np.allclose(f1.iloc[625:650], f2.iloc[625:650])
    # dates outside ``dates`` get no forecast
    assert f1.drop(dates).isna().all()


def test_forecast_requires_full_context_and_enough_data():
    rv = _rv(700)
    f = tsfm.forecast_tsfm(rv, Recorder(), None, context=512)
    assert f.iloc[:511].isna().all() and f.iloc[511:].notna().all()
    holes = rv.copy()
    holes.iloc[100:250] = np.nan                     # 150 missing -> 362 of 512 present at t = 600
    g = tsfm.forecast_tsfm(holes, Recorder(), holes.index[[600, 699]], context=512)
    assert np.isnan(g.iloc[600])                     # window 89..600 contains all 150 holes
    assert np.isfinite(g.iloc[699])                  # window 188..699 contains 62 holes -> 450 present


def test_lognormal_mapping_and_variants():
    mu, s = -9.0, 0.5
    q = (mu + s * sps.norm.ppf(tsfm.QUANTILES))[None, :]
    assert tsfm.point_forecast(q, "lognormal")[0] == pytest.approx(math.exp(mu + s * s / 2), rel=1e-9)
    assert tsfm.point_forecast(q, "median")[0] == pytest.approx(math.exp(mu), rel=1e-12)
    lv = np.array([[-1.0, 0, 0, 0, 0, 0, 0, 0, 0.5]])
    assert tsfm.point_forecast(lv, "level_mean", floor=np.array([1e-6]))[0] == 1e-6
    with pytest.raises(ValueError):
        tsfm.point_forecast(q, "nope")


def test_predictor_shape_is_checked():
    rv = _rv(600)
    with pytest.raises(ValueError):
        tsfm.forecast_tsfm(rv, lambda c: np.zeros((len(c), 3)), rv.index[-5:])


def test_verify_model_detects_tampering(tmp_path):
    for name in tsfm.MODEL_SHA256:
        (tmp_path / name).write_bytes(b"not the model")
    with pytest.raises(RuntimeError):
        tsfm.verify_model(tmp_path)


# --- comparison, verdict, leakage probe ------------------------------------------
def _frame(n=400, seed=0, model_noise=0.3, bench_noise=0.3, start="2024-01-01"):
    rng = np.random.default_rng(seed)
    truth = np.exp(rng.normal(-9.5, 0.6, n))
    y = truth * rng.chisquare(3, n) / 3
    idx = pd.bdate_range(start, periods=n)
    return pd.DataFrame({"tsfm": truth * np.exp(rng.normal(0, model_noise, n)),
                         "har": truth * np.exp(rng.normal(0, bench_noise, n)),
                         "garch": truth * np.exp(rng.normal(0, 0.6, n)),
                         "ewma": truth * np.exp(rng.normal(0, 0.8, n)), "target": y}, index=idx)


def test_verdict_order():
    v = lambda pl, pg, ni: tsfm.verdict({"p_less": pl, "p_greater": pg}, {"p_less": ni})  # noqa: E731
    assert v(0.5, 0.01, 0.01) == "FAIL"           # significantly worse wins even if within the margin
    assert v(0.01, 0.99, 0.0) == "BEAT"
    assert v(0.3, 0.7, 0.01) == "MATCH"
    assert v(0.3, 0.7, 0.20) == "INCONCLUSIVE"


def test_compare_detects_better_and_worse_models():
    good = tsfm.compare(_frame(2000, model_noise=0.05, bench_noise=0.6))
    assert good["vs"]["har"]["verdict"] == "BEAT" and good["vs"]["har"]["qlike_ratio"] < 1
    df = _frame(2000, model_noise=0.9, bench_noise=0.05)
    bad = tsfm.compare(df)
    assert bad["vs"]["har"]["verdict"] == "FAIL"
    assert set(bad["vs"]) == {"har", "garch", "ewma"} and "dm_qlike_p_two_sided_holm" in bad["vs"]["garch"]
    assert bad["mean_qlike"]["tsfm"] == pytest.approx(tsfm.qlike(df["target"], df["tsfm"]).mean())
    near = tsfm.compare(_frame(4000, seed=7, model_noise=0.10, bench_noise=0.10))
    assert near["vs"]["har"]["verdict"] in ("MATCH", "INCONCLUSIVE")


def test_qlike_matches_realized_vol_definition():
    y, f = np.array([1.0, 2.0, 0.5]), np.array([1.0, 1.0, 1.0])
    np.testing.assert_allclose(tsfm.qlike(y, f), y / f - np.log(y / f) - 1)
    assert tsfm.qlike([1.0], [1.0])[0] == 0.0


def test_aligned_uses_next_day_target_and_common_dates():
    rv = pd.Series([1.0, 2.0, 3.0, 4.0], index=pd.bdate_range("2025-01-01", periods=4))
    fa = pd.Series([1.0, 1.0, np.nan, 1.0], index=rv.index)
    fb = pd.Series([2.0, 2.0, 2.0, 2.0], index=rv.index)
    df = tsfm.aligned(rv, {"a": fa, "b": fb})
    assert list(df.index) == list(rv.index[:2])          # t=2 has no 'a'; t=3 has no target
    assert list(df["target"]) == [2.0, 3.0]


def test_leakage_probe_flags_a_post_cutoff_drop():
    pre = _frame(500, seed=1, model_noise=0.05, bench_noise=0.5, start="2023-01-02")
    post = _frame(500, seed=2, model_noise=0.5, bench_noise=0.5, start="2025-01-02")
    r = tsfm.leakage_probe(pre, post)
    assert r["flag_memorisation"] and r["post_shift"] > 0 and r["qlike_ratio_pre"] < r["qlike_ratio_post"]
    same = tsfm.leakage_probe(_frame(500, seed=3, start="2023-01-02"), _frame(500, seed=4, start="2025-01-02"))
    assert not same["flag_memorisation"]


def test_render_runs_on_a_mock_result():
    c = tsfm.compare(_frame(300))
    c["mean_qlike"]["naive"] = 0.5
    res = {"meta": {"prereg": "prereg/H8_tsfm.md", "model": tsfm.MODEL_ID, "revision": tsfm.MODEL_REVISION,
                    "training_cutoff": tsfm.TRAINING_CUTOFF, "data_hash": "x"},
           "primary": c, "verdict": c["vs"]["har"]["verdict"], "subperiods": {"2025": c},
           "leakage": {"matched": {"probe": tsfm.leakage_probe(_frame(300, seed=5), _frame(300, seed=6)),
                                   "pre_window": c}},
           "variants": {"tsfm_ctx256": {"spec": {"context": 256}, **tsfm.compare(_frame(300).rename(
               columns={"tsfm": "tsfm_ctx256"}), model="tsfm_ctx256")}}, "n_trials": 6}
    md = tsfm.render(res)
    assert "## Verdict" in md and "Leakage probe" in md and "tsfm_ctx256" in md


def test_windows_are_after_the_cutoff_and_long_enough():
    assert pd.Timestamp(tsfm.TEST_WINDOW[0]) > pd.Timestamp(tsfm.TRAINING_CUTOFF)
    assert pd.Timestamp(tsfm.PROBE_MATCHED[1]) < pd.Timestamp(tsfm.TRAINING_CUTOFF)
    months = (pd.Timestamp(tsfm.TEST_WINDOW[1]) - pd.Timestamp(tsfm.TEST_WINDOW[0])).days / 30.44
    assert months >= 18
