import argparse
import sys
from pathlib import Path
from .freeze import settings, verify
from .data import load_market, synthetic_market


def main(argv=None):
    parser = argparse.ArgumentParser(description="Frozen next-open ETF research yardstick")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("fingerprint", help="Verify and print the frozen SHA-256")
    run = commands.add_parser("run", help="Evaluate every frozen rule on one harness")
    run.add_argument("--synthetic", action="store_true", help="Generated prices, explicitly not historical results")
    run.add_argument("--refresh", action="store_true", help="Refresh locally cached Yahoo/FRED downloads")
    run.add_argument("--cache", type=Path, default=Path(".cache/yardstick"))
    run.add_argument("--output", type=Path, help="Default: reports/yardstick (real), reports/synthetic (synthetic)")
    args = parser.parse_args(argv)
    if args.command == "fingerprint":
        print(verify())
        return 0
    verify(real=not args.synthetic)
    universe = settings()["universe"]
    output = args.output or Path("reports/synthetic" if args.synthetic else "reports/yardstick")
    if args.synthetic and output.resolve() == Path("reports/yardstick").resolve():
        parser.error("Synthetic output must not overwrite historical report directory")
    market = synthetic_market(universe) if args.synthetic else load_market(universe, args.cache, args.refresh)
    from .report import run as evaluate
    summary = evaluate(market, output, progress=lambda s:print(s, flush=True))
    print(f"Wrote {output.resolve()}/report.md and summary.json")
    print(f"PRIMARY criterion: {summary['comparisons']['PRIMARY_vs_blend']['judgement']}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, RuntimeError) as exc:
        print(f"Evaluation aborted: {exc}", file=sys.stderr)
        sys.exit(1)
