"""Command line: ``yardstick run`` / ``yardstick fingerprint``."""

from __future__ import annotations

import argparse
from pathlib import Path

from . import config


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="yardstick")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run PRIMARY, ablations and candidates on cached or fetched data")
    r.add_argument("--cache", default="data/cache", type=Path)
    r.add_argument("--out", default="results", type=Path)
    r.add_argument("--refresh", action="store_true", help="re-download prices and DTB3")
    r.add_argument("--end", default=None, help="exclusive end date for downloads (default: today)")
    r.add_argument("--samples", type=int, default=config.BOOTSTRAP_SAMPLES)
    r.add_argument("--no-candidates", action="store_true")
    r.add_argument("--synthetic", action="store_true", help="dry run on random data, no network")
    sub.add_parser("fingerprint", help="print PRIMARY's fingerprint")
    a = ap.parse_args(argv)

    if a.cmd == "fingerprint":
        print(config.PRIMARY.fingerprint())
        return 0

    from .data import load_market_data, synthetic_market
    from .run import run_all, write_outputs

    md = synthetic_market(2500) if a.synthetic else load_market_data(a.cache, refresh=a.refresh, end=a.end)
    result = run_all(md, samples=a.samples, with_candidates=not a.no_candidates)
    paths = write_outputs(result, a.out)
    v = result["primary"]["verdict"]
    print(f"PRIMARY pre-registered target met: {v['meets_preregistered_target']} "
          f"(drawdown gap {v['max_drawdown_gap']:+.3f}, Sharpe gap {v['sharpe_gap']:+.3f})")
    for k, p in paths.items():
        print(f"{k}: {p}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
