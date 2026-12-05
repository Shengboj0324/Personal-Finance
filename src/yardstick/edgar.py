"""Point-in-time fundamentals from SEC EDGAR XBRL ``companyfacts`` (dossier Section 4).

Groundwork for the stock-level hypotheses (H1 at stock level, H6, H10):

* The ``frames`` API returns the *last-filed* value for each period, which can
  be a later restatement; it is not point-in-time. From ``companyfacts`` the
  first filing for each period is kept instead ("as first reported").
* The usable date is when EDGAR disseminated the filing: filings accepted
  after 17:30 ET are disseminated the next business day. Without an
  acceptance timestamp the filing date is used and the value becomes usable
  the next business day (conservative).
* A value may only be used on dates strictly after it became available.

Network access requires the user to set ``SEC_USER_AGENT`` (SEC fair-access
policy asks for a contact in the User-Agent; this code never invents one) and
stays under 10 requests per second.
"""

from __future__ import annotations

import json
import os
import time
import urllib.request
from pathlib import Path

import pandas as pd

COMPANYFACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
DISSEMINATION_CUTOFF = pd.Timedelta(hours=17, minutes=30)
_last_request = [0.0]


def fetch_companyfacts(cik: int, cache_dir: Path, refresh: bool = False) -> dict:
    path = Path(cache_dir) / "edgar" / f"CIK{cik:010d}.json"
    if path.exists() and not refresh:
        return json.loads(path.read_text())
    ua = os.environ.get("SEC_USER_AGENT")
    if not ua:
        raise RuntimeError("set SEC_USER_AGENT to 'name contact@example.org' as the SEC fair-access policy requires")
    wait = 0.11 - (time.time() - _last_request[0])          # < 10 requests per second
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(COMPANYFACTS_URL.format(cik=cik), headers={"User-Agent": ua})
    with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310 - fixed https host
        blob = r.read()
    _last_request[0] = time.time()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(blob)
    return json.loads(blob)


def available_date(filed, accepted=None) -> pd.Timestamp:
    """First date on which a filing's data may be used in a decision."""
    if accepted is not None:
        acc = pd.Timestamp(accepted)
        day = acc.normalize()
        disseminated = day if (acc - day) <= DISSEMINATION_CUTOFF else day + pd.offsets.BDay(1)
    else:
        disseminated = pd.Timestamp(filed) + pd.offsets.BDay(1)   # unknown time of day: assume after hours
    return disseminated + pd.offsets.BDay(1)                       # usable from the next session


def facts_frame(companyfacts: dict, concept: str, taxonomy: str = "us-gaap", unit: str = "USD") -> pd.DataFrame:
    """All reported values of one concept, one row per (period, filing)."""
    rows = companyfacts["facts"][taxonomy][concept]["units"][unit]
    df = pd.DataFrame(rows)
    for c in ("start", "end", "filed"):
        if c in df:
            df[c] = pd.to_datetime(df[c])
    return df


def first_reported(df: pd.DataFrame) -> pd.DataFrame:
    """Keep the earliest filing for each period end (and form type), i.e. the value as first seen."""
    keys = ["end"] + (["start"] if "start" in df else []) + (["fp"] if "fp" in df else [])
    df = df.sort_values(["filed"] + (["accn"] if "accn" in df else []))
    first = df.groupby(keys, dropna=False, as_index=False).first()
    first["available"] = [available_date(f, a) for f, a in
                          zip(first["filed"], first["accepted"] if "accepted" in first else [None] * len(first))]
    return first.sort_values("end").reset_index(drop=True)


def last_reported(df: pd.DataFrame) -> pd.DataFrame:
    """What the ``frames`` API effectively serves: the latest filing per period (may be restated)."""
    keys = ["end"] + (["start"] if "start" in df else []) + (["fp"] if "fp" in df else [])
    return df.sort_values("filed").groupby(keys, dropna=False, as_index=False).last().sort_values("end")


def as_of(first: pd.DataFrame, date) -> pd.Series | None:
    """The most recent first-reported value usable on ``date`` (strictly available before it)."""
    usable = first[first["available"] <= pd.Timestamp(date)]
    if usable.empty:
        return None
    return usable.sort_values(["end", "available"]).iloc[-1]
