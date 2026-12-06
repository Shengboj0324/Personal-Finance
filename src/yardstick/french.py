"""Kenneth French Data Library loader and factor attribution.

Files are fetched once into ``data/cache/french/`` and parsed into one
DataFrame per section (e.g. "Average Value Weighted Returns -- Monthly").
Returns are converted from percent to decimals; -99.99 / -999 become NaN.
"""

from __future__ import annotations

import io
import re
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

BASE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"

FF5_DAILY = "F-F_Research_Data_5_Factors_2x3_daily_CSV"
FF5_MONTHLY = "F-F_Research_Data_5_Factors_2x3_CSV"
FF3_MONTHLY = "F-F_Research_Data_Factors_CSV"
MOM_DAILY = "F-F_Momentum_Factor_daily_CSV"
MOM_MONTHLY = "F-F_Momentum_Factor_CSV"
SIZE_MOM_6 = "6_Portfolios_ME_Prior_12_2_CSV"
SIZE_BM_6 = "6_Portfolios_2x3_CSV"
SIZE_OP_6 = "6_Portfolios_ME_OP_2x3_CSV"


def fetch(name: str, cache_dir: Path, refresh: bool = False) -> bytes:
    cache_dir = Path(cache_dir) / "french"
    cache_dir.mkdir(parents=True, exist_ok=True)
    path = cache_dir / f"{name}.zip"
    if refresh or not path.exists():
        req = urllib.request.Request(BASE + name + ".zip", headers={"User-Agent": "yardstick-research"})
        with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310 - fixed https host
            path.write_bytes(r.read())
    return path.read_bytes()


def parse(blob: bytes) -> dict[str, pd.DataFrame]:
    """Split a French CSV into its sections, keyed by the section title (``main`` if untitled)."""
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        text = z.read(z.namelist()[0]).decode("latin-1")
    sections: dict[str, pd.DataFrame] = {}
    title, header, rows = "main", None, []

    def flush():
        if header is not None and rows:
            df = pd.DataFrame(rows, columns=["date"] + header).set_index("date")
            sections[title if title not in sections else f"{title} ({len(sections)})"] = df

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith(","):
            flush()
            header, rows = [c.strip() for c in line.split(",")[1:]], []
            continue
        first = line.split(",")[0].strip()
        if re.fullmatch(r"\d{4}(\d{2}(\d{2})?)?", first) and header is not None:
            vals = [float(v) for v in line.split(",")[1:len(header) + 1]]
            rows.append([first] + vals)
            continue
        if header is not None and rows:
            flush()
            header, rows = None, []
        if not line.lower().startswith(("this file", "copyright", "missing data", "it contains")):
            title = line.rstrip(":").strip()
    flush()
    out = {}
    for k, df in sections.items():
        idx = df.index
        n = len(idx[0])
        fmt = {4: "%Y", 6: "%Y%m", 8: "%Y%m%d"}[n]
        dates = pd.to_datetime(idx, format=fmt)
        if n == 6:
            dates = dates + pd.offsets.MonthEnd(0)
        elif n == 4:
            dates = dates + pd.offsets.YearEnd(0)
        df = df.set_axis(dates).replace([-99.99, -999.0], np.nan) / 100.0
        out[k] = df
    return out


def load(name: str, cache_dir: Path, section: str | None = None, refresh: bool = False) -> pd.DataFrame:
    sec = parse(fetch(name, cache_dir, refresh))
    if section is None:
        return next(iter(sec.values()))
    for k, v in sec.items():
        if k.lower().startswith(section.lower()):
            return v
    raise KeyError(f"{section!r} not in {list(sec)}")


def factors(cache_dir: Path, freq: str = "daily") -> pd.DataFrame:
    """FF5 + momentum (+ RF), decimals."""
    if freq == "daily":
        f5, mom = load(FF5_DAILY, cache_dir), load(MOM_DAILY, cache_dir)
    else:
        f5, mom = load(FF5_MONTHLY, cache_dir), load(MOM_MONTHLY, cache_dir)
    mom.columns = ["Mom"]
    return f5.join(mom, how="inner")


MODELS = {
    "CAPM": ["Mkt-RF"],
    "FF3+Mom": ["Mkt-RF", "SMB", "HML", "Mom"],
    "FF5+Mom": ["Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom"],
    # Hou-Xue-Zhang q-factor models; factors from ``qfactors.load`` (columns MKT, ME, IA, ROE, EG, RF).
    "q": ["MKT", "ME", "IA", "ROE"],
    "q5": ["MKT", "ME", "IA", "ROE", "EG"],
}


def attribution(returns: pd.Series, fac: pd.DataFrame, model: str = "FF5+Mom", periods_per_year: int = 252,
                lags: int | None = None) -> dict:
    """Regress excess returns on factors with Newey-West (HAC) errors; alpha is annualised."""
    cols = MODELS[model]
    df = pd.concat([returns.rename("r"), fac[cols + ["RF"]]], axis=1, join="inner").dropna()
    y = df["r"] - df["RF"]
    X = sm.add_constant(df[cols])
    lags = lags if lags is not None else int(np.floor(4 * (len(df) / 100) ** (2 / 9)))
    fit = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return {"model": model, "n": int(len(df)), "alpha_annual": float(fit.params["const"] * periods_per_year),
            "alpha_t": float(fit.tvalues["const"]),
            "betas": {c: float(fit.params[c]) for c in cols}, "t": {c: float(fit.tvalues[c]) for c in cols},
            "r2": float(fit.rsquared), "lags": int(lags)}
