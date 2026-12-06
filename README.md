# Personal-Finance: quant research dossier, frozen ETF yardstick, hypothesis tests and paper trading

A research codebase for a ~$1,000 long-only US ETF account. It turns the research dossier (`reports/`) into tested code:

- a frozen, pre-registered baseline;
- the dossier's evaluation standards;
- pre-registered tests of the dossier's hypotheses on real data;
- a paper-trading book that trades like a small cash account, run by a daily watcher.

**Nothing here connects to a broker or places real orders.** The results are simulations, not investment advice.

Every dossier requirement is mapped to its code and tests, or to a stated reason it is not done, in [docs/TRACEABILITY.md](docs/TRACEABILITY.md).

## Layout

| Path | What it is |
|---|---|
| `reports/`, `research_notes/` | The research dossier and its source notes |
| `PREREGISTRATION.md`, `prereg/` | Pre-registrations, committed before each real-data run |
| `src/yardstick/` | The package (modules below) |
| `tests/` | 119 tests: unit, independent cross-checks, pinned regressions, data cross-checks |
| `results/` | Yardstick report, hypothesis report (`results/hypotheses/`), economics |
| `paper/replay/` | Paper books replayed day by day over 2025-01-02 to 2026-12-03 |
| `paper/live/` | The forward paper record (started at the 2026-12-04 close) |
| `research_log/trials.jsonl` | Append-only log of every configuration evaluated (feeds the deflated Sharpe) |
| `ops/com.yardstick.watcher.plist` | launchd job for the daily watcher, generated per machine by `yardstick paper plist` (not committed, not installed) |
| `docs/TRACEABILITY.md` | Dossier requirement → code → test matrix |

### Modules

| Module | Purpose |
|---|---|
| `config` | Frozen `PRIMARY` rule and fingerprint, ablations, candidate settings |
| `data` | Yahoo/FRED loaders, total-return adjustment, cash series, validation, cash dividends, volume, point-in-time snapshots |
| `signals`, `engine`, `evaluate`, `metrics`, `bootstrap` | Next-open backtest engine, matched blend, metrics panel, block bootstrap |
| `stats` | Lo Sharpe inference, PSR/DSR, MinTRL/MinBTL, PBO (CSCV), Holm/BH/BY, Harvey-Liu haircut, Reality Check, SPA, Romano-Wolf, Newey-West |
| `validation` | Chronological split, walk-forward, purged/embargoed K-fold, CPCV, extra-lag, placebo, neighbourhood, drop-one |
| `robustness`, `rubric` | Robustness panel and the go / inconclusive / falsified rubric |
| `registry` | Trial registry, provenance, pre-registration template |
| `costs`, `tax` | Spreads, square-root impact, dated SEC §31 and FINRA TAF schedules, settlement cycles; FIFO tax lots with wash sales |
| `paper`, `watcher`, `replay` | Paper book, daily watcher (idempotent catch-up, heartbeat, alerts, backups, launchd), historical replay |
| `candidates/` | C1 HAR/GARCH volatility, C2 long-only cointegrated pairs, C3 Ledoit-Wolf shrinkage; `codms.py` ports another agent's rule as an external comparison (see `docs/CROSS_IMPLEMENTATION.md`) |
| `hypotheses`, `french` | Calibration and H1–H5, H8 baseline, H11 on Ken French data and ETFs |
| `edgar`, `economics` | Point-in-time XBRL fundamentals; Section 9 arithmetic |

## Setup

The project folder sits on an iCloud-synced Desktop. macOS evicts synced files to save space, which makes imports hang, so keep the environment **outside** the synced folder:

```bash
python3.11 -m venv ~/.venvs/yardstick
```

```bash
~/.venvs/yardstick/bin/pip install -r requirements.lock && ~/.venvs/yardstick/bin/pip install -e ".[dev,yahoo]"
```

```bash
~/.venvs/yardstick/bin/python -m pytest
```

Prefix commands with `PYTHONPATH=src` if `python -m yardstick` reports `No module named yardstick`. This happens when macOS has hidden the editable install's `.pth` file.

### Data

Prices come from Yahoo through the unofficial `yfinance` client. Yahoo restricts automated collection, so all downloaded data stays in local, git-ignored caches. Other data comes from FRED and the Ken French Data Library.

| Cache | Purpose |
|---|---|
| `data/cache/` | Frozen research data. Its hash pins the real-data regression test |
| `data/live_cache/` | Refreshed daily by the watcher |

## Commands

| Command | What it does |
|---|---|
| `yardstick run` | Frozen PRIMARY vs the matched blend, ablations, candidates and the robustness panel → `results/report.md` |
| `yardstick hypotheses` | Calibration, H1–H5, H8 baseline and H11 → `results/hypotheses/REPORT.md` |
| `yardstick paper replay --start 2025-01-02` | Day-by-day paper trading on real history → `paper/replay/REPORT.md` |
| `yardstick paper init --name NAME --strategy PRIMARY --start DATE` | Create a paper book. Stop rules are fixed from data before DATE |
| `yardstick paper run --refresh [--notify]` | The daily watcher: refresh, snapshot, step all books, status, alerts |
| `yardstick paper plist` | Write the launchd job (install it yourself; see below) |
| `yardstick economics` | Section 9 arithmetic → `results/economics.md` |
| `yardstick backup --to /Volumes/External` | Copy records with a checksum manifest and verify them |
| `yardstick prereg NAME` | Start a 10-field pre-registration |

To schedule the watcher on weekdays at 18:15 local time, install the generated job yourself:

```bash
cp ops/com.yardstick.watcher.plist ~/Library/LaunchAgents/ && launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.yardstick.watcher.plist
```

If the Mac is asleep at that time, launchd runs the job on wake, and the watcher back-fills any missed sessions. Commit `paper/live/` periodically to keep the forward record in git.

## Results so far (data through 2026-12-03)

**Yardstick** (`results/report.md`):

- **Pre-registered target:** PRIMARY met its point-estimate target. Max drawdown was −37.8% vs −49.5% for the matched blend, and the Sharpe gap was −0.10.
- **Rubric verdict: inconclusive.**
  - Deflated Sharpe is 0.41 against the 0.95 threshold.
  - PBO is 0.20.
  - The target survives an extra bar of lag and 2× costs.
  - 35% of placebo books with random names do as well, so much of the effect comes from the cash timing, not the ETF selection.
- **C1 (HAR volatility overlay) is the best candidate, also inconclusive.** DSR is 0.66 and PBO 0.30.

**Hypotheses** (`results/hypotheses/REPORT.md`, pre-registered in `prereg/hypotheses_2026-12.md`):

- **Calibration passes.** UMD, HML and RMW are rebuilt exactly from the French portfolios.
- **H1 profitability tilt: inconclusive.** +0.59% a year over the market (t 1.2), absorbed by RMW.
- **H2 composite: falsified.** PBO is 0.60.
- **H3 1926+ trend overlay: falsified** under the pre-registered robustness rule, because its drawdown edge depends on 1929–32.
- **H4 volatility timing: falsified** at the 95% bar, with a higher Sharpe in 85–90% of resamples.
- **H5 risk-based allocation: falsified.** No significant edge over 1/N.
- **H11:** value- vs equal-weighting changes the 2023–26 conclusions materially.

**Paper replay, 2025-01-02 to 2026-12-03** (`paper/replay/REPORT.md`):

| Starting with $1,000 | Ending value |
|---|---|
| PRIMARY | $1,086 |
| C1 | $1,124 |
| SPY | $1,279 |
| Matched blend | about $1,255–1,275 |

- **Execution cost:** about 1 bp per side, inside the 2 bp model, so H12 holds in simulation.
- **Wash sales:** frequent when the rule re-enters a position within 30 days.

**What this means:** none of the strategies has shown an edge that clears the dossier's evidence bar. The project's value so far is a tested research and paper-trading pipeline, not a profitable system.
