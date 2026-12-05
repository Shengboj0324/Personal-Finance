# Pre-registration: dossier hypotheses H1–H5, H8 (baseline), H11, H12, and calibration

Committed before any of these tests is run on real data. Implementation: `src/yardstick/hypotheses.py`. The rubric thresholds are in `src/yardstick/rubric.py`:

| Outcome | Conditions |
|---|---|
| **Supports** | Deflated Sharpe > 0.95, PBO < 0.3, survives 2× costs |
| **Falsified** | PBO ≥ 0.5, negative net result, the primary metric fails, the result dies with one extra bar of lag, or placebo signals do as well |
| **Inconclusive** | Everything else, including when required evidence is missing |

Every configuration evaluated is appended to `research_log/trials.jsonl`. The deflated Sharpe uses the logged trial count of each family.

## Common fields

| Field | Setting |
|---|---|
| **Universe and data** | Kenneth French Data Library: FF5 and momentum factors; 6 portfolios on size×B/M, size×OP and size×prior return (value- and equal-weighted); 3-factor file for the 1926+ market and T-bill. ETF data as in `PREREGISTRATION.md`. Data hashes are recorded in the trial log. |
| **Fill convention** | Monthly tests: signal at month-end t, held in month t+1. Daily tests: decision at close t, fill at open t+1. |
| **Benchmark and factors** | Market (Mkt-RF + RF); matched SPY/cash or market/T-bill blends. FF5 + momentum attribution with Newey-West errors. |

### Cost model (assumptions)

| Item | Cost |
|---|---|
| Fund-like fee | 0.15% a year |
| Value turnover drag | 0.30% a year |
| Profitability turnover drag | 0.30% a year |
| Momentum turnover drag | 1.00% a year |
| ETF trades | 2 bp per side |
| Trend switches | 2 bp per side |

The 2× cost stress doubles every drag.

## Calibration (stage 3: the pipeline must reproduce known answers)

Rebuild three published factors from the 6 portfolios:

- UMD = ½(Small High + Big High) − ½(Small Low + Big Low) on prior return.
- HML = the same on B/M.
- RMW = the same on OP.

Each is compared with the published factor.

- **Pass:** correlation > 0.995 and median absolute monthly difference < 0.05%.
- **Also checked:** SPY total return against the French market, monthly, from 1999. Pass if correlation > 0.98.

## H1 — long-only profitability tilt on big caps

| Field | Setting |
|---|---|
| **Rationale** | Profitability premium (Novy-Marx 2013; FF5 RMW). Holds among big stocks. |
| **Signal** | French BIG HiOP (value-weighted; big caps in the top 30% of operating profitability; rebalanced each June). |
| **Primary metric** | Annual net excess return over the market > 0, **and** max drawdown no worse than the market's. |
| **Windows** | Full sample 1963-07 to latest. Post-publication window 2013-01 onward, reported separately. |
| **Robustness** | 2× costs; equal-weighted version; sub-periods before and after 2013; FF5 + momentum alpha. |
| **Stop rule** | Falsified if the net excess is ≤ 0 or the post-publication excess is ≤ 0. "Real but not new" if absorbed by RMW. |

## H2 — value + profitability + momentum composite

| Field | Setting |
|---|---|
| **Signal** | Equal-weight blend of BIG HiBM, BIG HiOP and BIG HiPRIOR, rebalanced monthly. |
| **Primary metric** | Composite max drawdown smaller than every single component's, **and** composite net Sharpe ≥ the best single's minus 0.10. |
| **PBO** | Over the 15-point weight grid (step 0.25 on the simplex), 10 CSCV blocks. Falsified if PBO ≥ 0.5. |
| **2026 check** | Composite drawdown over 2026-06 to 2026-09 must be smaller than momentum alone. |

## H3 — trend/cash overlay on the 1926+ market

| Field | Setting |
|---|---|
| **Signal** | At month-end, hold the market next month if the total-return index is above its 10-month average, otherwise T-bills. |
| **Primary metric** | Max drawdown shallower than the equity-weight-matched market/T-bill blend, **and** Sharpe no more than 0.10 below it. Also compared with a volatility-matched blend. |
| **Robustness** | Look-backs of 6 to 12 months; drop 1929–32 and 2007–09 in turn; after-tax version (22% short-term, 15% long-term, taxed at each exit). |
| **Falsified if** | The drawdown advantage disappears when one crisis is removed, or under most look-backs. |

## H4 — volatility timing with HAR and GARCH forecasts (H8 baseline included)

| Field | Setting |
|---|---|
| **Signal** | SPY weight = min(1, 15% ÷ forecast annual volatility), rounded down to 0.1 steps. The rest is cash. Forecasts are walk-forward HAR and GARCH(1,1), evaluated from 2002. |
| **Primary metric** | Excess Sharpe of the HAR overlay above the constant mix with the same average exposure. Bootstrap probability that the gap > 0 must be at least 0.95. Certainty-equivalent gain (γ = 4) reported. |
| **H8 baseline** | QLIKE of HAR vs GARCH vs EWMA vs naive. A time-series foundation model is not run (see the traceability matrix). |

## H5 — risk-based allocation across the 10 ETFs vs 1/N

| Field | Setting |
|---|---|
| **Signal** | Monthly rebalancing, decided at the month-end close and filled at the next open. Methods: inverse volatility (63 days); equal risk contribution; sample-covariance minimum variance; Ledoit-Wolf minimum variance. 252-day window, 50% cap. |
| **Primary metric** | Any method beating 1/N on both Sharpe and max drawdown. Hansen SPA and Romano-Wolf on daily return differences against 1/N. |
| **Falsified if** | No method shows a significant SPA advantage (p ≥ 0.05). |

## H11 — weighting sensitivity in 2023–2026

| Field | Setting |
|---|---|
| **Comparison** | Value-weighted vs equal-weighted annual returns for the BIG Hi-B/M, Hi-OP and Hi-prior portfolios and their Hi−Lo spreads, 2023-01 to latest. |
| **"Material" threshold** | More than 3 percentage points a year. Excluding the top 10 names is not possible with the free portfolio files; this limitation is stated in the result. |

## H12 — paper-trading implementation shortfall

| Field | Setting |
|---|---|
| **Comparison** | The replay paper book (traded prices, spread, impact, fees, dividends) against the engine run on the same decisions. |
| **Primary metric** | Average execution cost per side ≤ 2 bp (the frozen backtest assumption), and paper return no worse than the engine's minus 0.5% a year. |
| **Caveat** | Simulated fills cannot confirm live costs. |
