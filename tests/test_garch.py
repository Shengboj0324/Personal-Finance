import numpy as np
import pytest

from yardstick.candidates.realized_vol import _garch_filter, fit_garch


def _simulate(n, omega, alpha, beta, seed=0):
    rng = np.random.default_rng(seed)
    r = np.empty(n)
    s2 = omega / (1 - alpha - beta)
    for t in range(n):
        r[t] = np.sqrt(s2) * rng.standard_normal()
        s2 = omega + alpha * r[t] ** 2 + beta * s2
    return r


def test_garch_recovers_parameters():
    r = _simulate(6000, 2e-6, 0.08, 0.90)
    p = fit_garch(r)
    assert p["alpha"] == pytest.approx(0.08, abs=0.03)
    assert p["beta"] == pytest.approx(0.90, abs=0.04)


def test_garch_matches_arch_package():
    arch_model = pytest.importorskip("arch").arch_model
    r = _simulate(3000, 3e-6, 0.10, 0.85, seed=3)
    ours = fit_garch(r)
    ref = arch_model(r * 100, mean="Constant", vol="GARCH", p=1, q=1, dist="normal", rescale=False).fit(disp="off")
    assert ours["alpha"] == pytest.approx(ref.params["alpha[1]"], abs=0.02)
    assert ours["beta"] == pytest.approx(ref.params["beta[1]"], abs=0.03)
    # log-likelihoods agree after the x100 rescaling (log-likelihood shifts by n*log(100))
    assert ours["loglik"] == pytest.approx(ref.loglikelihood + len(r) * np.log(100), rel=2e-3)


def test_garch_filter_recursion():
    eps = np.array([0.01, -0.02, 0.005])
    s2 = _garch_filter(eps, 1e-6, 0.1, 0.8)
    assert s2[1] == pytest.approx(1e-6 + 0.1 * 0.01 ** 2 + 0.8 * eps.var())


def test_walk_forward_garch_uses_only_past():
    import pandas as pd
    from yardstick.candidates.realized_vol import forecast_garch
    from yardstick.data import synthetic_market
    md = synthetic_market(1200, seed=5)
    f1 = forecast_garch(md, min_train=500, refit_every=200)
    cut = md.index[900]
    md2 = synthetic_market(1200, seed=5)
    md2.close.loc[md2.close.index > cut] *= 1.5
    f2 = forecast_garch(md2, min_train=500, refit_every=200)
    pd.testing.assert_series_equal(f1.loc[:cut], f2.loc[:cut])
    assert f1.dropna().gt(0).all()
