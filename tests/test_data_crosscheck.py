"""Cross-check the vendor price data against an independent source (FRED).

* SPY's unadjusted price return vs the S&P 500 price index (FRED ``SP500``,
  last ~10 years): daily correlation and annual differences, which should only
  reflect the expense ratio and SPY's quarterly ex-dividend timing.
* SPY's total return (Adj Close) minus the price index per full year must look
  like a dividend yield, which checks the dividend adjustment.
* BIL's annual total return vs the average 3-month T-bill yield (FRED ``DTB3``).

Uses the local cache only; skipped when the cache is missing. Set
``YARDSTICK_NETWORK=1`` to download FRED ``SP500`` if it is not cached yet.
"""

import os
from pathlib import Path

import pandas as pd
import pytest

from yardstick.data import fetch_fred, fetch_yahoo

CACHE = Path(__file__).resolve().parent.parent / "data" / "cache"


def _need(name: str):
    if not (CACHE / name).exists():
        pytest.skip(f"{name} not cached")


@pytest.fixture(scope="module")
def sp500():
    if not (CACHE / "SP500.csv").exists():
        if os.environ.get("YARDSTICK_NETWORK") != "1":
            pytest.skip("FRED SP500 not cached; set YARDSTICK_NETWORK=1 to fetch")
        return fetch_fred("SP500", CACHE, refresh=True)
    return fetch_fred("SP500", CACHE)


def _full_years(s: pd.Series) -> pd.Series:
    first, last = s.index[0], s.index[-1]
    keep = [y for y in s.index.year.unique()
            if pd.Timestamp(y, 1, 10) >= first and pd.Timestamp(y, 12, 20) <= last]
    return s[s.index.year.isin(keep)]


def test_spy_matches_sp500_index(sp500):
    _need("SPY.csv")
    spy = fetch_yahoo(["SPY"], CACHE)["SPY"]
    j = pd.concat([spy["Close"].pct_change().rename("pr"), spy["Adj Close"].pct_change().rename("tr"),
                   sp500.pct_change().rename("idx")], axis=1).dropna()
    assert len(j) > 1000
    assert j["pr"].corr(j["idx"]) > 0.995
    assert (j["pr"] - j["idx"]).abs().median() < 0.0005
    yr = (1 + _full_years(j)).groupby(_full_years(j).index.year).prod() - 1
    assert len(yr) >= 5
    # price return tracks the index within expense ratio and ex-dividend timing
    assert ((yr["pr"] - yr["idx"]).abs() < 0.006).all(), yr
    # the dividend adjustment adds roughly a dividend yield each year
    gap = yr["tr"] - yr["idx"]
    assert ((gap > 0.008) & (gap < 0.03)).all(), gap


def test_bil_tracks_tbill_yield():
    _need("BIL.csv")
    _need("DTB3.csv")
    bil = fetch_yahoo(["BIL"], CACHE)["BIL"]["Adj Close"]
    dtb3 = fetch_fred("DTB3", CACHE)
    r = _full_years(bil.pct_change().dropna())
    annual = (1 + r).groupby(r.index.year).prod() - 1
    y = dtb3.groupby(dtb3.index.year).mean() / 100
    both = pd.concat([annual.rename("bil"), y.rename("dtb3")], axis=1).dropna()
    both = both[both.index >= 2008]
    assert len(both) >= 10
    assert ((both["bil"] - both["dtb3"]).abs() < 0.008).all(), both
    assert both["bil"].corr(both["dtb3"]) > 0.98
