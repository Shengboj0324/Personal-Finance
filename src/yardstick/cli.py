"""Command line.

    yardstick run                      frozen PRIMARY, ablations, candidates -> results/
    yardstick fingerprint              PRIMARY's frozen fingerprint
    yardstick paper init|run|replay|status|plist
    yardstick hypotheses               H1-H5, H8 baselines, H11, calibration -> results/hypotheses/
    yardstick h8                       H8: zero-shot TSFM vs HAR-RV -> results/hypotheses/H8_tsfm.md
    yardstick economics                dossier Section 9 arithmetic -> results/economics.md
    yardstick backup --to DIR          copy irreplaceable records with a checksum manifest
    yardstick prereg NAME              write a pre-registration template to prereg/
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import config

ROOT = Path(__file__).resolve().parents[2]


def commit_records(root: Path, session: str | None) -> None:
    """Commit the paper records locally so the forward record is versioned. Never pushes."""
    import subprocess
    subprocess.run(["git", "add", str(root)], check=False)
    if subprocess.run(["git", "diff", "--cached", "--quiet"], check=False).returncode != 0:
        subprocess.run(["git", "commit", "-q", "-m", f"paper: watcher run through {session}"], check=False)


def log_run_trials(result: dict) -> None:
    """Record every configuration the yardstick run evaluated in the 'etf_rules' family."""
    from dataclasses import asdict
    from .registry import TrialRegistry
    from .robustness import NEIGHBOURHOOD
    from .validation import parameter_neighbourhood
    reg = TrialRegistry()
    h = result["meta"]["data_hash"]
    p = result["primary"]
    reg.record("etf_rules", "PRIMARY", asdict(config.PRIMARY) | {"name": None}, p["verdict"], h, kind="confirmatory")
    for a, row in zip(config.ABLATIONS, result["ablations"]):
        reg.record("etf_rules", a.name, asdict(a) | {"name": None}, row["verdict"], h, kind="ablation")
    for r in parameter_neighbourhood(config.PRIMARY, NEIGHBOURHOOD):
        reg.record("etf_rules", r.name, asdict(r) | {"name": None},
                   {"meets_target": p.get("robustness", {}).get("neighbourhood", {}).get(r.name)}, h, kind="exploratory")
    for k, c in result.get("candidates", {}).items():
        reg.record("etf_rules", k, {"candidate": k}, c["verdict"], h, kind="confirmatory")
    for k, c in result.get("external", {}).items():
        reg.record("etf_rules", f"{k}_external", c["rule"], c["verdict"], h, kind="exploratory",
                   note="another implementation's rule, ported for comparison; not pre-registered here")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="yardstick")
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="run PRIMARY, ablations and candidates")
    r.add_argument("--cache", default="data/cache", type=Path)
    r.add_argument("--out", default="results", type=Path)
    r.add_argument("--refresh", action="store_true")
    r.add_argument("--end", default=None)
    r.add_argument("--samples", type=int, default=config.BOOTSTRAP_SAMPLES)
    r.add_argument("--no-candidates", action="store_true")
    r.add_argument("--synthetic", action="store_true")
    r.add_argument("--no-log", action="store_true", help="do not append to the trial registry")
    sub.add_parser("fingerprint")

    p = sub.add_parser("paper", help="paper-trading books (simulation only)")
    psub = p.add_subparsers(dest="pcmd", required=True)
    pi = psub.add_parser("init")
    pi.add_argument("--root", default="paper/live", type=Path)
    pi.add_argument("--name", required=True)
    pi.add_argument("--strategy", default="PRIMARY", choices=["PRIMARY", "C1_vol_overlay"])
    pi.add_argument("--start", required=True)
    pi.add_argument("--cash", type=float, default=1000.0)
    pi.add_argument("--whole-shares", action="store_true")
    pi.add_argument("--cache", default="data/live_cache", type=Path)
    pr = psub.add_parser("run")
    pr.add_argument("--root", default="paper/live", type=Path)
    pr.add_argument("--cache", default="data/live_cache", type=Path,
                    help="kept separate from data/cache so the frozen research data (and its pins) never change")
    pr.add_argument("--refresh", action="store_true")
    pr.add_argument("--notify", action="store_true", help="macOS notification on alerts")
    pr.add_argument("--snapshots", default="data/snapshots", type=Path)
    pr.add_argument("--commit", action="store_true",
                    help="commit the updated paper records to the current local branch (never pushes)")
    prp = psub.add_parser("replay")
    prp.add_argument("--start", default="2025-01-02")
    prp.add_argument("--end", default=None)
    prp.add_argument("--out", default="paper/replay", type=Path)
    prp.add_argument("--cache", default="data/cache", type=Path)
    ps = psub.add_parser("status")
    ps.add_argument("--root", default="paper/live", type=Path)
    pp = psub.add_parser("plist")
    pp.add_argument("--root", default="paper/live")
    pp.add_argument("--out", default="ops/com.yardstick.watcher.plist", type=Path)

    h = sub.add_parser("hypotheses")
    h.add_argument("--cache", default="data/cache", type=Path)
    h.add_argument("--out", default="results/hypotheses", type=Path)
    h.add_argument("--no-log", action="store_true", help="do not append to the trial registry")

    h8 = sub.add_parser("h8", help="H8: zero-shot TSFM vs HAR-RV (needs torch and chronos-forecasting)")
    h8.add_argument("--cache", default="data/cache", type=Path)
    h8.add_argument("--out", default="results/hypotheses", type=Path)
    h8.add_argument("--model-dir", default=None, type=Path)
    h8.add_argument("--no-log", action="store_true", help="do not append to the trial registry")

    e = sub.add_parser("economics")
    e.add_argument("--out", default="results/economics.md", type=Path)

    b = sub.add_parser("backup")
    b.add_argument("--to", required=True, type=Path)

    pg = sub.add_parser("prereg")
    pg.add_argument("name")

    a = ap.parse_args(argv)

    if a.cmd == "fingerprint":
        print(config.PRIMARY.fingerprint())
        return 0

    if a.cmd == "run":
        from .data import load_market_data, synthetic_market
        from .run import run_all, write_outputs
        md = synthetic_market(2500) if a.synthetic else load_market_data(a.cache, refresh=a.refresh, end=a.end)
        result = run_all(md, samples=a.samples, with_candidates=not a.no_candidates)
        paths = write_outputs(result, a.out)
        if not a.synthetic and not a.no_log:
            log_run_trials(result)
        v = result["primary"]["verdict"]
        print(f"PRIMARY pre-registered target met: {v['meets_preregistered_target']} "
              f"(drawdown gap {v['max_drawdown_gap']:+.3f}, Sharpe gap {v['sharpe_gap']:+.3f})")
        for k, path in paths.items():
            print(f"{k}: {path}")
        return 0

    if a.cmd == "paper":
        from . import watcher
        if a.pcmd == "init":
            from .data import load_paper_data
            data = load_paper_data(a.cache)
            book = watcher.init_book(a.root, a.name, a.strategy, a.start, data, initial_cash=a.cash,
                                     fractional=not a.whole_shares)
            print(f"created {book.root} with stop rules {book.s.stop}")
            return 0
        if a.pcmd == "run":
            s = watcher.run_daily(a.root, a.cache, refresh=a.refresh, notify_mac=a.notify,
                                  snapshot_root=a.snapshots)
            print((a.root / "STATUS.md").read_text())
            if a.commit:
                commit_records(a.root, s.get("latest_session"))
            return 1 if any(b["halted"] for b in s["books"].values()) else 0
        if a.pcmd == "status":
            print((a.root / "STATUS.md").read_text() if (a.root / "STATUS.md").exists() else "no runs yet")
            return 0
        if a.pcmd == "plist":
            a.out.parent.mkdir(parents=True, exist_ok=True)
            a.out.write_text(watcher.launchd_plist(sys.executable, ROOT, a.root))
            print(f"wrote {a.out}. Install with: cp {a.out} ~/Library/LaunchAgents/ && "
                  f"launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/{a.out.name}")
            return 0
        if a.pcmd == "replay":
            from .data import load_paper_data
            from .replay import render, replay
            data = load_paper_data(a.cache)
            res = replay(data, a.out, a.start, a.end)
            (a.out / "REPORT.md").write_text(render(res))
            print((a.out / "REPORT.md").read_text())
            return 0

    if a.cmd == "hypotheses":
        from .hypotheses import run_hypotheses
        run_hypotheses(a.cache, a.out, log_trials=not a.no_log)
        print((a.out / "REPORT.md").read_text())
        return 0

    if a.cmd == "h8":
        from .candidates import tsfm
        pred = tsfm.chronos_predictor(a.model_dir) if a.model_dir else None
        res = tsfm.run_h8(a.cache, a.out, log_trials=not a.no_log, predictor=pred)
        print(tsfm.render(res))
        return 0

    if a.cmd == "economics":
        from .economics import render_report
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(render_report())
        print(a.out.read_text())
        return 0

    if a.cmd == "backup":
        from .watcher import backup, verify_backup
        out = backup([ROOT / "paper", ROOT / "research_log", ROOT / "data" / "snapshots", ROOT / "results"], a.to)
        bad = verify_backup(out)
        print(f"backup at {out}; verification {'OK' if not bad else 'FAILED: ' + ', '.join(bad)}")
        return 0 if not bad else 1

    if a.cmd == "prereg":
        from .registry import prereg_template
        path = ROOT / "prereg" / f"{a.name}.md"
        if path.exists():
            print(f"{path} exists; pre-registrations are never overwritten")
            return 1
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(prereg_template(a.name))
        print(f"wrote {path}; fill it in and commit it before running the test")
        return 0
    return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
