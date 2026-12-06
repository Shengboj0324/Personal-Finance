"""Hou-Xue-Zhang q-factor data (q5 file) from the official source, global-q.org.

The q5 files carry the risk-free rate and five factors in percent:
``R_F, R_MKT, R_ME, R_IA, R_ROE, R_EG``. The daily file has a ``date`` column
(YYYY-MM-DD); the monthly file has ``year`` and ``month``. Files are fetched
once into ``data/cache/qfactors/`` (git-ignored) and parsed into decimals with
columns ``MKT, ME, IA, ROE, EG, RF`` so they plug into ``french.attribution``
(the q model is MKT+ME+IA+ROE; q5 adds EG).

The site publishes one vintage per year (the file name carries the last year
covered). ``VINTAGE`` pins the vintage used; a new one is a deliberate change.
"""

from __future__ import annotations

import hashlib
import io
import urllib.request
from pathlib import Path

import pandas as pd

BASE = "https://global-q.org/uploads/1/2/2/6/122679606/"
VINTAGE = 2025
COLUMNS = {"R_F": "RF", "R_MKT": "MKT", "R_ME": "ME", "R_IA": "IA", "R_ROE": "ROE", "R_EG": "EG"}
FREQS = ("daily", "monthly")


def filename(freq: str, vintage: int = VINTAGE) -> str:
    if freq not in FREQS:
        raise ValueError(freq)
    return f"q5_factors_{freq}_{vintage}.csv"


def fetch(freq: str, cache_dir: Path, vintage: int = VINTAGE, refresh: bool = False) -> bytes:
    cache_dir = Path(cache_dir) / "qfactors"
    cache_dir.mkdir(parents=True, exist_ok=True)
    name = filename(freq, vintage)
    path = cache_dir / name
    if refresh or not path.exists():
        req = urllib.request.Request(BASE + name, headers={"User-Agent": "yardstick-research"})
        with urllib.request.urlopen(req, timeout=120) as r:  # noqa: S310 - fixed https host
            blob = r.read()
        parse(blob, freq)  # refuse to cache something that is not a q5 file (e.g. an HTML error page)
        path.write_bytes(blob)
    return path.read_bytes()


def parse(blob: bytes | str, freq: str) -> pd.DataFrame:
    """Parse a q5 CSV into decimals indexed by date (month-end for monthly files)."""
    text = blob.decode("utf-8-sig") if isinstance(blob, bytes) else blob
    df = pd.read_csv(io.StringIO(text))
    df.columns = [c.strip() for c in df.columns]
    missing = set(COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"not a q5 factor file; missing {sorted(missing)}")
    if freq == "daily":
        idx = pd.to_datetime(df["date"].astype(str), format="%Y-%m-%d" if "-" in str(df["date"].iloc[0]) else "%Y%m%d")
    elif freq == "monthly":
        idx = pd.to_datetime(dict(year=df["year"], month=df["month"], day=1)) + pd.offsets.MonthEnd(0)
    else:
        raise ValueError(freq)
    out = df[list(COLUMNS)].rename(columns=COLUMNS).astype(float) / 100.0
    out.index = pd.DatetimeIndex(idx, name="date")
    if not out.index.is_monotonic_increasing or out.index.has_duplicates:
        raise ValueError("q5 file dates are not strictly increasing")
    return out[["MKT", "ME", "IA", "ROE", "EG", "RF"]]


def load(cache_dir: Path, freq: str = "daily", vintage: int = VINTAGE, refresh: bool = False) -> pd.DataFrame:
    return parse(fetch(freq, cache_dir, vintage, refresh), freq)


def data_hash(cache_dir: Path, vintage: int = VINTAGE) -> str:
    h = hashlib.sha256()
    for f in FREQS:
        h.update(fetch(f, cache_dir, vintage))
    return h.hexdigest()[:16]
