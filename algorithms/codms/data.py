"""Price panel for CODMS.

Yahoo's chart endpoint is the primary pull. Adjusted close is the total-return
input; the same day's adjustment factor is applied to the open so gaps stay
consistent with dividends and splits. Stooq is a fallback and is not treated
as a total-return series. Nothing here is a survivorship-free CRSP substitute.
Raw downloads stay in algorithms/codms/cache and are not part of the result.
"""

from __future__ import annotations

import csv
import json
import urllib.error
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np

from algorithms.codms.engine import Panel

CACHE = Path(__file__).resolve().parent / "cache"
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
STOOQ = "https://stooq.com/q/d/l/?s={symbol}&i=d"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS3MO"
# 1998-01-01 UTC. Sector SPDRs exist from December 1998; earlier rows are dropped.
PERIOD1 = 883612800
BIL_START = date(2007, 5, 30)
USER_AGENT = "Mozilla/5.0 (compatible; CODMSResearch/1.0; +https://github.com/)"


class DataError(RuntimeError):
    pass


def load_panel(tickers: tuple[str, ...], *, refresh: bool = False) -> tuple[Panel, dict[str, str]]:
    """Aligned panel and a short provenance note for the results file."""

    frames: dict[str, dict[date, tuple[float, float]]] = {}
    sources: dict[str, str] = {}
    for ticker in list(tickers) + ["BIL"]:
        frames[ticker], sources[ticker] = _load_ticker(ticker, refresh=refresh)

    common_start = _common_start(frames, tickers)
    master = [day for day in sorted(frames["SPY"]) if day >= common_start]
    if len(master) < 300:
        raise DataError("SPY calendar is too short after the common start")

    open_px = np.full((len(master), len(tickers)), np.nan)
    close_px = np.full((len(master), len(tickers)), np.nan)
    for j, ticker in enumerate(tickers):
        open_px[:, j], close_px[:, j] = _align(master, frames[ticker])

    yields, yield_source = _load_tbill(refresh=refresh)
    cash, cash_source = _cash_index(master, frames.get("BIL", {}), yields)
    sources["cash"] = cash_source
    sources["tbill"] = yield_source
    sources["common_start"] = common_start.isoformat()
    panel = Panel(
        dates=master,
        tickers=tickers,
        open=open_px,
        close=close_px,
        cash_close=cash,
    )
    return panel, sources


def _common_start(frames: dict[str, dict[date, tuple[float, float]]], tickers: tuple[str, ...]) -> date:
    starts = []
    for ticker in tickers:
        if not frames[ticker]:
            raise DataError(f"no prices for {ticker}")
        starts.append(min(frames[ticker]))
    return max(starts)


def _align(master: list[date], series: dict[date, tuple[float, float]]) -> tuple[np.ndarray, np.ndarray]:
    """Place a ticker on the SPY calendar and carry a print at most five sessions."""

    opens = np.full(len(master), np.nan)
    closes = np.full(len(master), np.nan)
    last_close: float | None = None
    age = 0
    for i, day in enumerate(master):
        if day in series:
            opens[i], closes[i] = series[day]
            last_close = series[day][1]
            age = 0
            continue
        if last_close is None:
            continue
        age += 1
        if age > 5:
            last_close = None
            continue
        # A carried session is flat. Repeating the old open would invent a gap.
        opens[i] = last_close
        closes[i] = last_close
    return opens, closes


def _cash_index(
    master: list[date],
    bil: dict[date, tuple[float, float]],
    yields: dict[date, float],
) -> tuple[np.ndarray, str]:
    """BIL total return once it exists; otherwise a lagged 3-month bill yield."""

    index = np.ones(len(master), dtype=float)
    used_bil = False
    used_bill = False
    last_yield = 0.0
    yield_dates = sorted(yields.items())
    yield_cursor = 0
    for i in range(1, len(master)):
        day = master[i]
        prev = master[i - 1]
        while yield_cursor < len(yield_dates) and yield_dates[yield_cursor][0] <= prev:
            last_yield = yield_dates[yield_cursor][1]
            yield_cursor += 1
        if day >= BIL_START and day in bil and prev in bil and bil[prev][1] > 0:
            ret = bil[day][1] / bil[prev][1] - 1.0
            used_bil = True
        else:
            # Latest bill yield dated on or before the prior session. FRED
            # skips sessions, so an exact date match would drop the series.
            if last_yield > 0:
                used_bill = True
            ret = (1.0 + last_yield) ** (1.0 / 252) - 1.0
        index[i] = index[i - 1] * (1.0 + ret)
    if used_bil and used_bill:
        source = "BIL adjusted close from 2007-05-30, lagged DGS3MO before that"
    elif used_bil:
        source = "BIL adjusted close"
    elif used_bill:
        source = "lagged DGS3MO only; BIL was unavailable"
    else:
        source = "cash return set to zero; both BIL and DGS3MO were unavailable"
    return index, source


def _load_ticker(ticker: str, *, refresh: bool) -> tuple[dict[date, tuple[float, float]], str]:
    path = CACHE / f"{ticker}.csv"
    meta = CACHE / f"{ticker}.meta.json"
    if path.exists() and meta.exists() and not refresh:
        return _read_cache(path), json.loads(meta.read_text())["source"]
    try:
        series = _yahoo(ticker)
        source = "yahoo chart v8 adjusted close, factor applied to open"
    except (DataError, urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        series = _stooq(ticker)
        source = "stooq daily csv fallback; treat as price return, not a certified total return"
    _write_cache(path, series)
    CACHE.mkdir(parents=True, exist_ok=True)
    meta.write_text(json.dumps({"source": source, "rows": len(series)}))
    return series, source


def _yahoo(ticker: str) -> dict[date, tuple[float, float]]:
    period2 = int(datetime.now(timezone.utc).timestamp()) + 86400
    url = (
        YAHOO.format(ticker=ticker)
        + f"?period1={PERIOD1}&period2={period2}&interval=1d&includeAdjustedClose=true"
    )
    payload = json.loads(_get(url))
    result = payload.get("chart", {}).get("result")
    if not result:
        raise DataError(f"yahoo returned no chart for {ticker}")
    block = result[0]
    stamps = block.get("timestamp") or []
    quote = block["indicators"]["quote"][0]
    adj = block["indicators"].get("adjclose", [{}])[0].get("adjclose")
    if not adj:
        raise DataError(f"yahoo adjusted close missing for {ticker}")
    series: dict[date, tuple[float, float]] = {}
    for i, stamp in enumerate(stamps):
        raw_close = quote["close"][i]
        raw_open = quote["open"][i]
        adj_close = adj[i]
        if raw_close is None or raw_open is None or adj_close is None or raw_close == 0:
            continue
        factor = adj_close / raw_close
        day = datetime.fromtimestamp(stamp, timezone.utc).date()
        series[day] = (raw_open * factor, adj_close)
    if len(series) < 300:
        raise DataError(f"yahoo series for {ticker} is too short")
    return series


def _stooq(ticker: str) -> dict[date, tuple[float, float]]:
    symbol = f"{ticker.lower()}.us"
    text = _get(STOOQ.format(symbol=symbol)).decode("utf-8", errors="replace")
    rows = list(csv.DictReader(text.splitlines()))
    series: dict[date, tuple[float, float]] = {}
    for row in rows:
        if not row.get("Date") or row.get("Close") in (None, "", "N/D"):
            continue
        try:
            series[date.fromisoformat(row["Date"])] = (float(row["Open"]), float(row["Close"]))
        except (TypeError, ValueError):
            continue
    if len(series) < 300:
        raise DataError(f"stooq series for {ticker} is too short or blocked")
    return series


def _load_tbill(*, refresh: bool) -> tuple[dict[date, float], str]:
    path = CACHE / "DGS3MO.csv"
    if path.exists() and not refresh:
        return _read_yields(path), "fred DGS3MO cache"
    try:
        text = _get(FRED).decode("utf-8", errors="replace")
    except (urllib.error.URLError, TimeoutError):
        return {}, "fred DGS3MO unavailable"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return _read_yields(path), "fred DGS3MO"


def _read_yields(path: Path) -> dict[date, float]:
    out: dict[date, float] = {}
    for row in csv.DictReader(path.read_text().splitlines()):
        raw = row.get("DGS3MO") or row.get("TB3MS")
        stamp = row.get("observation_date") or row.get("DATE") or row.get("date")
        if not raw or raw.strip() in {".", "ND", ""} or not stamp:
            continue
        try:
            out[date.fromisoformat(stamp[:10])] = float(raw) / 100.0
        except (TypeError, ValueError):
            continue
    return out


def _read_cache(path: Path) -> dict[date, tuple[float, float]]:
    series: dict[date, tuple[float, float]] = {}
    for row in csv.DictReader(path.read_text().splitlines()):
        series[date.fromisoformat(row["date"])] = (float(row["open"]), float(row["close"]))
    return series


def _write_cache(path: Path, series: dict[date, tuple[float, float]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["date", "open", "close"])
        for day in sorted(series):
            writer.writerow([day.isoformat(), f"{series[day][0]:.8f}", f"{series[day][1]:.8f}"])


def _get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def load_ranges(panel: Panel) -> tuple[np.ndarray, np.ndarray, dict[str, str]]:
    """Adjusted highs and lows on ``panel.dates``.

    Open and close stay on the benchmark panel so a second download cannot
    change the return series. A missing range is set equal to that close,
    which makes the Garman-Klass variance zero for the carried session.
    """

    high = np.full(panel.close.shape, np.nan)
    low = np.full(panel.close.shape, np.nan)
    sources: dict[str, str] = {}
    for j, ticker in enumerate(panel.tickers):
        series, sources[ticker] = _load_range(ticker)
        for i, day in enumerate(panel.dates):
            if day in series:
                high[i, j], low[i, j] = series[day]
        missing = ~np.isfinite(high[:, j]) | ~np.isfinite(low[:, j])
        high[missing, j] = panel.close[missing, j]
        low[missing, j] = panel.close[missing, j]
        finite = np.isfinite(panel.close[:, j]) & np.isfinite(panel.open[:, j])
        high[finite, j] = np.maximum(high[finite, j], np.maximum(panel.open[finite, j], panel.close[finite, j]))
        low[finite, j] = np.minimum(low[finite, j], np.minimum(panel.open[finite, j], panel.close[finite, j]))
    return high, low, sources


def _load_range(ticker: str) -> tuple[dict[date, tuple[float, float]], str]:
    path = CACHE / f"{ticker}_range.csv"
    meta = CACHE / f"{ticker}_range.meta.json"
    if path.exists() and meta.exists():
        return _read_range(path), json.loads(meta.read_text())["source"]
    try:
        series = _yahoo_range(ticker)
        source = "yahoo chart v8 high and low, adjusted by the same close factor"
    except (DataError, urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        series = {}
        source = "range unavailable; Garman-Klass falls back to a flat bar"
    _write_range(path, series)
    meta.write_text(json.dumps({"source": source, "rows": len(series)}))
    return series, source


def _yahoo_range(ticker: str) -> dict[date, tuple[float, float]]:
    period2 = int(datetime.now(timezone.utc).timestamp()) + 86400
    url = (
        YAHOO.format(ticker=ticker)
        + f"?period1={PERIOD1}&period2={period2}&interval=1d&includeAdjustedClose=true"
    )
    payload = json.loads(_get(url))
    result = payload.get("chart", {}).get("result")
    if not result:
        raise DataError(f"yahoo returned no range for {ticker}")
    block = result[0]
    quote = block["indicators"]["quote"][0]
    adj = block["indicators"].get("adjclose", [{}])[0].get("adjclose")
    stamps = block.get("timestamp") or []
    if not adj:
        raise DataError(f"yahoo adjusted close missing for {ticker} range")
    series: dict[date, tuple[float, float]] = {}
    for i, stamp in enumerate(stamps):
        raw_close = quote["close"][i]
        raw_high = quote["high"][i]
        raw_low = quote["low"][i]
        adj_close = adj[i]
        if None in (raw_close, raw_high, raw_low, adj_close) or raw_close == 0:
            continue
        if raw_high < raw_low or raw_high <= 0 or raw_low <= 0:
            continue
        factor = adj_close / raw_close
        day = datetime.fromtimestamp(stamp, timezone.utc).date()
        series[day] = (raw_high * factor, raw_low * factor)
    if len(series) < 300:
        raise DataError(f"yahoo range for {ticker} is too short")
    return series


def _read_range(path: Path) -> dict[date, tuple[float, float]]:
    series: dict[date, tuple[float, float]] = {}
    for row in csv.DictReader(path.read_text().splitlines()):
        series[date.fromisoformat(row["date"])] = (float(row["high"]), float(row["low"]))
    return series


def _write_range(path: Path, series: dict[date, tuple[float, float]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["date", "high", "low"])
        for day in sorted(series):
            writer.writerow([day.isoformat(), f"{series[day][0]:.8f}", f"{series[day][1]:.8f}"])
