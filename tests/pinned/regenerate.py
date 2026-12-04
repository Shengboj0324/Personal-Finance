"""Regenerate the pinned regression results. Run only on purpose, and say why in the commit.

    PYTHONPATH=src .venv/bin/python tests/pinned/regenerate.py            # synthetic pin
    PYTHONPATH=src .venv/bin/python tests/pinned/regenerate.py --real     # also the real-data pin

The real-data pin is tied to the data hash of the local cache, so it is only
checked when the cached data is byte-for-byte the data that produced it.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from yardstick.data import load_market_data, synthetic_market
from yardstick.run import run_all

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SYNTH_DAYS, SYNTH_SEED, SYNTH_SAMPLES = 2000, 7, 200
REAL_SAMPLES = 2000
VOLATILE = {"run_utc", "fetch"}


def strip(d):
    if isinstance(d, dict):
        return {k: strip(v) for k, v in d.items() if k not in VOLATILE and not k.startswith("_")}
    if isinstance(d, list):
        return [strip(v) for v in d]
    return d


def synthetic_result() -> dict:
    return strip(run_all(synthetic_market(SYNTH_DAYS, seed=SYNTH_SEED), samples=SYNTH_SAMPLES,
                         ablation_samples=SYNTH_SAMPLES))


def real_result(cache: Path) -> dict:
    return strip(run_all(load_market_data(cache, refresh=False), samples=REAL_SAMPLES))


def _dump(obj, path: Path) -> None:
    path.write_text(json.dumps(obj, indent=1, sort_keys=True, default=float))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--real", action="store_true")
    a = ap.parse_args()
    _dump(synthetic_result(), HERE / "synthetic.json")
    if a.real:
        _dump(real_result(ROOT / "data" / "cache"), HERE / "real_data.json")
