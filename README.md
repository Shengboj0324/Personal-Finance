# Personal-Finance: research dossier and ETF yardstick

- `reports/`, `research_notes/`: the research-phase dossier and its source notes.
- `src/yardstick/`: a frozen, long-only US ETF baseline and the evaluation harness every later algorithm must clear.

## Yardstick in one paragraph

A slow trend-and-momentum rule over SPY and the nine original sector SPDRs works as follows:

- **Signal:** each day at the close, it picks up to three ETFs that are above their 200-day average and have positive 12-1 momentum.
- **Execution:** it trades at the next open, paying 2 bp per side.
- **Comparison:** it is measured against a SPY/cash blend holding the same average equity weight.

The rule, costs, cash proxy and the success target were committed before the first real-data run; see [PREREGISTRATION.md](PREREGISTRATION.md). This is a measuring stick, not a recommendation to trade.

## Run it

```bash
python3.11 -m venv .venv
.venv/bin/pip install -e ".[dev,yahoo]"
.venv/bin/python -m pytest
.venv/bin/python -m yardstick run --refresh     # downloads prices + FRED DTB3 into data/cache/
```

If `python -m yardstick` reports `No module named yardstick`, macOS has marked the editable install's `.pth` file hidden, and Python 3.11 skips hidden `.pth` files. Prefix the command with `PYTHONPATH=src`. The tests do not need this, because pytest adds `src` itself.

Outputs go to `results/`: `report.md`, `summary.json`, and `daily_returns.csv` (not committed). Run without `--refresh` to reuse the cache.

To dry-run without network, use `yardstick run --synthetic`.

**Data source.** Yahoo Finance via the unofficial `yfinance` client. Yahoo's terms restrict automated collection, so the cache stays local and is never committed. You can supply prices from any other vendor instead: put per-ticker CSVs (`Date,Open,High,Low,Close,Adj Close`) in `data/cache/`, add the BIL CSV and FRED's `DTB3.csv`, and run without `--refresh`.

## Rules the harness enforces

| Rule | Where |
|---|---|
| Signals at the close of t use prices through t; fills at the open of t+1; the overnight gap belongs to the old weights | `engine.py`, `signals.py`; tests `test_targets_use_only_past_prices`, `test_overnight_gap_belongs_to_old_weights` |
| Long only, weights sum ≤ 1, no leverage, no name above 50% | `signals.check_targets`, called by the engine |
| 2 bp on every dollar bought or sold | `engine.py`; `test_cost_is_two_bp_per_side` |
| Cash: BIL after 2007-05-30, lagged DTB3 before | `data.build_cash_returns`; `test_cash_uses_lagged_tbill_then_bil` |
| `PRIMARY` frozen; ablations reported but never substituted | `config.PRIMARY_FINGERPRINT`; `test_primary_is_frozen` |
| Required metrics and a block-bootstrap range on the Sharpe gap | `metrics.py`, `bootstrap.py`, `evaluate.py` |

## Tests (38)

| File | What it checks |
|---|---|
| `tests/test_yardstick.py` | Unit tests: no look-ahead, fill timing, costs, cash switch-over, constraints, the frozen rule, matched blend, bootstrap, candidate constraints. |
| `tests/test_crosscheck.py` | Independent implementations, each of which agrees to about 1e-10. See the cross-checks below. |
| `tests/test_pinned.py` | Regression pins. A synthetic run is pinned (always checked). The real-data run is pinned in `tests/pinned/real_data.json`, checked only when the local cache has the same data hash (`1a5a4b1a9145c9bf`). Regenerate pins on purpose with `tests/pinned/regenerate.py`. |
| `tests/test_data_crosscheck.py` | Yahoo data against FRED, from the local cache. SPY price return tracks the S&P 500 index within 0.6% a year, the dividend adjustment adds 0.8–3% a year, and BIL tracks the average 3-month T-bill yield within 0.8% a year. Set `YARDSTICK_NETWORK=1` to fetch FRED `SP500`. |

Cross-checks in `tests/test_crosscheck.py`:

- The engine against a separate share-and-dollar simulator. Mutation checks confirmed it catches a 1 bp cost change and a same-day fill.
- Ledoit-Wolf against scikit-learn.
- The HAR fit against statsmodels OLS.
- Garman-Klass against a hand calculation.
- The size and power of the Engle-Granger test.
- The metrics against plain pandas formulas.
- The bootstrap's block length.

## Candidate algorithms (`src/yardstick/candidates/`)

Each candidate is judged against its own matched blend (the same bar as PRIMARY) and against PRIMARY on common dates.

| Module | What it does |
|---|---|
| `realized_vol.py` | Next-day SPY variance forecasts: naive, EWMA and walk-forward HAR-RV, using a range-based realised-variance proxy. Includes QLIKE and Mincer-Zarnowitz evaluation, plus a 15%-volatility-target overlay on PRIMARY. |
| `pairs.py` | Engle-Granger cointegration over 45 ETF pairs on rolling formation windows. It trades long-only, buying only the cheap leg, and records how many pairs pass the test compared with chance. |
| `shrinkage.py` | Ledoit-Wolf covariance shrinkage. It splits PRIMARY's equity sleeve by minimum variance, and runs an out-of-sample test of sample versus shrunk covariance. |

## Results of the first run (data through 2026-12-03)

Full tables are in [results/report.md](results/report.md). Evaluation window: 1999-12-23 to 2026-12-03.

| | CAGR | Vol | Excess Sharpe | Max DD | Avg equity |
|---|---|---|---|---|---|
| PRIMARY | 5.2% | 14.1% | 0.30 | −37.8% | 86% |
| Matched SPY/cash blend | 7.4% | 16.5% | 0.40 | −49.5% | 86% |
| SPY buy and hold | 8.1% | 19.3% | 0.40 | −55.2% | 100% |

**PRIMARY met the pre-registered target, but the evidence is weak.**

- **Point estimates:**
  - drawdown 11.7 points shallower;
  - Sharpe 0.10 below the blend, inside the allowed 0.20.
- **Bootstrap (2,000 resamples):**
  - the drawdown advantage appears in only 56% of resamples;
  - the Sharpe gap clears −0.20 in 75% of resamples;
  - the 5–95% range of the Sharpe gap is −0.34 to +0.13.
- **What drives it:** the 2000–02 and 2008 bear markets. After 2010, PRIMARY trailed the blend on both CAGR and Sharpe.

**Candidates:**

- **C1, HAR volatility overlay.** This is the only candidate that improved on PRIMARY on common dates (2001 onward):
  - max DD −18.7% vs −28.9%;
  - Sharpe +0.06 at the median;
  - the shallower drawdown appears in 99% of resamples.

  The HAR model also beat EWMA and the naive forecast out of sample. Even so, this is one pre-specified test, not a proven edge.
- **C2, long-only pairs.** Failed. Pairs passed the cointegration test about as often as chance predicts (3.4 vs 2.25 of 45), and the book underperformed its blend.
- **C3, Ledoit-Wolf sleeve.** No improvement on PRIMARY. Shrinkage is light with 10 ETFs and 252 days of data, and it did not lower realised minimum-variance volatility out of sample.
