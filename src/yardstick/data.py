"""Raw-data caching, provenance, strict validation, and synthetic fixtures."""
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd

FIELDS = ["Open", "High", "Low", "Close", "Adj Close"]


@dataclass
class Market:
    fields: dict
    cash: pd.Series
    metadata: dict

    @property
    def close(self):
        return self.fields["Close"]

    @property
    def open(self):
        return self.fields["Open"]


def adjust(raw):
    missing = set(FIELDS) - set(raw.columns)
    if missing:
        raise ValueError(f"Missing raw fields: {missing}")
    factor = raw["Adj Close"]/raw["Close"]
    out = raw[FIELDS].copy()
    out.loc[:, ["Open", "High", "Low", "Close"]] = out[["Open", "High", "Low", "Close"]].mul(factor, axis=0)
    return out


def cash_returns(calendar, dtb3, bil_close):
    rate = dtb3.reindex(dtb3.index.union(calendar)).sort_index().ffill().reindex(calendar).shift(1)
    days = calendar.to_series().diff().dt.days
    result = rate/100 * days/360
    bil = bil_close.reindex(calendar).pct_change(fill_method=None)
    after = calendar > pd.Timestamp("2007-05-30")
    result.loc[after] = bil.loc[after]
    return result.rename("cash")


def latest_completed_session(now=None):
    import exchange_calendars as xcals
    now = pd.Timestamp(now or datetime.now(timezone.utc))
    cal = xcals.get_calendar("XNYS", start="1997-01-01", end=str(now.year+1))
    schedule = cal.schedule
    return schedule.index[schedule["close"] <= now][-1].tz_localize(None)


def load_market(universe, cache=Path(".cache/yardstick"), refresh=False):
    import yfinance as yf
    cache = Path(cache)
    cache.mkdir(parents=True, exist_ok=True)
    last = latest_completed_session()
    manifest_path = cache/"manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    raw, provenance = {}, {}
    for ticker in universe + ["BIL"]:
        path = cache/f"{ticker}.csv"
        if refresh or not path.exists() or manifest.get("latest_session") != str(last.date()):
            frame = yf.Ticker(ticker).history(start="1998-01-01", end=str((last+pd.Timedelta(days=1)).date()), auto_adjust=False, actions=False, raise_errors=True)
            if frame.empty:
                raise RuntimeError(f"No Yahoo data for {ticker}")
            frame.index = frame.index.tz_localize(None).normalize()
            frame[FIELDS].to_csv(path, index_label="Date")
            manifest[ticker] = {"retrieved_utc": datetime.now(timezone.utc).isoformat(), "source": "Yahoo Finance via yfinance"}
        raw[ticker] = pd.read_csv(path, index_col=0, parse_dates=True)
        provenance[ticker] = {**manifest.get(ticker, {}), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "first": str(raw[ticker].index.min().date()), "last": str(raw[ticker].index.max().date())}
    path = cache/"DTB3.csv"
    if refresh or not path.exists() or manifest.get("latest_session") != str(last.date()):
        url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&cosd=1998-01-01&coed="+str(last.date())
        import requests
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        path.write_text(response.text)
        manifest["DTB3"] = {"retrieved_utc": datetime.now(timezone.utc).isoformat(), "source": url}
    fred = pd.read_csv(path, index_col=0, parse_dates=True, na_values=["."])["DTB3"]
    provenance["DTB3"] = {**manifest.get("DTB3", {}), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    calendar = raw["SPY"].index
    if calendar[-1] != last:
        raise ValueError(f"Stale SPY: expected {last.date()}, received {calendar[-1].date()}")
    adjusted = {}
    for ticker, frame in raw.items():
        if frame.index.has_duplicates or not frame.index.is_monotonic_increasing:
            raise ValueError(f"Duplicate/unsorted dates: {ticker}")
        if (frame[FIELDS] <= 0).any().any() or frame[FIELDS].isna().any().any():
            raise ValueError(f"Invalid prices: {ticker}")
        if ((frame.High < frame[["Open", "Close", "Low"]].max(axis=1)-1e-8) | (frame.Low > frame[["Open", "Close"]].min(axis=1)+1e-8)).any():
            raise ValueError(f"Invalid OHLC: {ticker}")
        aligned = frame.reindex(calendar)
        if aligned.loc[frame.index[0]:, FIELDS].isna().any().any():
            raise ValueError(f"Missing post-inception sessions: {ticker}")
        adjusted[ticker] = adjust(aligned)
    cash = cash_returns(calendar, fred, adjusted["BIL"]["Close"])
    if cash.iloc[1:].isna().any():
        raise ValueError("Required cash data missing")
    manifest["latest_session"] = str(last.date())
    manifest_path.write_text(json.dumps(manifest, indent=2))
    fields = {field: pd.DataFrame({name: adjusted[name][field] for name in universe}) for field in FIELDS}
    return Market(fields, cash, {"synthetic": False, "latest_completed_session": str(last.date()), "sources": provenance})


def synthetic_market(universe, n=1800, seed=721):
    rng = np.random.default_rng(seed)
    index = pd.bdate_range("2004-01-01", periods=n)
    market = rng.normal(0.00015, 0.008, (n, 1))
    innovations = market+rng.normal(0.00008, 0.005, (n, len(universe)))
    close = 100*np.exp(np.cumsum(innovations, axis=0))
    previous = np.vstack([np.full(len(universe), 100), close[:-1]])
    open_ = previous*np.exp(0.4*innovations+rng.normal(0, .002, close.shape))
    high = np.maximum(open_, close)*np.exp(rng.uniform(.001, .01, close.shape))
    low = np.minimum(open_, close)*np.exp(-rng.uniform(.001, .01, close.shape))
    fields = {key: pd.DataFrame(value, index=index, columns=universe) for key, value in {"Open":open_, "High":high, "Low":low, "Close":close, "Adj Close":close}.items()}
    cash = pd.Series(0.00008, index=index)
    return Market(fields, cash, {"synthetic": True, "seed":seed, "sessions": n, "note": "Generated prices; no investment evidence"})
