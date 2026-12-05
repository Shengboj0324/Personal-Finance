# Hypothesis tests H1–H5, H8 baseline, H11 (pre-registered)

Pre-registration: `prereg/hypotheses_2026-12.md`. French data through 2026-09-30 (hash `9146558ffec888cc`); ETF data hash `1a5a4b1a9145c9bf`. Cost drags are assumptions (see the pre-registration). Simulated results; not investment advice.

## Calibration: does the pipeline reproduce known answers?

| Check | Months | Correlation | Median abs diff | Passed |
|---|---|---|---|---|
| UMD rebuilt from 6 portfolios vs published | 1197 | 1.0000 | 0.50 bp | yes |
| HML rebuilt from 6 portfolios vs published | 1203 | 1.0000 | 0.26 bp | yes |
| RMW rebuilt from 6 portfolios vs published | 759 | 1.0000 | 0.25 bp | yes |
| SPY total return vs French market | 333 | 0.9887 | mean diff -0.45%/yr | yes |

## H1 — long-only profitability tilt (BIG HiOP, value-weighted)

| Series | CAGR | Volatility | Excess Sharpe | Max drawdown |
|---|---|---|---|---|
| Profitability tilt (net of assumed costs) | 11.56% | 15.13% | 0.51 | -48.16% |
| Market | 10.86% | 15.39% | 0.47 | -50.31% |

- Net excess over the market 0.59%/yr (Newey-West t 1.17); before 2013 0.46%, after publication (2013+) 1.04%; equal-weighted version 1.23%.
- FF5+momentum alpha 0.23%/yr (t 0.82); RMW loading 0.30 (t 15.0).
- Deflated Sharpe of the active return with 17 logged trials: 0.28.
- **Verdict: inconclusive**. deflated Sharpe 0.28 not above 0.95; alpha t 0.82 under FF5+momentum (absorbed by known factors); required evidence missing

## H2 — value + profitability + momentum composite (big caps)

| Series | CAGR | Volatility | Excess Sharpe | Max drawdown |
|---|---|---|---|---|
| Equal-weight composite | 12.25% | 15.41% | 0.55 | -50.32% |
| value alone | 12.51% | 17.47% | 0.52 | -62.08% |
| profitability alone | 11.56% | 15.13% | 0.51 | -48.16% |
| momentum alone | 12.13% | 16.72% | 0.51 | -48.83% |
| Market | 10.86% | 15.39% | 0.47 | -50.31% |

- PBO over the 15-point weight grid: 0.60 (252 splits).
- 2026 Jun–Sep drawdown: composite -0.58% vs momentum alone -5.82%.
- **Verdict: falsified**. pre-registered primary metric not met; PBO 0.60 >= 0.5; deflated Sharpe 0.88 not above 0.95; alpha t -2.65 under FF5+momentum (absorbed by known factors)

## H11 — weighting sensitivity, 2023-01-01 to 2026-09-30

| Factor | Big-Hi VW | Big-Hi EW | Hi−Lo VW | Hi−Lo EW | Material (>3 pts) |
|---|---|---|---|---|---|
| value | 23.74% | 15.15% | -0.97% | 3.18% | yes |
| profitability | 22.69% | 12.56% | -3.78% | -2.71% | yes |
| momentum | 21.75% | 17.80% | 1.87% | 6.53% | yes |

Limitation: top-10 exclusion needs stock-level data; only weighting sensitivity is tested.

## H3 — 10-month trend/cash overlay on the US market, 1926+

| Series | CAGR | Volatility | Excess Sharpe | Max drawdown |
|---|---|---|---|---|
| Trend overlay | 9.77% | 12.51% | 0.55 | -42.96% |
| Market/T-bill blend at the same equity weight (73%) | 8.72% | 13.44% | 0.45 | -71.63% |
| Volatility-matched blend (68% market) | 8.40% | 12.51% | 0.45 | -68.66% |

- Sharpe gap vs the matched blend +0.10; bootstrap 5–95%: -0.06 to +0.25; shallower drawdown in 87.05% of resamples.
- Drawdown gap by look-back (months): 6: 24.14%, 7: 18.74%, 8: 16.72%, 9: 18.75%, 10: 28.66%, 11: 26.17%, 12: 26.39%.
- Drawdown gap excluding a crisis: without 1929-1932: -2.35%, without 2007-2009: 28.66%.
- After tax (22%/15%, taxed at each exit): trend ×2241.1 vs buy-and-hold ×14332.0 (pre-tax ×10554.8 vs ×16861.0); 1.5 switches a year.
- **Verdict: falsified**. pre-registered primary metric not met; deflated Sharpe 0.29 not above 0.95; depends on one regime or sub-period

## H4 — volatility timing on SPY (with the H8 forecasting baseline)

A SPY/cash allocation test (SPY weight up to 100%, as pre-registered), like the matched blend; the 50% single-name cap applies to the trading book.

Out-of-sample next-day variance forecasts, 2002-01-02 to 2026-12-02 (lower QLIKE is better):

| Forecaster | QLIKE | MSE of annualised vol | MZ slope |
|---|---|---|---|
| naive | 0.6912 | 0.00914 | 0.591 |
| ewma | 0.4333 | 0.00805 | 0.947 |
| har | 0.3721 | 0.00673 | 1.141 |
| garch | 0.4007 | 0.00729 | 1.046 |

| Series | CAGR | Volatility | Excess Sharpe | Max drawdown |
|---|---|---|---|---|
| SPY HAR overlay | 8.43% | 12.23% | 0.59 | -31.85% |
|   its matched SPY/cash blend | 8.70% | 16.20% | 0.49 | -49.42% |
| SPY GARCH overlay | 8.68% | 12.27% | 0.60 | -31.01% |
|   its matched SPY/cash blend | 8.67% | 16.11% | 0.49 | -49.20% |

- HAR: P(Sharpe gap > 0) 84.90%, certainty-equivalent gain (γ=4) 1.44%/yr; GARCH: P(Sharpe gap > 0) 89.65%, certainty-equivalent gain (γ=4) 1.65%/yr.
- Hansen SPA against the constant mix: p = 1.000.
- **Verdict: falsified**. pre-registered primary metric not met

## H5 — risk-based allocation across the 10 ETFs vs 1/N, 1999-12-27 to 2026-12-03

| Method | CAGR | Volatility | Excess Sharpe | Max drawdown | Turnover/yr |
|---|---|---|---|---|---|
| equal | 8.85% | 18.11% | 0.45 | -53.65% | 16.34% |
| inverse_vol | 8.62% | 17.15% | 0.46 | -50.54% | 37.93% |
| erc | 8.77% | 16.97% | 0.47 | -50.42% | 20.64% |
| minvar_sample | 7.47% | 14.17% | 0.45 | -36.52% | 70.62% |
| minvar_lw | 7.64% | 14.18% | 0.46 | -36.30% | 67.49% |

- Hansen SPA vs 1/N p = 1.000; Romano-Wolf rejections: none; better on both Sharpe and drawdown: ['inverse_vol', 'erc', 'minvar_lw'].
- **Verdict: falsified**. pre-registered primary metric not met
