"""q-factor loader (global-q.org q5 files) and q/q5 attribution."""

import numpy as np
import pandas as pd
import pytest

from yardstick import attribution as at
from yardstick import french as fr
from yardstick import qfactors as qf

DAILY_CSV = """date,R_F,R_MKT,R_ME,R_IA,R_ROE,R_EG
1967-01-03,0.0187,0.0778,0.4891,0.1399,-0.7193,-0.8845
1967-01-04,0.0187,0.1667,-0.3507,-0.0575,-0.2073,-0.0410
1967-01-05,0.0187,1.0000,-0.2000,0.0000,0.5000,0.2500
"""

MONTHLY_CSV = """year,month,R_F,R_MKT,R_ME,R_IA,R_ROE,R_EG
1967,1,0.3927,8.1879,6.8076,-2.9213,1.8882,-2.5547
1967,2,0.3743,0.7501,1.6269,-0.2950,3.5538,2.1825
2024,2,0.4000,-1.0000,0.0000,0.5000,1.0000,-0.5000
"""


def test_parse_daily_fixture():
    df = qf.parse(DAILY_CSV.encode(), "daily")
    assert list(df.columns) == ["MKT", "ME", "IA", "ROE", "EG", "RF"]
    assert list(df.index) == list(pd.to_datetime(["1967-01-03", "1967-01-04", "1967-01-05"]))
    assert df.loc["1967-01-03", "RF"] == pytest.approx(0.000187)       # percent -> decimal
    assert df.loc["1967-01-05", "MKT"] == pytest.approx(0.01)
    assert df.loc["1967-01-03", "EG"] == pytest.approx(-0.008845)


def test_parse_monthly_fixture_uses_month_end():
    df = qf.parse(MONTHLY_CSV, "monthly")
    assert list(df.index) == list(pd.to_datetime(["1967-01-31", "1967-02-28", "2024-02-29"]))
    assert df.loc["1967-01-31", "MKT"] == pytest.approx(0.081879)
    assert df.loc["2024-02-29", "ROE"] == pytest.approx(0.01)


def test_parse_rejects_non_q5_files():
    with pytest.raises(ValueError):
        qf.parse(b"<html><body>Not found</body></html>", "daily")
    with pytest.raises(ValueError):
        qf.parse("date,R_F,R_MKT\n1967-01-03,0.01,0.02\n", "daily")
    with pytest.raises(ValueError):
        qf.parse(DAILY_CSV, "weekly")


def test_load_reads_cache_without_network(tmp_path, monkeypatch):
    d = tmp_path / "qfactors"
    d.mkdir()
    (d / qf.filename("daily")).write_text(DAILY_CSV)
    (d / qf.filename("monthly")).write_text(MONTHLY_CSV)

    def no_network(*a, **k):
        raise AssertionError("network used")
    monkeypatch.setattr(qf.urllib.request, "urlopen", no_network)
    assert len(qf.load(tmp_path, "daily")) == 3
    assert len(qf.load(tmp_path, "monthly")) == 3
    assert len(qf.data_hash(tmp_path)) == 16


def _synthetic_q(n=3000, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2000-01-03", periods=n)
    q = pd.DataFrame(rng.normal(0, 0.01, (n, 5)), index=idx, columns=["MKT", "ME", "IA", "ROE", "EG"])
    q["RF"] = 0.0001
    return q


@pytest.mark.parametrize("model", ["q", "q5"])
def test_q_attribution_recovers_alpha_and_loadings(model):
    q = _synthetic_q()
    betas = {"MKT": 0.9, "ME": 0.2, "IA": -0.3, "ROE": 0.5, "EG": 0.4 if model == "q5" else 0.0}
    alpha = 0.0004  # per day -> 10.08% a year
    eps = np.random.default_rng(1).normal(0, 0.001, len(q))
    r = q["RF"] + alpha + sum(b * q[k] for k, b in betas.items()) + eps
    a = fr.attribution(r, q, model)
    assert a["model"] == model and set(a["betas"]) == set(fr.MODELS[model])
    for k in fr.MODELS[model]:
        assert a["betas"][k] == pytest.approx(betas[k], abs=0.02)
    assert a["alpha_annual"] == pytest.approx(alpha * 252, abs=0.01)
    assert a["alpha_t"] > 5 and a["r2"] > 0.9 and a["lags"] >= 1


def test_q_misses_eg_and_q5_finds_it():
    q = _synthetic_q(seed=2)
    r = q["RF"] + 0.8 * q["MKT"] + 0.6 * q["EG"] + np.random.default_rng(3).normal(0, 0.001, len(q))
    assert fr.attribution(r, q, "q5")["r2"] > fr.attribution(r, q, "q")["r2"] + 0.1


def test_attribute_uses_common_dates_and_rubric_threshold():
    q = _synthetic_q(seed=4)
    ff = pd.DataFrame({"Mkt-RF": q["MKT"], "SMB": q["ME"], "HML": q["IA"], "RMW": q["ROE"], "CMA": np.random.default_rng(9).normal(0, 0.01, len(q)),
                       "Mom": q["EG"], "RF": q["RF"]}).iloc[100:]          # French file starts later
    r = (q["RF"] + q["MKT"] + np.random.default_rng(5).normal(0, 0.001, len(q))).iloc[:-50]  # strategy ends earlier
    res = at.attribute(r, ff, q, 252)
    assert res["n"] == len(q) - 150
    assert {m: v["n"] for m, v in res["models"].items()} == {m: res["n"] for m in at.MODEL_ORDER}
    for v in res["models"].values():
        assert v["absorbed"] == (v["alpha_t"] < 2.0)
        assert v["negative_alpha"] == (v["alpha_t"] <= -2.0)
    assert res["models"]["CAPM"]["absorbed"]        # zero true alpha


def test_render_marks_surviving_alpha():
    q = _synthetic_q(seed=6)
    ff = pd.DataFrame({"Mkt-RF": q["MKT"], "SMB": q["ME"], "HML": q["IA"], "RMW": q["ROE"], "CMA": q["EG"],
                       "Mom": q["EG"] * 0, "RF": q["RF"]})
    ff["Mom"] = np.random.default_rng(7).normal(0, 0.01, len(q))
    r = q["RF"] + 0.0005 + q["MKT"] + np.random.default_rng(8).normal(0, 0.001, len(q))
    res = {"meta": {"hac": "NW", "alpha_t_pass": 2.0, "french_last_daily": "x", "french_last_monthly": "x",
                    "q_vintage": 2025, "q_last_daily": "x", "q_last_monthly": "x", "hashes": {"q": "abc"}},
           "strategies": {"toy": {"freq": "daily", **at.attribute(r, ff, q, 252)}}}
    text = at.render(res)
    assert "**alpha survives**" in text and "| toy | daily |" in text
    assert "alpha t ≥ 2 under CAPM, FF3+Mom, FF5+Mom, q, q5" in text
