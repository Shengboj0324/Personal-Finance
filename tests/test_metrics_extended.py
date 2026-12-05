import numpy as np
import pandas as pd
import pytest

from yardstick.metrics import extended_metrics, win_rate_expectancy


def test_win_rate_alone_means_nothing():
    # dossier example: 70% win rate with average losses 3x average wins loses money
    assert win_rate_expectancy(0.70, 1.0, 3.0) < 0


def test_extended_metrics_panel():
    rng = np.random.default_rng(0)
    idx = pd.bdate_range("2010-01-01", periods=2000)
    r = pd.Series(rng.normal(0.0004, 0.01, 2000), index=idx)
    cash = pd.Series(0.0001, index=idx)
    w = pd.DataFrame({"A": 0.5, "B": 0.25, "CASH": 0.25}, index=idx)
    m = extended_metrics(r, cash, benchmark=r * 0.5, weights=w, n_trials=10)
    assert m["beta_to_benchmark"] == pytest.approx(2.0, rel=1e-9)
    assert m["avg_concentration_hhi"] == pytest.approx((2 / 3) ** 2 + (1 / 3) ** 2)
    assert m["avg_names_held"] == 2
    assert 0 <= m["deflated_sharpe"] <= m["psr_vs_zero"] <= 1
    ex = r - cash
    dd = np.sqrt(np.mean(np.minimum(ex, 0) ** 2)) * np.sqrt(252)
    assert m["sortino"] == pytest.approx(ex.mean() * 252 / dd, rel=1e-9)
    assert 0 < m["hit_rate"] < 1 and m["longest_underwater_days"] > 0
