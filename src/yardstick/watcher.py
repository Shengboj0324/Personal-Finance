"""The daily watcher: keeps paper books current, safely and idempotently.

Designed for a laptop that sleeps (dossier Section 10): every run back-fills
all complete sessions since the last processed day, so a missed schedule is
caught up rather than lost; re-running a processed day is a no-op. Each run:

1. optionally refreshes prices and keeps an "as first seen" snapshot with checksums;
2. steps every book under the root through each new complete session;
3. writes ``STATUS.md`` and appends a heartbeat (duration, sessions processed,
   missed sessions, free disk, peak memory) for measuring reliability;
4. raises alerts (log file, optional macOS notification) on stop rules,
   good-faith violations, stale data, and vendor revisions of history.

No brokerage connection exists anywhere in this code: it only simulates.
"""

from __future__ import annotations

import datetime as dt
import json
import resource
import shutil
import subprocess
import time
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from . import config
from .bootstrap import stationary_indices
from .data import PaperData, load_paper_data, snapshot
from .engine import run_backtest
from .metrics import max_drawdown
from .paper import PaperBook, StopRules
from .signals import trend_momentum_targets

ET = ZoneInfo("America/New_York")
SESSION_COMPLETE_ET = dt.time(17, 0)     # daily bars are final well after the 16:00 close


def complete_sessions(index: pd.DatetimeIndex, now: dt.datetime | None = None) -> pd.DatetimeIndex:
    """Drop today's bar unless the session is over in New York (vendors serve partial bars intraday)."""
    now = (now or dt.datetime.now(dt.timezone.utc)).astimezone(ET)
    today = pd.Timestamp(now.date())
    if now.time() < SESSION_COMPLETE_ET:
        return index[index < today]
    return index[index <= today]


# ---------------------------------------------------------------------------
# Pre-registered stop rules, from data strictly before the book starts
# ---------------------------------------------------------------------------
def stop_rules_from_history(strategy_returns: pd.Series, start, horizon_days: int = 252,
                            samples: int = 2000, quantile: float = 0.05, seed: int = config.BOOTSTRAP_SEED,
                            max_exec_cost_bps: float = config.COST_PER_SIDE * 1e4) -> StopRules:
    """Drawdown limit = the 5th percentile of one-year max drawdowns in a block bootstrap of the
    strategy's backtest before ``start`` (a 1-in-20 event if the backtest is a fair guide, as in the
    practitioner postmortem the dossier cites). Under-water limit = the longest backtest spell.
    Execution-cost limit = the frozen 2 bp/side assumption."""
    r = strategy_returns[strategy_returns.index < pd.Timestamp(start)].to_numpy()
    if len(r) < horizon_days * 2:
        raise ValueError("not enough history before the start date")
    rng = np.random.default_rng(seed)
    dds = np.array([max_drawdown(r[stationary_indices(len(r), config.BOOTSTRAP_MEAN_BLOCK, rng)[:horizon_days]])
                    for _ in range(samples)])
    wealth = np.cumprod(1 + r)
    peak = np.maximum.accumulate(wealth)
    under, longest = 0, 0
    for w, p in zip(wealth, peak):
        under = under + 1 if w < p else 0
        longest = max(longest, under)
    return StopRules(max_drawdown=float(np.quantile(dds, quantile)), max_days_underwater=int(longest),
                     max_exec_cost_bps=float(max_exec_cost_bps))


def backtest_returns(data: PaperData, strategy: str) -> pd.Series:
    """Vectorised backtest of a paper strategy (for stop-rule calibration and comparison)."""
    dec = trend_momentum_targets(data.adj.close, config.PRIMARY)
    if strategy == "C1_vol_overlay":
        from .candidates import realized_vol as rv_mod
        dec = rv_mod.vol_overlay_targets(dec, rv_mod.forecast_har(rv_mod.realized_variance(data.adj)))
    return run_backtest(data.adj, dec, strategy).returns


def init_book(root: Path, name: str, strategy: str, start, data: PaperData, **kw) -> PaperBook:
    rules = stop_rules_from_history(backtest_returns(data, strategy), start)
    return PaperBook.create(Path(root) / name, name, strategy, start, rules, **kw)


# ---------------------------------------------------------------------------
# Daily run
# ---------------------------------------------------------------------------
def books_under(root: Path) -> list[Path]:
    return sorted(p.parent for p in Path(root).glob("*/state.json"))


def notify(title: str, msg: str) -> None:  # pragma: no cover - needs macOS UI
    try:
        subprocess.run(["osascript", "-e", f'display notification "{msg}" with title "{title}"'],
                       timeout=10, check=False, capture_output=True)
    except Exception:
        pass


def run_once(root: Path, data: PaperData, now: dt.datetime | None = None, through=None,
             alert_fn=None) -> dict:
    t0 = time.time()
    root = Path(root)
    sessions = complete_sessions(data.index, now)
    if through is not None:
        sessions = sessions[sessions <= pd.Timestamp(through)]
    summary = {"run_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
               "latest_session": str(sessions[-1].date()) if len(sessions) else None, "books": {}}
    alerts = []
    for bdir in books_under(root):
        book = PaperBook.load(bdir)
        last = pd.Timestamp(book.s.last_date) if book.s.last_date else None
        todo = sessions[(sessions >= pd.Timestamp(book.s.start)) & ((sessions > last) if last is not None else True)]
        n_alerts_before = _count_lines(bdir / "alerts.log")
        for d in todo:
            book.step(data, d)
        book.save()
        new_alerts = _tail_lines(bdir / "alerts.log", _count_lines(bdir / "alerts.log") - n_alerts_before)
        alerts += new_alerts
        eq = book.equity_curve()
        summary["books"][book.s.name] = {
            "strategy": book.s.strategy, "processed": len(todo), "missed_sessions_caught_up": max(len(todo) - 1, 0),
            "last_date": book.s.last_date, "equity": float(eq["equity"].iloc[-1]) if len(eq) else book.s.initial_cash,
            "halted": book.s.halted, "pending_orders": len(book.s.pending),
            "good_faith_violations": len(book.s.good_faith_violations), "new_alerts": new_alerts}
    if summary["latest_session"]:
        lag = (pd.Timestamp(dt.date.today()) - pd.Timestamp(summary["latest_session"])).days
        if lag > 4:
            alerts.append(f"stale data: latest complete session is {summary['latest_session']}")
    summary["alerts"] = alerts
    summary["duration_s"] = round(time.time() - t0, 2)
    summary["disk_free_gb"] = round(shutil.disk_usage(root).free / 1e9, 2)
    summary["peak_rss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 1)  # bytes on macOS
    with (root / "heartbeat.jsonl").open("a") as fh:
        fh.write(json.dumps(summary, default=str) + "\n")
    (root / "STATUS.md").write_text(render_status(root, summary))
    for a in alerts:
        if alert_fn:
            alert_fn("yardstick watcher", a)
    return summary


def _count_lines(p: Path) -> int:
    return len(p.read_text().splitlines()) if p.exists() else 0


def _tail_lines(p: Path, n: int) -> list[str]:
    return p.read_text().splitlines()[-n:] if n > 0 and p.exists() else []


def render_status(root: Path, summary: dict) -> str:
    L = ["# Paper books: status", "",
         f"Last run {summary['run_utc']}; latest complete session {summary['latest_session']}; "
         f"run took {summary['duration_s']}s; free disk {summary['disk_free_gb']} GB.", "",
         "Simulated only. No orders are sent anywhere.", "",
         "| Book | Strategy | Last date | Equity | Halted | Pending orders | Good-faith violations |",
         "|---|---|---|---|---|---|---|"]
    for name, b in summary["books"].items():
        L.append(f"| {name} | {b['strategy']} | {b['last_date']} | ${b['equity']:,.2f} | {'YES' if b['halted'] else 'no'} | "
                 f"{b['pending_orders']} | {b['good_faith_violations']} |")
    if summary["alerts"]:
        L += ["", "## Alerts", ""] + [f"- {a}" for a in summary["alerts"]]
    return "\n".join(L) + "\n"


def run_daily(root: Path, cache_dir: Path, refresh: bool = True, notify_mac: bool = False,
              snapshot_root: Path | None = None) -> dict:
    """Entry point for the scheduler."""
    data = load_paper_data(cache_dir, refresh=refresh,
                           end=(dt.date.today() + dt.timedelta(days=1)).isoformat() if refresh else None)
    if refresh and snapshot_root is not None:
        snapshot(cache_dir, snapshot_root)
    return run_once(root, data, alert_fn=notify if notify_mac else None)


# ---------------------------------------------------------------------------
# Scheduling (launchd) — generated, never installed automatically
# ---------------------------------------------------------------------------
def launchd_plist(python: str, repo: Path, root: str = "paper/live", hour: int = 18, minute: int = 15,
                  label: str = "com.yardstick.watcher") -> str:
    """A LaunchAgent that runs the watcher on weekdays after the close (local time).

    launchd runs a missed calendar job when the Mac wakes; the watcher's
    back-fill makes exact timing irrelevant. ``repo`` must not be in an
    iCloud-synced folder: background jobs cannot download evicted files
    (reads fail with EDEADLK), so run it from a git worktree elsewhere. Install by copying the file to
    ~/Library/LaunchAgents and ``launchctl bootstrap gui/$UID <file>``.
    """
    days = "".join(f"""
    <dict><key>Weekday</key><integer>{d}</integer><key>Hour</key><integer>{hour}</integer><key>Minute</key><integer>{minute}</integer></dict>"""
                   for d in range(1, 6))
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>{label}</string>
  <key>ProgramArguments</key>
  <array>
    <string>{python}</string><string>-m</string><string>yardstick</string>
    <string>paper</string><string>run</string><string>--root</string><string>{root}</string>
    <string>--cache</string><string>data/live_cache</string><string>--refresh</string><string>--commit</string>
  </array>
  <key>WorkingDirectory</key><string>{repo}</string>
  <key>EnvironmentVariables</key><dict><key>PYTHONPATH</key><string>{repo}/src</string></dict>
  <key>StartCalendarInterval</key>
  <array>{days}
  </array>
  <key>StandardOutPath</key><string>{repo}/{root}/watcher.out.log</string>
  <key>StandardErrorPath</key><string>{repo}/{root}/watcher.err.log</string>
</dict>
</plist>
"""


# ---------------------------------------------------------------------------
# Backups (3-2-1): copy irreplaceable records with a checksum manifest
# ---------------------------------------------------------------------------
def backup(paths: list[Path], dest: Path) -> Path:
    import hashlib
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = Path(dest) / f"yardstick-backup-{stamp}"
    manifest = {}
    for src in paths:
        src = Path(src)
        if not src.exists():
            continue
        files = [src] if src.is_file() else [f for f in src.rglob("*") if f.is_file()]
        for f in files:
            rel = f.relative_to(src.parent)
            target = out / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, target)
            manifest[str(rel)] = hashlib.sha256(f.read_bytes()).hexdigest()
    out.mkdir(parents=True, exist_ok=True)
    (out / "MANIFEST.json").write_text(json.dumps(manifest, indent=1, sort_keys=True))
    return out


def verify_backup(backup_dir: Path) -> list[str]:
    import hashlib
    manifest = json.loads((Path(backup_dir) / "MANIFEST.json").read_text())
    bad = []
    for rel, h in manifest.items():
        f = Path(backup_dir) / rel
        if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != h:
            bad.append(rel)
    return bad
