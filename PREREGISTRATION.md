# Pre-registration: ETF trend/momentum yardstick

Committed before the first run on real market data. The git history is the record: any later change to `PRIMARY` or to the execution conventions changes `PRIMARY_FINGERPRINT`, and `tests/test_yardstick.py::test_primary_is_frozen` will fail.

## Purpose

A fixed yardstick for a ~$1,000 long-only US ETF account. The question: can a slow trend-and-momentum rule, checked every day and traded at the next open, cut the worst loss relative to simply holding the same average stock exposure in SPY and cash? It is the baseline a later algorithm has to beat. It is not a claim that this book should be traded.

## Frozen rule (`config.PRIMARY`, fingerprint `901e2d9b08ab3e34`)

- **Universe:** SPY plus the nine original sector SPDRs (XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY).
- **Eligibility at the close of day t:**
  - the total-return close is above its 200-day simple moving average;
  - 12-1 momentum (close at t−21 over close at t−252, minus 1) is positive.
- **Selection:**
  - eligible ETFs are ranked by 12-1 momentum, and the top 3 are held at 1/3 each;
  - an ETF already held stays while it is eligible and ranked within the top 5;
  - empty slots stay in cash.
- **Execution:**
  - decided with prices through t, filled at the open of t+1;
  - the overnight gap belongs to the old weights;
  - trades happen only when the decided target changes.
- **Constraints:** long only, weights sum to at most 1, no leverage, no name above 50%, remainder in cash.
- **Costs:** 2 bp on every dollar bought or sold.
- **Cash:**
  - BIL total return strictly after 2007-05-30;
  - before that, the previous trading day's FRED DTB3 yield accrued over the calendar days elapsed (discount basis, /360).

## Comparison

- **Matched blend:**
  - SPY at PRIMARY's average equity weight, with the rest in cash;
  - rebalanced to target at the open on the first trading day of each month;
  - same costs and same dates.
- **Reference series:** SPY buy-and-hold and cash are reported for context.

## Pre-registered success target

1. PRIMARY's maximum drawdown is shallower than the matched blend's.
2. PRIMARY's excess Sharpe over cash is no more than **0.20** below the matched blend's.

Wealth maximisation is not the goal.

## Required reports

CAGR, volatility, excess Sharpe over cash, maximum drawdown, average equity weight, one-way turnover, and a stationary block-bootstrap range (2,000 resamples, mean block 63 days, seed 20261204) on the Sharpe gap and the drawdown gap versus the matched blend.

## Ablations and candidates

Ablations (`config.ABLATIONS`) and candidate algorithms (`yardstick.candidates`) are reported next to PRIMARY. **They cannot replace PRIMARY as the benchmark after the results are seen.** Candidate settings are fixed in `config.py` in this same commit:

| Candidate | Settings |
|---|---|
| **C1: next-day realised volatility** | HAR-RV on a range-based realised-variance proxy for SPY; overlay scales PRIMARY to a 15% annual volatility target; scale rounded down to 0.1 steps |
| **C2: cointegrated pairs, long-only** | 252-day formation, 63-day trading, Engle-Granger p < 0.05; enter at \|z\| > 2, exit at z = 0; only the cheap leg is bought; 25% per position |
| **C3: Ledoit-Wolf shrinkage** | Long-only minimum-variance split of PRIMARY's equity sleeve over the selected ETFs; 252-day window; 50% cap |
