"""Market data loading, adjustment and the cash return series.

Prices come from Yahoo Finance through ``yfinance`` (an unofficial client;
Yahoo's terms restrict automated collection, so data are cached locally under
``data/cache/`` for personal research and never committed). Any other source can
be used by writing per-ticker CSVs with columns
``Date,Open,High,Low,Close,Adj Close`` into the cache directory and running
with ``refresh=False``.

Total-return adjustment: every OHLC field is multiplied by ``Adj Close / Close``
for that day. The factor only rescales history before each distribution, so
ratios inside a look-back window never use information from after the window.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from . import config

FRED_DTB3_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3"
PRICE_COLUMNS = ("Open", "High", "Low", "Close", "Adj Close")


@dataclass
class MarketData:
    """Aligned, total-return-adjusted daily panels on the benchmark's calendar."""

    open: pd.DataFrame
    high: pd.DataFrame
    low: pd.DataFrame
    close: pd.DataFrame
    cash_return: pd.Series
    meta: dict = field(default_factory=dict)

    @property
    def index(self) -> pd.DatetimeIndex:
        return self.close.index

    def subset(self, tickers) -> "MarketData":
        tickers = list(tickers)
        return MarketData(
            self.open[tickers], self.high[tickers], self.low[tickers], self.close[tickers],
            self.cash_return, dict(self.meta),
        )


# ---------------------------------------------------------------------------
# Raw fetch and cache
# ---------------------------------------------------------------------------
def _cache_path(cache_dir: Path, ticker: str) -> Path:
    return cache_dir / f"{ticker}.csv"


def fetch_yahoo(tickers, cache_dir: Path, start: str = config.DATA_START,
                end: str | None = None, refresh: bool = False) -> dict[str, pd.DataFrame]:
    """Return raw daily OHLC + Adj Close per ticker, using the CSV cache when present.

    ``end`` is exclusive (yfinance convention); the default is today, so the
    current, possibly incomplete session is never included.
    """
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    out: dict[str, pd.DataFrame] = {}
    missing = [t for t in tickers if refresh or not _cache_path(cache_dir, t).exists()]
    if missing:
        try:
            import yfinance as yf
        except ImportError as exc:  # pragma: no cover - depends on environment
            raise RuntimeError("yfinance is not installed; install the 'yahoo' extra or "
                               "place CSVs in the cache directory") from exc
        end = end or dt.date.today().isoformat()
        raw = yf.download(missing, start=start, end=end, auto_adjust=False, actions=False,
                          progress=False, group_by="ticker", threads=False)
        for t in missing:
            df = raw[t] if isinstance(raw.columns, pd.MultiIndex) else raw
            df = df[list(PRICE_COLUMNS)].dropna(how="all")
            if df.empty:
                raise RuntimeError(f"no data returned for {t}")
            df.index = pd.DatetimeIndex(df.index).tz_localize(None).normalize()
            df.index.name = "Date"
            df.to_csv(_cache_path(cache_dir, t))
        (cache_dir / "_fetch.json").write_text(json.dumps({
            "source": "Yahoo Finance via yfinance (unofficial)",
            "fetched_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "end_exclusive": end,
        }, indent=2))
    for t in tickers:
        df = pd.read_csv(_cache_path(cache_dir, t), index_col="Date", parse_dates=["Date"])
        out[t] = df[list(PRICE_COLUMNS)].astype(float)
    return out


def fetch_fred(series_id: str, cache_dir: Path, refresh: bool = False) -> pd.Series:
    """A FRED series via the public fredgraph CSV endpoint, cached as ``<id>.csv``."""
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    path = cache_dir / f"{series_id}.csv"
    if refresh or not path.exists():
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
        req = urllib.request.Request(url, headers={"User-Agent": "yardstick-research"})
        with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310 - fixed https host
            path.write_bytes(resp.read())
    df = pd.read_csv(path)
    date_col = df.columns[0]
    s = pd.to_numeric(df[series_id], errors="coerce")
    s.index = pd.to_datetime(df[date_col])
    return s.dropna().rename(series_id)


def fetch_dtb3(cache_dir: Path, refresh: bool = False) -> pd.Series:
    """FRED 3-month T-bill secondary-market rate (percent, discount basis)."""
    return fetch_fred("DTB3", cache_dir, refresh)


# ---------------------------------------------------------------------------
# Adjustment, cash and validation
# ---------------------------------------------------------------------------
def adjust_ohlc(raw: pd.DataFrame) -> pd.DataFrame:
    """Scale Open/High/Low/Close by Adj Close / Close (total-return basis)."""
    factor = raw["Adj Close"] / raw["Close"]
    out = pd.DataFrame(index=raw.index)
    for col in ("Open", "High", "Low", "Close"):
        out[col] = raw[col] * factor
    return out


def build_cash_returns(index: pd.DatetimeIndex, bil_adj_close: pd.Series | None,
                       dtb3: pd.Series, switch_date: str = config.BIL_SWITCH_DATE) -> pd.Series:
    """Daily close-to-close cash return on ``index``.

    * Dates up to and including ``switch_date``: the T-bill yield observed on
      the previous trading day (lagged, discount basis) accrued over the
      calendar days elapsed: ``y[t-1] / 100 * days / 360``.
    * Dates strictly after ``switch_date``: BIL total return.
    """
    index = pd.DatetimeIndex(index)
    y = dtb3.reindex(dtb3.index.union(index)).sort_index().ffill().reindex(index)
    y_lag = y.shift(1)
    days = pd.Series(index, index=index).diff().dt.days
    tbill = (y_lag / 100.0) * days / 360.0
    cash = tbill.copy()
    switch = pd.Timestamp(switch_date)
    if bil_adj_close is not None:
        bil = bil_adj_close.reindex(index)
        bil_ret = bil / bil.shift(1) - 1.0
        after = index > switch
        cash[after] = bil_ret[after]
        # if BIL is missing on a post-switch day, fall back to the lagged T-bill accrual
        cash[after & cash.isna()] = tbill[after & cash.isna()]
    return cash.rename("cash")


def validate(panel: dict[str, pd.DataFrame]) -> dict:
    """Simple integrity checks; returns counts that go into the report."""
    issues = {}
    for name, df in panel.items():
        live = df.dropna(how="all")
        n_nan_inside = int(live.isna().sum().sum())
        n_nonpos = int((live <= 0).sum().sum())
        close = live["Close"]
        big = int((close.pct_change().abs() > 0.25).sum())
        hl = int((live["High"] < live["Low"]).sum())
        issues[name] = {"first": str(live.index[0].date()), "last": str(live.index[-1].date()),
                        "nan_inside": n_nan_inside, "nonpositive": n_nonpos,
                        "abs_daily_move_gt_25pct": big, "high_below_low": hl}
    return issues


def _panel_hash(frames: dict[str, pd.DataFrame]) -> str:
    h = hashlib.sha256()
    for k in sorted(frames):
        h.update(k.encode())
        h.update(pd.util.hash_pandas_object(frames[k], index=True).values.tobytes())
    return h.hexdigest()[:16]


def assemble(raw: dict[str, pd.DataFrame], dtb3: pd.Series, universe=config.UNIVERSE,
             benchmark: str = config.BENCHMARK, cash_ticker: str = config.CASH_TICKER) -> MarketData:
    """Align adjusted panels on the benchmark's trading calendar."""
    index = raw[benchmark].dropna(how="all").index
    adj = {t: adjust_ohlc(raw[t]).reindex(index) for t in universe}
    panels = {col: pd.DataFrame({t: adj[t][col] for t in universe}, index=index)
              for col in ("Open", "High", "Low", "Close")}
    bil = None
    if cash_ticker in raw:
        bil = raw[cash_ticker]["Adj Close"]
    cash = build_cash_returns(index, bil, dtb3)
    meta = {
        "first_date": str(index[0].date()),
        "last_date": str(index[-1].date()),
        "validation": validate({t: raw[t] for t in list(universe) + ([cash_ticker] if bil is not None else [])}),
        "data_hash": _panel_hash({**{f"adj_{c}": p for c, p in panels.items()}, "cash": cash.to_frame()}),
    }
    return MarketData(panels["Open"], panels["High"], panels["Low"], panels["Close"], cash, meta)


def load_market_data(cache_dir: Path, refresh: bool = False, end: str | None = None) -> MarketData:
    tickers = list(config.UNIVERSE) + [config.CASH_TICKER]
    raw = fetch_yahoo(tickers, cache_dir, refresh=refresh, end=end)
    dtb3 = fetch_dtb3(cache_dir, refresh=refresh)
    md = assemble(raw, dtb3)
    fetch_info = Path(cache_dir) / "_fetch.json"
    if fetch_info.exists():
        md.meta["fetch"] = json.loads(fetch_info.read_text())
    md.meta["dtb3_last"] = str(dtb3.index[-1].date())
    return md


def synthetic_market(n_days: int = 1500, tickers=config.UNIVERSE, seed: int = 0,
                     start: str = "2000-01-03") -> MarketData:
    """Random-walk OHLC panels for tests and dry runs (no network)."""
    rng = np.random.default_rng(seed)
    index = pd.bdate_range(start, periods=n_days)
    common = rng.normal(0.0003, 0.01, n_days)
    closes, opens, highs, lows = {}, {}, {}, {}
    for i, t in enumerate(tickers):
        drift = 0.0002 * (i % 3 - 1)
        night = rng.normal(0, 0.004, n_days) + 0.3 * common
        day = rng.normal(drift, 0.008, n_days) + 0.7 * common
        c = np.empty(n_days)
        o = np.empty(n_days)
        prev = 100.0
        for d in range(n_days):
            o[d] = prev * np.exp(night[d])
            c[d] = o[d] * np.exp(day[d])
            prev = c[d]
        spread = np.abs(rng.normal(0, 0.004, n_days))
        closes[t], opens[t] = c, o
        highs[t] = np.maximum(o, c) * (1 + spread)
        lows[t] = np.minimum(o, c) * (1 - spread)
    mk = lambda d: pd.DataFrame(d, index=index)[list(tickers)]  # noqa: E731
    cash = pd.Series(0.02 / 252, index=index, name="cash")
    cash.iloc[0] = np.nan
    panels = {"Open": mk(opens), "High": mk(highs), "Low": mk(lows), "Close": mk(closes)}
    meta = {"synthetic": True, "seed": seed, "first_date": str(index[0].date()),
            "last_date": str(index[-1].date()), "data_hash": _panel_hash(panels), "validation": {}}
    return MarketData(panels["Open"], panels["High"], panels["Low"], panels["Close"], cash, meta)
