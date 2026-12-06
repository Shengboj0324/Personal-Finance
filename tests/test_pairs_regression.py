"""Regression tests for the C2 bugs found in the cross-implementation review.

See docs/CROSS_IMPLEMENTATION.md. The formation step is replaced by fixed
pairs (alpha = 0, beta = 1, mu = 0, sd = 1, so z = log A - log B) so that each
test controls the z-scores exactly.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from yardstick.candidates import pairs as pairs_mod


def _pair(a: str, b: str, p: float) -> dict:
    return {"a": a, "b": b, "p": p, "alpha": 0.0, "beta": 1.0, "mu": 0.0, "sd": 1.0}


def _close(logs: dict[str, np.ndarray]) -> pd.DataFrame:
    n = len(next(iter(logs.values())))
    idx = pd.bdate_range("2020-01-01", periods=n)
    return pd.DataFrame({k: np.exp(v) for k, v in logs.items()}, index=idx)


@pytest.fixture
def fixed_pairs(monkeypatch):
    def use(pairs: list[dict]):
        monkeypatch.setattr(pairs_mod, "formation", lambda window, pvalue: [dict(p) for p in pairs])
    return use


def test_open_position_is_held_through_the_last_session_of_the_window(fixed_pairs):
    # Bug: the last decision of every window was forced flat, so a position was
    # held 62 of 63 sessions and a re-selected name paid a sell-and-rebuy.
    fixed_pairs([_pair("A", "B", 0.01)])
    n = 30
    close = _close({"A": np.full(n, -3.0), "B": np.zeros(n)})  # z = -3 throughout
    t = pairs_mod.pairs_targets(close, formation_days=5, trading_days=4, max_positions=4)
    live = t.dropna(how="all")
    assert len(live) == n - 4
    assert np.allclose(live["A"], 0.25), "a still-open position must not be flattened at a window end"
    assert np.allclose(live["B"], 0.0)


def test_new_signal_does_not_displace_an_open_position(fixed_pairs):
    # Bug: entries were checked in p-value order before open positions were
    # counted, so a new, more significant pair could close an open one whose z
    # had not reached the exit band.
    fixed_pairs([_pair("C", "D", 0.01), _pair("A", "B", 0.02)])
    n = 12
    log_c = np.zeros(n)
    log_c[6:] = -3.0  # C/D signals only after A/B is already open
    close = _close({"A": np.full(n, -3.0), "B": np.zeros(n), "C": log_c, "D": np.zeros(n)})
    t = pairs_mod.pairs_targets(close, formation_days=5, trading_days=50, max_positions=1)
    live = t.dropna(how="all")
    assert np.allclose(live["A"], 0.5)
    assert np.allclose(live["C"], 0.0)


def test_entry_blocked_by_the_name_cap_does_not_use_a_slot(fixed_pairs):
    # Bug: a third and fourth position on the same ETF counted as open but
    # added no weight (cap 50%), blocking a genuine entry in another ETF.
    fixed_pairs([_pair("A", "B", 0.01), _pair("A", "C", 0.02), _pair("A", "D", 0.03),
                 _pair("A", "F", 0.04), _pair("E", "F", 0.05)])
    n = 10
    zeros = np.zeros(n)
    close = _close({"A": np.full(n, -3.0), "B": zeros, "C": zeros, "D": zeros,
                    "E": np.full(n, -3.0), "F": zeros})
    t = pairs_mod.pairs_targets(close, formation_days=5, trading_days=50, max_positions=4)
    live = t.dropna(how="all")
    assert np.allclose(live["A"], 0.5)
    assert np.allclose(live["E"], 0.25)
    assert (live.sum(axis=1) <= 1.0 + 1e-12).all()


def test_exit_at_zero_still_closes_the_position(fixed_pairs):
    fixed_pairs([_pair("A", "B", 0.01)])
    log_a = np.array([-3.0] * 7 + [0.5] * 5)  # z crosses 0 on row 7
    close = _close({"A": log_a, "B": np.zeros(len(log_a))})
    t = pairs_mod.pairs_targets(close, formation_days=5, trading_days=50, max_positions=4)
    assert np.allclose(t["A"].iloc[4:7], 0.25)
    assert np.allclose(t["A"].iloc[7:], 0.0)
