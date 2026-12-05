"""Experiment records: trial registry, run provenance and pre-registration templates.

The dossier's rule: a backtest Sharpe is uninterpretable without the number
of configurations tried. Every evaluated configuration is appended to an
append-only JSON-lines log (``research_log/trials.jsonl``, committed to git),
with its fingerprint, data hash, code commit and headline metrics. The count
of logged trials in a family feeds the deflated Sharpe ratio.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import platform
import shutil
import subprocess
import sys
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LOG = ROOT / "research_log" / "trials.jsonl"
PACKAGES = ("numpy", "pandas", "scipy", "statsmodels", "yfinance", "scikit-learn")


def git_state(root: Path = ROOT) -> dict:
    def run(*args):
        try:
            return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, timeout=10).stdout.strip()
        except Exception:  # pragma: no cover - git missing
            return ""
    return {"commit": run("rev-parse", "HEAD"), "branch": run("rev-parse", "--abbrev-ref", "HEAD"),
            "dirty": bool(run("status", "--porcelain", "--untracked-files=no"))}


def environment() -> dict:
    versions = {}
    for p in PACKAGES:
        try:
            versions[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            versions[p] = None
    du = shutil.disk_usage(ROOT)
    return {"python": sys.version.split()[0], "platform": platform.platform(), "machine": platform.machine(),
            "packages": versions, "disk_free_gb": round(du.free / 1e9, 2)}


def provenance(data_hash: str | None = None, params: dict | None = None) -> dict:
    """Everything needed to reproduce a result: code, data, parameters, environment, time."""
    return {"created_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "git": git_state(), "environment": environment(), "data_hash": data_hash, "params": params or {}}


def fingerprint(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()[:16]


class TrialRegistry:
    """Append-only log of evaluated configurations."""

    def __init__(self, path: Path = DEFAULT_LOG):
        self.path = Path(path)

    def record(self, family: str, name: str, params: dict, metrics: dict, data_hash: str | None,
               kind: str = "exploratory", note: str = "") -> dict:
        if kind not in ("confirmatory", "exploratory", "ablation", "calibration"):
            raise ValueError(kind)
        row = {"ts_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
               "family": family, "name": name, "kind": kind, "config_fingerprint": fingerprint(params),
               "params": params, "data_hash": data_hash, "git_commit": git_state()["commit"],
               "metrics": metrics, "note": note}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a") as fh:
            fh.write(json.dumps(row, sort_keys=True, default=float) + "\n")
        return row

    def rows(self) -> list[dict]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text().splitlines() if line.strip()]

    def n_trials(self, family: str) -> int:
        """Distinct configurations evaluated in ``family`` (repeat runs of one config count once)."""
        return len({r["config_fingerprint"] for r in self.rows() if r["family"] == family})


PREREG_FIELDS = (
    ("Economic rationale", "Who is on the other side of the trade, and why would they keep paying?"),
    ("Signal definition", "Exact formula, inputs, look-backs, decision time."),
    ("Universe and data", "Tickers or selection rule, data source, survivorship handling, data hash."),
    ("Windows", "Development, validation and untouched test boundaries."),
    ("Fill convention", "Signal at close t, fill at open t+1 (or stricter)."),
    ("Cost model", "Spread, fees, impact, stress multiple; tax treatment."),
    ("Benchmark and factor models", "Matched SPY/cash blend, T-bills, FF5+momentum attribution."),
    ("Primary metric and threshold", "The one number that decides, and its pass level."),
    ("Robustness checks", "Extra lag, placebo, 2x costs, parameter neighbourhood, drop-one-asset, sub-periods."),
    ("Stop rule", "What result ends the idea; what live/paper result halts trading."),
)


def prereg_template(title: str) -> str:
    lines = [f"# Pre-registration: {title}", "",
             f"Created {dt.date.today().isoformat()}. Commit this file **before** running the test; the git "
             "timestamp is the proof of order.", ""]
    for i, (field, hint) in enumerate(PREREG_FIELDS, 1):
        lines += [f"## {i}. {field}", "", f"<!-- {hint} -->", "", "TODO", ""]
    return "\n".join(lines)


def prereg_is_complete(text: str) -> bool:
    return all(f"## {i}. {f}" in text for i, (f, _) in enumerate(PREREG_FIELDS, 1)) and "TODO" not in text
