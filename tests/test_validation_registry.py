import json

import numpy as np
import pandas as pd
import pytest

from yardstick import config
from yardstick.registry import TrialRegistry, prereg_is_complete, prereg_template, provenance
from yardstick.rubric import Evidence, judge
from yardstick.validation import (chronological_split, cpcv, drop_one_asset, extra_lag, parameter_neighbourhood,
                                  placebo_targets, purged_kfold, walk_forward)


def test_chronological_split_is_disjoint_and_ordered():
    idx = pd.bdate_range("2000-01-03", "2010-12-31")
    s = chronological_split(idx, "2005-12-31", "2008-12-31")
    assert s.development.max() < s.validation.min() and s.validation.max() < s.test.min()
    assert len(s.development) + len(s.validation) + len(s.test) == len(idx)


def test_walk_forward_never_trains_on_the_future():
    for tr, te in walk_forward(1000, 250, 50):
        assert tr.max() < te.min()
    exp = walk_forward(1000, 250, 50, expanding=True)
    assert all(tr[0] == 0 for tr, _ in exp)


def test_purged_kfold_removes_overlap_and_embargo():
    h, emb = 20, 10
    for train, test in purged_kfold(1000, 5, label_horizon=h, embargo=emb):
        t0, t1 = test.min(), test.max()
        # no training label window [i+1, i+h] may touch the test block
        assert not np.any((train + h >= t0) & (train <= t1))
        # embargo: nothing in (t1, t1+emb]
        assert not np.any((train > t1) & (train <= t1 + emb))
        assert len(np.intersect1d(train, test)) == 0


def test_cpcv_paths_cover_every_group_once():
    r = cpcv(600, n_groups=6, k_test=2, label_horizon=5, embargo=3)
    assert len(r["splits"]) == 15 and r["n_paths"] == 5
    for path in r["paths"]:
        assert None not in path and len(path) == 6
        for g, s_idx in enumerate(path):
            assert g in r["splits"][s_idx][2]


def test_extra_lag_and_placebo_shapes():
    idx = pd.bdate_range("2020-01-01", periods=100)
    d = pd.DataFrame(np.tile([1 / 3, 1 / 3, 1 / 3, 0], (100, 1)), index=idx, columns=list("ABCD"))
    assert extra_lag(d).iloc[0].isna().all()
    p = placebo_targets(d, seed=1)
    np.testing.assert_allclose(p.sum(axis=1), d.sum(axis=1))  # same exposure path
    assert not p.equals(d)


def test_neighbourhood_and_drop_one():
    n = parameter_neighbourhood(config.PRIMARY, {"sma_window": [150, 200, 250], "top_k": [2, 3, 4]})
    assert {r.name for r in n} == {"PRIMARY_sma_window=150", "PRIMARY_sma_window=250", "PRIMARY_top_k=2", "PRIMARY_top_k=4"}
    d = drop_one_asset(config.PRIMARY)
    assert len(d) == 10 and all(len(r.universe) == 9 for r in d)


def test_trial_registry_counts_distinct_configs(tmp_path):
    reg = TrialRegistry(tmp_path / "t.jsonl")
    reg.record("fam", "a", {"x": 1}, {"sharpe": 0.1}, "h")
    reg.record("fam", "a-again", {"x": 1}, {"sharpe": 0.1}, "h")
    reg.record("fam", "b", {"x": 2}, {"sharpe": 0.2}, "h")
    reg.record("other", "c", {"x": 3}, {}, "h")
    assert reg.n_trials("fam") == 2 and reg.n_trials("other") == 1
    with pytest.raises(ValueError):
        reg.record("fam", "z", {}, {}, None, kind="vibes")
    assert all("git_commit" in json.loads(line) for line in (tmp_path / "t.jsonl").read_text().splitlines())


def test_provenance_records_code_data_env():
    p = provenance("abc", {"k": 1})
    assert p["data_hash"] == "abc" and p["git"]["commit"] and p["environment"]["packages"]["numpy"]


def test_prereg_template_has_ten_fields():
    t = prereg_template("demo")
    assert t.count("\n## ") == 10 and not prereg_is_complete(t)
    assert prereg_is_complete(t.replace("TODO", "filled"))


def test_rubric_outcomes():
    good = Evidence(0.02, 0.015, True, dsr=0.97, pbo=0.1, oos_share_positive=0.8, alpha_t_ff5_mom=2.5,
                    lag_survives=True, placebo_beats_or_matches=False, stable_subperiods=True, stable_neighbourhood=True)
    assert judge(good)["verdict"] == "supports further investigation"
    assert judge(Evidence(0.02, 0.01, True, dsr=0.6, pbo=0.2))["verdict"] == "inconclusive"
    assert judge(Evidence(0.02, 0.01, True, dsr=0.99, pbo=0.6))["verdict"] == "falsified"
    assert judge(Evidence(-0.01))["verdict"] == "falsified"
    assert judge(Evidence(0.03, 0.02, True, dsr=0.99, pbo=0.1, lag_survives=False))["verdict"] == "falsified"
