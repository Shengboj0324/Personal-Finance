"""Pinned regression results.

Any change to signals, execution, costs, metrics, bootstrap or candidates that
moves a number fails here. If the change is intended, regenerate the pins with
``tests/pinned/regenerate.py`` and explain why in the commit.
"""

import json
import math
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "pinned"))
import regenerate  # noqa: E402

REL, ABS = 1e-7, 1e-10


def assert_matches(actual, expected, path="$"):
    if isinstance(expected, dict):
        assert isinstance(actual, dict), path
        assert set(actual) == set(expected), f"{path}: keys {set(actual) ^ set(expected)}"
        for k in expected:
            assert_matches(actual[k], expected[k], f"{path}.{k}")
    elif isinstance(expected, list):
        assert isinstance(actual, list) and len(actual) == len(expected), path
        for i, (a, e) in enumerate(zip(actual, expected)):
            assert_matches(a, e, f"{path}[{i}]")
    elif isinstance(expected, float) and not isinstance(expected, bool):
        a = float(actual)
        if math.isnan(expected):
            assert math.isnan(a), path
        else:
            assert a == pytest.approx(expected, rel=REL, abs=ABS), f"{path}: {a} != {expected}"
    else:
        assert actual == expected, f"{path}: {actual!r} != {expected!r}"


def _roundtrip(obj):
    return json.loads(json.dumps(obj, sort_keys=True, default=float))


def test_synthetic_run_is_pinned():
    expected = json.loads((HERE / "pinned" / "synthetic.json").read_text())
    assert_matches(_roundtrip(regenerate.synthetic_result()), expected)


def test_real_data_run_is_pinned():
    pin_path = HERE / "pinned" / "real_data.json"
    cache = HERE.parent / "data" / "cache"
    expected = json.loads(pin_path.read_text())
    if not (cache / "SPY.csv").exists():
        pytest.skip("no cached market data (run `yardstick run --refresh` first)")
    from yardstick.data import load_market_data
    md = load_market_data(cache, refresh=False)
    if md.meta["data_hash"] != expected["meta"]["data_hash"]:
        pytest.skip(f"cached data hash {md.meta['data_hash']} differs from the pinned "
                    f"{expected['meta']['data_hash']} (data were re-downloaded or revised)")
    assert_matches(_roundtrip(regenerate.real_result(cache)), expected)


def test_real_pin_matches_committed_report():
    """The committed results/summary.json must agree with the pin on the headline numbers."""
    pin = json.loads((HERE / "pinned" / "real_data.json").read_text())
    summary = json.loads((HERE.parent / "results" / "summary.json").read_text())
    for k in ("strategy", "matched_blend", "spy_buy_hold"):
        for m in ("cagr", "volatility", "excess_sharpe", "max_drawdown"):
            assert summary["primary"][k][m] == pytest.approx(pin["primary"][k][m], rel=REL)
    assert summary["primary"]["verdict"] == pin["primary"]["verdict"]
    assert summary["meta"]["data_hash"] == pin["meta"]["data_hash"]
