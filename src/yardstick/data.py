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
        # stale prints: the close unchanged for 3+ sessions in a row
        same = close.diff().eq(0)
        stale = int((same & same.shift(1, fill_value=False) & same.shift(2, fill_value=False)).sum())
        issues[name] = {"first": str(live.index[0].date()), "last": str(live.index[-1].date()),
                        "nan_inside": n_nan_inside, "nonpositive": n_nonpos,
                        "abs_daily_move_gt_25pct": big, "high_below_low": hl, "stale_runs_3plus": stale}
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


# ---------------------------------------------------------------------------
# Paper-trading data: raw prices, cash dividends, volume, point-in-time snapshots
# ---------------------------------------------------------------------------
def dividends_from_adjustment(raw: pd.DataFrame, min_yield: float = 1e-5) -> pd.Series:
    """Cash dividend per share on each ex-date, recovered from the Adj Close / Close factor.

    Yahoo back-adjusts by multiplying earlier prices by (1 - D / Close[t-1]) at
    each ex-date t, so D = Close[t-1] * (1 - f[t-1] / f[t]) with f = Adj / Close.
    """
    f = raw["Adj Close"] / raw["Close"]
    prev_close = raw["Close"].shift(1)
    d = prev_close * (1.0 - f.shift(1) / f)
    return d.where(d > prev_close * min_yield, 0.0).fillna(0.0)


def fetch_volume(tickers, cache_dir: Path, refresh: bool = False, end: str | None = None) -> pd.DataFrame:
    """Daily share volume, cached separately so the price cache (and its hash) is untouched."""
    vdir = Path(cache_dir) / "volume"
    vdir.mkdir(parents=True, exist_ok=True)
    missing = [t for t in tickers if refresh or not (vdir / f"{t}.csv").exists()]
    if missing:
        import yfinance as yf
        raw = yf.download(missing, start=config.DATA_START, end=end or dt.date.today().isoformat(),
                          auto_adjust=False, progress=False, group_by="ticker", threads=False)
        for t in missing:
            df = raw[t] if isinstance(raw.columns, pd.MultiIndex) else raw
            s = df["Volume"].dropna()
            s.index = pd.DatetimeIndex(s.index).tz_localize(None).normalize()
            s.rename("Volume").rename_axis("Date").to_csv(vdir / f"{t}.csv")
    cols = {}
    for t in tickers:
        p = vdir / f"{t}.csv"
        if p.exists():
            cols[t] = pd.read_csv(p, index_col="Date", parse_dates=["Date"])["Volume"].astype(float)
    return pd.DataFrame(cols)


@dataclass
class PaperData:
    """Everything a paper book needs, aligned on the benchmark calendar.

    * ``adj``: total-return-adjusted panels (signals only).
    * ``raw_open`` / ``raw_close`` / ``raw_low`` / ``raw_high``: traded prices (split-adjusted,
      not dividend-adjusted) used for fills and valuation.
    * ``dividends``: cash dividend per share on ex-dates.
    * ``volume``: shares; ``cash_return``: daily cash yield on uninvested cash.
    """

    adj: MarketData
    raw_open: pd.DataFrame
    raw_high: pd.DataFrame
    raw_low: pd.DataFrame
    raw_close: pd.DataFrame
    dividends: pd.DataFrame
    volume: pd.DataFrame

    @property
    def index(self) -> pd.DatetimeIndex:
        return self.adj.index

    def adj_close_upto(self, d) -> pd.DataFrame:
        return self.adj.close.loc[: pd.Timestamp(d)]


def paper_data_from_raw(raw: dict[str, pd.DataFrame], dtb3: pd.Series, volume: pd.DataFrame | None = None,
                        universe=config.UNIVERSE) -> PaperData:
    md = assemble(raw, dtb3, universe)
    idx = md.index
    pick = lambda col: pd.DataFrame({t: raw[t][col].reindex(idx) for t in universe})  # noqa: E731
    div = pd.DataFrame({t: dividends_from_adjustment(raw[t]).reindex(idx).fillna(0.0) for t in universe})
    vol = (volume.reindex(idx) if volume is not None else pd.DataFrame(index=idx)).reindex(columns=list(universe))
    return PaperData(md, pick("Open"), pick("High"), pick("Low"), pick("Close"), div, vol)


def load_paper_data(cache_dir: Path, refresh: bool = False, end: str | None = None,
                    with_volume: bool = True) -> PaperData:
    tickers = list(config.UNIVERSE) + [config.CASH_TICKER]
    raw = fetch_yahoo(tickers, cache_dir, refresh=refresh, end=end)
    dtb3 = fetch_dtb3(cache_dir, refresh=refresh)
    vol = fetch_volume(list(config.UNIVERSE), cache_dir, refresh=refresh, end=end) if with_volume else None
    pdata = paper_data_from_raw(raw, dtb3, vol)
    pdata.adj.meta["dtb3_last"] = str(dtb3.index[-1].date())
    return pdata


def snapshot(cache_dir: Path, snapshot_root: Path, tail_rows: int = 30, tickers=None) -> Path:
    """Keep an 'as first seen' copy of the newest rows of every cached file, with checksums.

    Only the last ``tail_rows`` rows are copied (the disk budget is tight); the
    manifest records the SHA-256 of each full cached file, so any later
    revision of history by the vendor is detectable.
    """
    cache_dir = Path(cache_dir)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H%M%SZ")
    out = Path(snapshot_root) / stamp
    out.mkdir(parents=True, exist_ok=True)
    files = sorted(cache_dir.glob("*.csv"))
    if tickers is not None:
        files = [f for f in files if f.stem in set(tickers) | {"DTB3"}]
    manifest = {}
    for f in files:
        blob = f.read_bytes()
        lines = blob.decode().splitlines()
        (out / f.name).write_text("\n".join(lines[:1] + lines[1:][-tail_rows:]) + "\n")
        manifest[f.name] = {"sha256_full_file": hashlib.sha256(blob).hexdigest(), "rows": len(lines) - 1,
                            "last_row": lines[-1].split(",")[0]}
    (out / "MANIFEST.json").write_text(json.dumps({"created_utc": stamp, "files": manifest}, indent=2))
    return out


def revisions_since(snapshot_dir: Path, cache_dir: Path) -> dict[str, int]:
    """Count rows in a snapshot whose values differ from the current cache (vendor revisions)."""
    changed = {}
    for f in Path(snapshot_dir).glob("*.csv"):
        cur = Path(cache_dir) / f.name
        if not cur.exists():
            continue
        a = pd.read_csv(f, index_col=0)
        b = pd.read_csv(cur, index_col=0).reindex(a.index)
        common = a.columns.intersection(b.columns)
        diff = ~np.isclose(a[common].to_numpy(float), b[common].to_numpy(float), rtol=1e-9, equal_nan=True)
        changed[f.stem] = int(diff.any(axis=1).sum())
    return changed


def synthetic_paper_data(n_days: int = 900, seed: int = 0, dividend: tuple | None = None,
                         tickers=config.UNIVERSE) -> PaperData:
    """Synthetic PaperData (raw = adjusted prices, optional single cash dividend) for tests."""
    md = synthetic_market(n_days, tickers, seed)
    div = pd.DataFrame(0.0, index=md.index, columns=list(tickers))
    if dividend is not None:
        t, i, amount = dividend
        div.iloc[i, list(tickers).index(t)] = amount
    vol = pd.DataFrame(1e7, index=md.index, columns=list(tickers))
    return PaperData(md, md.open.copy(), md.high.copy(), md.low.copy(), md.close.copy(), div, vol)
