# Cash-Overlay Dual Momentum Swing (CODMS)

Research note for a long-only, unlevered daily swing book on liquid US ETFs. This is a test of a pre-registered hypothesis. It is not a recommendation to trade, and it is not a claim of alpha.

The rules in `algorithms/codms/spec.py` (`PRIMARY`) were written from the feasibility dossier and from the practitioner record below. They are locked by `tests/test_codms.py`. A backtest that looks good or bad does not change them. Ablations are reported beside the primary book. A better ablation is a finding, not a new spec.

Labels: **[PUB]** published research, **[REP]** a replication or critique, **[INF]** an inference. Posts are tagged **[firsthand-live]**, **[firsthand-sim]**, **[expert-opinion]**, **[org-primary]**, **[secondary]**, **[promo]**, or **[unverifiable]**.

## 1. What the documentation gets right

The dossier in `reports/Personal quant research feasibility.md` is stronger than a typical retail strategy write-up, because it separates evidence from inference and it ranks ideas by what a ~$1,000 long-only account can actually test.

- The strategy map is aimed at the right constraint. Slow, broad premia (market beta, profitability/quality, 12-1 momentum, value, a low-volatility tilt, a trend/cash overlay) are the families with a published record. Short-term reversal, pairs, PEAD, technical-rule searches, and microstructure are poor fits once costs, shorting, and data quality are included. Chen and Velikov's cost adjustment leaves the average anomaly near 4 bps a month. McLean and Pontiff find about a 58% post-publication decay. That is the hurdle, not a backtest Sharpe.
- The evaluation note is the actual edge in the repo. It names purged cross-validation, the probability of backtest overfitting, the deflated Sharpe, and the minimum backtest length. The Quantopian result it cites (888 algorithms, backtest Sharpe versus out-of-sample R² below 0.025) says process beats a headline ratio. The power table says a Sharpe of 0.3–0.5 needs on the order of 17–45 years to separate from zero. A 25-year ETF test cannot confirm a modest edge. "Inconclusive" is a valid result.
- Hypothesis H3 is the right benchmark. A cash-heavy strategy must be compared with a volatility-matched or equity-weight-matched blend of the same index and T-bills, not with 100% SPY. Beating a full equity investment by sitting in cash during a bear market is mostly beta timing, and it is easy to over-claim.
- The economics are honest. At $1,000, a 2% excess return is about $20 a year. A $30 monthly data bill is 36% of the account per year. The project can earn a research record. It cannot earn a hardware budget.
- The 2026-11-30 X review already did the hard part of social research: it checked Grok's leads against the posts, and it recorded when the model mis-scoped a lead. This pass extends that method instead of replacing it.

## 2. Where the documentation is in tension with itself

These are reasons to be careful, not reasons to throw the dossier out.

1. **Trend and sector rotation are hypotheses, not established alpha.** The same map that ranks a trend/cash overlay as a drawdown tool also cites Huang, Li, Wang, and Zhou (2020): asset-by-asset time-series momentum is weak, and a lot of the profit looks like a sample-mean rule. Welch and Goyal, updated with Zafirov (2024), is the standing warning on macro timing. H3 can fail by whipsaw. CODMS is an implementation of that hypothesis, not a proof of it.
2. **The notes disagree about the 2026 momentum crash.** `current_developments.md` still says there was no discrete 2025–26 momentum crash. The report's later edit, and `x_research.md`, document the Ken French UMD drawdown of −17.9% from 2026-06-22 to 2026-09-03, and the 2026-11-05 equity selloff (S&P 500 −4.36% on the FRED series the report cites). The later, sourced edit is the one this algorithm treats as real. The crash is a stress period the backtest must include, not a reason to invent a faster exit.
3. **`practitioner_experience.md` says X was inaccessible.** `x_research.md` later read it. Anyone citing the practitioner note alone will understate the primary-post record.
4. **Many figures are marked [NV] or carried from secondary summaries.** The evaluation note itself says the MinBTL "45 configurations / 5 years" example was checked through secondary summaries. I use those figures as the dossier's stated hurdles, not as numbers I re-derived from the papers in this session.
5. **The research sequence stopped at stage 0.** There was no code, no locked spec, and no logged trial. A second agent can still edit the shared notes. This work adds `algorithms/codms/` and this note only. It does not revise the shared dossier.
6. **Free ETF history cannot certify a stock-picking edge.** Yahoo adjusted prices are not CRSP. The sector SPDRs that still exist are a mild survivorship screen: the funds did not die, but a dead-fund study would still be the right standard for a stock book. CODMS does not claim that standard.
7. **A literal daily mean-reversion swing contradicts the dossier.** Novy-Marx and Velikov find short-term reversal's profits largely vanish after costs. Sullivan, Timmermann, and White find the apparent success of thousands of technical rules does not survive a data-snooping correction. Building an RSI/MACD daily stock trader would ignore the repo in order to match the phrase "daily swing."

## 3. What "daily swing" means here

A swing hold is longer than a day and shorter than a passive decade. The honest reading, given the evidence, is:

- Form the signal slowly (12-1 momentum and a 200-session trend).
- Check it every session after the close.
- Trade at the next open, and only when the holding set changes, the risk gate fails, or the volatility budget moves by a pre-set band.
- Keep a name at least 10 sessions unless the risk gate fails.
- Hold cash when nothing qualifies. Cash is a position.

That is a daily decision with a swing holding period. It is not a day trade, and it does not use a 5-day reversal.

Daniel and Moskowitz (2016) locate momentum crashes mainly in the short leg, in rebounds after panics. A long-only book does not hold that short leg. A fast "panic to cash" rule is a market-timing overlay with a weak out-of-sample record, and it can miss the rebound. The pre-registered risk exit is the slow one: a name is sold when it is no longer above its 200-session average or its 12-1 return is no longer positive.

## 4. X and social-media pass, 2026-12-04

This pass is not a full-archive search. `search_posts_all` and `get_posts_counts_recent` returned a client error: the token does not grant `developer.billing.write`, so those billed endpoints did not run. What ran was `get_users_posts` on named accounts (retweets excluded) and `search_news`. News rows are Grok summaries of posts. They are **[secondary]**. None of them enter the signal. Quiet failures are under-posted, and no account statement was audited.

The prior signed-in review (2026-11-30) remains the baseline. Useful primary posts from that review, not re-litigated here:

- Rob Carver, 2025-12-19, on weak versus strong alpha: [status/2002058449929318783](https://x.com/investingidiocy/status/2002058449929318783). **[expert-opinion]**
- Carver's true-backtesting note, 2026-11-27: [status/2126361867446521921](https://x.com/investingidiocy/status/2126361867446521921) and [the write-up](https://qoppac.blogspot.com/2026/11/introducing-true-backtesting.html). The protocol includes testing the inverse of a rule. **[expert-opinion]**
- macrocephalopod on a purge/lookahead bug, 2025-01-30: [status/1885022263633994105](https://x.com/macrocephalopod/status/1885022263633994105). **[expert-opinion]**
- A posted lookahead example (Sharpe 2.88 versus 0) from Rossst_03, 2026-10-29: [status/2117009953487786043](https://x.com/Rossst_03/status/2117009953487786043). **[firsthand-sim]**
- optionstories on pre-committed kill rules, 2026-11-20: [status/2123662841161125921](https://x.com/optionstories/status/2123662841161125921). **[expert-opinion]**

Posts read for this pass:

| Date (UTC) | Account | What it contributes | Tag |
|---|---|---|---|
| 2026-12-02 | [@investingidiocy](https://x.com/investingidiocy/status/2128140846235353482) | Points back at the true-backtesting protocol as the remedy for unpublished trial counts. | expert-opinion |
| 2026-11-29 | [@investingidiocy](https://x.com/investingidiocy/status/2127115896212930757) | "Using ATR is a massive retail trader flag." Realized volatility should be a standard deviation. 237 likes. CODMS uses standard deviation, not ATR. | expert-opinion |
| 2026-12-03 | [@SystematicPeter](https://x.com/SystematicPeter/status/2128513092070121539) | Describes a dual-momentum smart-beta book that rotates among a few ETFs once a month on absolute and relative momentum. This is the practitioner form that matches the evidence. He sells a backtester; treat the track record as commercial simulation. | firsthand-sim, promo |
| 2026-12-01 | [@SystematicPeter](https://x.com/SystematicPeter/status/2127786806817267898) | A Nasdaq rotational book was in cash for December; vol targeting had already cut exposure to about one third by mid-November. Illustrates the mechanism, not a parameter to copy. | firsthand-sim, promo |
| 2026-11-18 | [@SystematicPeter](https://x.com/SystematicPeter/status/2123075759510331714) | Vol targeting in that rotation cut both the loss and the rebound. Scale-down is a risk trade, not a free Sharpe. | firsthand-sim |
| 2026-11-11 | [@SystematicPeter](https://x.com/SystematicPeter/status/2120539571872305157) | Nasdaq long mean reversion: prior max drawdown about 20%, November about 40%. This is why CODMS does not trade short-horizon reversal. The same week's posts describe fast daily mean reversion struggling while a slower weekly version held up. That sentence is the sense of the timeline, not a quoted status id. | firsthand-sim |
| 2026-12-01 | [@choffstein](https://x.com/choffstein/status/2127777989052248408) | "How many stocks are actually enough?" Conventional 20–30 name books are not enough once the question is terminal-wealth dispersion or tracking error. Quotes Hanauer. A $1,000 account cannot hold hundreds of stocks. The feasible breadth is a small set of ETFs. | expert-opinion |
| 2026-12-01 | [@MebFaber](https://x.com/MebFaber/status/2127796469730292053) | Same diversification point, via Hanauer. Faber's own GTAA work is a monthly 10-month moving average. CODMS keeps 200 sessions as the primary gate and reports a monthly 10-month variant as a comparison, not as a replacement. | expert-opinion |
| 2025-02-28 | [@GaryAntonacci](https://x.com/GaryAntonacci/status/1895508377645777209) | "Data mining is pervasive… fools' gold." He has a commercial interest in dual momentum. The idea used here is the published one: an absolute trend gate plus a relative-strength rank. The canonical GEM book is monthly US / ex-US / bonds. CODMS is sector-relative, not a copy of GEM. | expert-opinion, promo |
| 2026-11-05 | [@alphaarchitect](https://x.com/alphaarchitect/status/2118336305742381174) | Wes Gray: academics renamed practitioner "relative strength" to "momentum," and the word now confuses time-series trend with cross-sectional rank. CODMS states both legs separately. | expert-opinion |
| 2026-09-28 | [@alphaarchitect](https://x.com/alphaarchitect/status/2104573149459157417) | Points at Muravyev's reproduction of empirical JF/JFE/RFS papers, 2000–2020, with out-of-sample tests (the dossier's figure is roughly a 42% out-of-sample reproduction and a median coefficient ratio near 0.45). Fresh anomalies are not a place to go hunting. | expert-opinion |
| 2026-11-30 | [@macrocephalopod](https://x.com/macrocephalopod/status/2127534230552887713) | One repeated behavior accounts for a disproportionate share of losses. In context, the behavior is trading too much. | expert-opinion |
| 2026-11-16 | [@macrocephalopod](https://x.com/macrocephalopod/status/2122458023105114484) | A 92% drawdown needs +1,250% to recover. Path dependence is why max drawdown is a primary metric, not a footnote. | expert-opinion |
| 2026-11-10 | [@macrocephalopod](https://x.com/macrocephalopod/status/2120083549810237753) | Calling a broad equity or sector loss a "quant quake" is bad analysis. A sector-ETF drawdown in this backtest is a market event unless the matched blend says otherwise. | expert-opinion |
| 2026-07-04 | [@quantseeker](https://x.com/quantseeker/status/2073479695874826328) | Bouchaud and coauthors: short-term trend in small-tick contracts died around 2009, consistent with HFT liquidity rather than a simple crowding story. Education account, not advice. | secondary |
| 2026-08-23 | [@quantseeker](https://x.com/quantseeker/status/2091476688899125493) | Dorion and coauthors: 0DTE returns are largely gamma and tail compensation; remaining alpha vanishes after costs. Out of scope for a long-only equity account. | secondary |
| 2026-09-29 | [@quantseeker](https://x.com/quantseeker/status/2105044934067655044) | The systematic component of returns continues; the residual reverses, and negative residual shocks reverse more. That is the temptation to trade short-horizon reversal. It is rejected as the primary book because of costs and because it is a new result, which is exactly when post-publication decay has not yet been observed. | secondary |

`search_news` over the week of 2026-12-04 returned a 23/5-hours narrative, the early-November equity selloff, a regional-bank technical breakdown, crypto chatter, and an unverified track-record story (a posted strategy with an extreme gain and an extreme drawdown). Those rows are not signals. The algorithm does not read headlines. A 23/5 session, if it is live, is a data-cleaning problem: overnight prints must not be merged into the 16:00 ET close. This backtest uses the daily Yahoo bar, which is the regular session as Yahoo defines it.

## 5. The locked rule

Universe, fixed for the whole sample so the menu does not grow after the fact:

`SPY, XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY`

XLRE (2015) and XLC (2018) are excluded. Cash is BIL's adjusted close from 2007-05-30, and a lagged 3-month T-bill yield (FRED DGS3MO) before that. Signals use adjusted closes. The same day's adjustment factor is applied to the open.

At the close of session t, with prices through t only:

1. **Absolute trend.** Eligible only if close > 200-session simple average, including today.
2. **Absolute momentum.** Eligible only if close[t−21] / close[t−252] − 1 > 0. That is the Jegadeesh-Titman 12-1 measure.
3. **Relative momentum.** Among eligible names, rank by that same 12-1 return.
4. **Hold the top 2,** equal weight, inside an equity budget. If one name qualifies, it gets at most half the account and the rest is cash. If none qualify, the account is 100% cash.
5. **Equity budget** = min(1, 0.16 / σ), where σ is the annualized sample standard deviation of SPY's last 63 simple close-to-close returns. The budget never exceeds 1. It is a scale-down, not leverage. Moreira and Muir (2017) is the citation; Cederburg, O'Doherty, Wang, and Yan (2020) is the reason it is not treated as alpha (their count was 53 wins versus 50 across 103 portfolios). The stored budget changes only if the holding set changes or the proposed budget moves by at least 0.10.
6. **Minimum hold** of 10 sessions against a rank swap. A name that loses the trend gate or whose 12-1 return is no longer positive is sold anyway.
7. **Buffer.** After the minimum hold, a challenger replaces an incumbent only if its 12-1 return exceeds the incumbent's by 2 percentage points. This is the Novy-Marx / Carver idea of a no-trade band, stated in return units so it does not depend on a fitted threshold.
8. **Execution.** The weights chosen at the close of t trade at the open of t+1. From the prior close to that open, the book still earns the gap on the previous weights. Cost is `one_way_turnover × 2 × 0.0002`, with one-way turnover equal to half the L1 distance between target weights. Two basis points a side is the dossier's liquid-ETF figure. Charging both sides when the trade is cash versus an ETF overstates the cost of raising cash, which biases the test against the strategy.
9. **Weights** are long-only and sum to 1. No name exceeds 50%. Gap drift back to the target is not charged when the targets themselves do not change. On ordinary days that omitted turnover is a fraction of a basis point.

The 16% vol target, the 63-session window, the 10-session hold, the 2-point buffer, the 10-point budget band, K=2, and the 50% cap are round risk limits taken from the literature's shape (monthly formation, slow trend, equal weight, scale-down only). They are not a searched optimum. `tests/test_codms.py::test_primary_rules_stay_locked` fails if any of them move.

### Pre-registered comparisons

These are not a menu. The shipped book is `primary`.

| Name | What changes |
|---|---|
| A1 | No vol scale (target set high enough that the budget is always 1) |
| A2 | Buffer set to 0 |
| A3 | Monthly decisions, 210-session trend, 210-session return with no skip. A Faber-style comparison, not a reproduction of a published GTAA index |
| A4 | Placebo: eligibility stays on the true trend and the true positive 12-1 screen; the ranking score is a permutation of that day's momentum values (seed 7) |
| A5 | Same primary rules, but decisions only on the last session of each month, so there is no intra-month risk exit |
| bottom_rank | Among names that pass the same gates, hold the two *lowest* positive 12-1 returns. Carver's inverse test |

### Hypothesis, written before the run

After costs, the primary book's maximum drawdown is shallower than a full-sample equity-weight-matched SPY/T-bill blend, and its Sharpe is not more than 0.20 below that blend.

The 0.20 gap is about one IID standard error of a 0.40 Sharpe over 25 years under Lo's leading term, SE ≈ √((1 + ½ SR²) / T). It is `SHARPE_GAP_TOLERANCE` in the spec module. The full-sample weight uses the average equity weight over the whole test, so it is an evaluation control, not a tradable signal. An expanding-window blend, using only the average weight through the prior day, is reported next to it.

"Shallower" means the drawdown number is greater (a −20% drawdown is shallower than a −40% drawdown). If the joint hypothesis fails, that is the result.

### Kill rules for any later forward test

Taken from the optionstories form of a pre-committed stop, not from this backtest:

- Stop if the forward max drawdown exceeds 1.5× the backtest max drawdown.
- Stop if the 12-month forward return trails SPY by more than 15 percentage points and is negative.
- Stop if implementation shortfall exceeds the gross edge.

Do not loosen these after a bad forward month, and do not tighten them after a good one.

## 6. Accounting and inference

Session return, with r_gap earned by the overnight targets and r_intra earned by the new targets:

```
R = (1 + w_old · r_gap) × (1 − turnover × 2 × 0.0002) × (1 + w_new · r_intra) − 1
```

Cash has no equity gap. Its accrual sits in the open-to-close leg. A bill yield y (decimal) becomes a session return (1+y)^(1/252) − 1, using the yield known as of the prior session.

Sharpe uses the daily excess over that cash series, annualized by √252, with the sample standard deviation (ddof=1). The IID standard error is Lo (2002)'s leading term. The probabilistic Sharpe is Bailey and López de Prado (2012):

```
PSR(SR*) = Φ[ (SR̂ − SR*) √(T−1) / √(1 − γ3 SR̂ + ((γ4 − 1)/4) SR̂²) ]
```

with SR̂ at the daily frequency, γ3 skew, and γ4 Pearson kurtosis (normal = 3). The normal cdf is `math.erf`. The trial count for the shipped spec is N=1, so the deflated-Sharpe threshold is zero: nothing was selected. If a reader treats every reported variant as a search, the file also stores that larger N, and `expected_max_sharpe` applies the Bailey–López de Prado expected-maximum approximation. Those variant Sharpes are not independent, so that N is an upper bound on the search, not a precise deflator.

Uncertainty on the Sharpe *difference* versus the matched blend uses a circular block bootstrap, block length 21 sessions, 800 draws, seed 11. Max drawdown is the worst peak-to-trough on the wealth index, plus the longest underwater run.

A worked check, not a fitted constant: 10 years and an annualized Sharpe of 0.5 has SE √(1.125 / 10) ≈ 0.335. The unit test locks that identity.

## 7. What was rejected, and the competition claim

The claim worth defending is not "this will have the highest backtest Sharpe." A search over daily stock rules on one sample can print a Sharpe near 2 while the expected out-of-sample Sharpe is near 0. The dossier's illustrative MinBTL arithmetic is the right scale: the best of 20 independent noise strategies over about 10 years has an expected maximum Sharpe near 0.6 even when every true Sharpe is zero. Quantopian's 888 live algorithms are the empirical version of the same fact.

CODMS is the book I would still ship if the backtest comes out flat or worse, because each piece was chosen for a reason that does not depend on this sample:

| Rejected alternative | Why it loses the argument |
|---|---|
| Daily RSI, MACD, or a Donchian day-trade | Sullivan-Timmermann-White: technical-rule searches fail a snooping correction. High turnover makes the Chen-Velikov cost result binding. |
| Short-term reversal or residual reversal | Novy-Marx-Velikov: the gross profit does not survive costs. The November 2026 Nasdaq mean-reversion drawdown (about 40% against a prior 20%) is the live illustration. The 2026-09-29 residual-reversal result is too new to be the primary book. |
| ATR stops, optimized stops | Carver (2026-11-29): ATR is a retail flag relative to standard deviation. The dossier cites Longmore on optimized stops as a research error. The risk exit here is the same trend gate that defines eligibility. |
| 0DTE or option overlays | Out of the account constraint (no derivatives). Dorion et al., as summarized by QuantSeeker: residual 0DTE alpha dies after costs. |
| Single-stock books, including "20–30 names" | Hoffstein and Hanauer (2026-12-01): that count is not enough for terminal-wealth dispersion. A $1,000 account cannot hold the hundreds of names a stock momentum book needs. HXZ-type critiques say many anomalies fail once microcaps are neutralized. |
| LLM or time-series-foundation return forecasts | The methods note: memorization, StockBench, and the Alpha Arena result. No headline feature in the signal. |
| A fast crash-to-cash timer | Daniel-Moskowitz crashes are mainly the short leg. Huang et al. and Welch-Goyal say timing rules are weak. The 200-session gate is the pre-registered control. |
| Vol targeting as an alpha | Cederburg et al.: not robust in real time. Used only to scale down, with a 0.10 band so it does not trade every wiggle, and ablated. |
| Reporting the best ablation | Carver's true backtest, and López de Prado on backtesting while researching. The primary spec is frozen. The placebo and the bottom rank are there so a lucky top-rank path has to beat a broken one. |

The code-level defense is the same idea. `momentum` at t uses close[t−21] and close[t−252] only. The moving average uses close[t−199:t] only, and a missing print blanks the windows that touch it instead of poisoning the rest of the series through `cumsum`. The engine sells a broken trend inside the minimum hold. Weights cannot exceed 1 or go short. A unit test multiplies the last 10 sessions by 3 and requires the earlier targets to be identical. Costs are charged on the open rebalance, and a test shows they reduce wealth on a path that trades.

## 8. How to run it

From the repository root:

```
python3 -m pytest tests/test_codms.py
python3 -m algorithms.codms.run_backtest
```

The backtest writes `algorithms/codms/results/summary.json`. Raw prices stay in `algorithms/codms/cache/` and are gitignored. Yahoo's chart endpoint is the primary pull. Stooq is a fallback and is labeled as a price series, not a certified total return. If both cash sources fail, cash returns are zero and the summary says so; that understates the value of the defensive periods.

Known limits, independent of the result:

- Sector SPDRs that survived are a mild survivorship screen. This is not a stock-level study.
- Yahoo adjusted history can be revised. The cache is a snapshot for this run.
- The IID Sharpe standard error ignores serial correlation. The block bootstrap is the partial correction, and only for the difference versus the matched blend.
- Power is low. A pass of the joint hypothesis is not a license to size the account up. A failure is not a license to go search for a better K.

## 9. Frozen-run results

The rules above were committed before this run. One data bug was fixed after a first execution and before these numbers were accepted: FRED's file uses the column `observation_date`, so the reader dropped every bill yield and cash earned zero from 1998 until BIL listed in 2007. That is a failure to implement the cash rule, not a change to `PRIMARY`. The parser now keeps that column, carries the last yield onto sessions FRED skips, and has a unit test. The figures below are the corrected run. Cache files are local Yahoo and FRED snapshots and are not in git. `algorithms/codms/results/summary.json` is the machine-readable copy.

Sample: prices from 1998-12-22, first primary session 1999-12-23, last session 2026-12-04. 6,778 decision sessions, 26.9 years. Source: Yahoo chart adjusted closes, with the adjustment factor applied to the open. Cash is BIL from 2007-05-30 and lagged DGS3MO before that. Costs are on.

### Primary book against the benchmarks

| Book | CAGR | Volatility | Sharpe | Sharpe SE | Max drawdown | Longest underwater | Ending wealth | Equity weight | One-way turnover / year |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Primary CODMS | 5.8% | 14.8% | 0.33 | 0.20 | −35.9% | 1,369 sessions (5.4 years) | 4.51× | 82.1% | 9.6 |
| SPY | 8.1% | 19.3% | 0.40 | 0.20 | −55.2% | 1,656 sessions (6.6 years) | 8.08× | 100% | — |
| Full-sample matched SPY/cash | 7.2% | 15.8% | 0.40 | 0.20 | −47.2% | 1,512 sessions (6.0 years) | 6.55× | 82.1% | — |
| Expanding matched SPY/cash | 6.7% | 14.5% | 0.39 | 0.20 | −44.1% | 1,528 sessions | 5.72× | prior average | — |

The joint hypothesis **passes on its own point-estimate rule**. The drawdown is shallower (−35.9% versus −47.2% for the matched blend, and versus −55.2% for SPY). The Sharpe gap versus the matched blend is 0.07, inside the 0.20 tolerance.

That pass is a weak result, and it should be read that way.

- A constant mix of SPY and cash has the **same excess Sharpe as SPY**. Excess mean and excess volatility both scale by the weight. The identical 0.40 Sharpes are that identity, not a bug. The Sharpe leg of the test is the comparison with SPY. The drawdown leg is the part a constant mix can change.
- The block bootstrap of the Sharpe difference (strategy minus matched blend, 21-session blocks, 800 draws) has a 5th–95th percentile range of **−0.33 to +0.20**, with a mean of −0.07. The range includes zero and also includes gaps worse than the 0.20 tolerance. The point estimate clears a pre-set bar. It does not show that the Sharpe is reliably close to the benchmark.
- The probabilistic Sharpe that the true daily Sharpe exceeds zero is 0.95, with skew −0.55 and kurtosis 6.1. The IID standard error is 0.20. A 0.33 Sharpe over 27 years is about 1.6 standard errors from zero. Positive, and not precisely measured. N for the shipped spec is 1.
- Ending wealth is 4.51× versus 8.08× for SPY and 6.55× for the matched blend. The book made less money. Average equity weight was 82%, so part of the gap to SPY is simply cash. The gap to the matched blend is the part that is not explained by average cash.
- Cost drag is about 0.39% a year (average daily cost 1.53 bps × 252). Turnover is not the whole story. The larger give-up is the path: which sectors were held, and when the book was in cash during a rising market.

Forward kill levels implied by this path, not refit: stop if the forward max drawdown exceeds 1.5 × 35.9% = **53.9%**. The other two stops are unchanged (trail SPY by more than 15 percentage points over 12 months and be negative; or let implementation shortfall exceed the gross edge).

### Ablations, reported and not promoted

| Variant | CAGR | Sharpe | Max drawdown | Equity weight | Turnover / year |
|---|---:|---:|---:|---:|---:|
| A1, no vol scale | 5.2% | 0.28 | −46.1% | 88.8% | 10.8 |
| A2, no buffer | 6.0% | 0.34 | −37.0% | 82.1% | 12.1 |
| A3, monthly 10-month | 7.2% | 0.39 | −33.0% | 83.7% | 3.6 |
| A4, placebo rank | 4.2% | 0.24 | −36.5% | 82.4% | 25.1 |
| A5, month-end only | 6.7% | 0.37 | −35.3% | 82.4% | 3.2 |
| Bottom rank | 5.4% | 0.34 | −40.3% | 82.4% | 20.5 |

A3 starts on 1999-11-01 because its lookback is 210 sessions, and A5 starts on 2000-01-03 because it waits for the first month-end. The other rows share the primary window.

What these say, without changing the spec:

- Removing the vol scale (A1) made the drawdown worse (−46.1%) and the Sharpe worse (0.28). On this path the scale-down did the job it was given. It would have stayed in the spec if the ablation had gone the other way.
- The 2-point buffer (versus A2) costs a little Sharpe and saves a little drawdown and some turnover. It is a no-trade band, not an edge.
- The placebo rank is worse (Sharpe 0.24, CAGR 4.2%, turnover 25). Random ranking inside the same eligible set is not as good as ranking by 12-1.
- The bottom rank is close on Sharpe (0.34 versus 0.33) with a worse drawdown (−40.3%) and twice the turnover. **Inside the set of names that already pass the trend and the positive-momentum gates, picking the top two is a weak separator.** The economic content of the book is the absolute gate and the cash residual, not a claim of precise cross-sectional skill. That is the result an opponent should press, and it is accepted here.
- A5, the same rules checked only at month-end, beat the daily book on this path (Sharpe 0.37, CAGR 6.7%, drawdown −35.3%, turnover 3.2). A3 was better still. The intra-month risk exit did not earn its keep in this sample. Promoting A5 or A3 after seeing that would be the selection the lock exists to prevent. The daily book remains the primary spec because "daily swing" was defined as a daily check before the run, not because the run crowned it.

The seven Sharpes have a cross-sectional standard deviation of about 0.05. Plugging that into the expected-maximum formula with N=7 produces a haircut of about 0.07. That number is **not** a serious deflator: these seven books hold related positions, so their dispersion understates the penalty a real search over unrelated rules would face. The pre-registered trial count stays N=1. A reader who wants to treat the table as a search should use N=7 and should not use 0.05 as if the trials were independent noise.

### Stress windows named in the dossier

Totals are cumulative inside the window. Drawdowns are measured inside the window, so they can be deeper than the window's total return.

| Window | Strategy total | SPY total | Strategy max DD | SPY max DD | Average equity weight |
|---|---:|---:|---:|---:|---:|
| Dot-com, 2000-03-01 to 2002-10-31 | −29.4% | −33.4% | −33.1% | −47.5% | 60% |
| GFC, 2007-10-01 to 2009-03-31 | −26.1% | −46.0% | −29.8% | −55.2% | 44% |
| Covid, 2020-02-01 to 2020-03-31 | −14.0% | −19.4% | −19.3% | −33.7% | 60% |
| Calendar 2022 | +13.1% | −18.2% | −13.4% | −24.5% | 66% |
| 2026 through 2026-12-04 | +22.5% | +7.6% | −13.3% | −11.5% | 99% |

The cash overlay did its visible work in the GFC, when equity weight fell to about 44% and the book lost 26% instead of 46%. In the dot-com window the help was small: −29% versus −33%, with equity weight still near 60%. The covid month was too fast for a 200-session gate; the book still lost 14%. Calendar 2022 and 2026-to-date are favorable to the sector book and carry a noticeable share of the full-sample gap versus a worse alternative. In 2026 the book was about 99% invested. Its intra-year drawdown (−13.3%) was slightly worse than SPY's (−11.5%), and it finished well ahead. That does not conflict with the Ken French UMD crash of 2026: UMD is long-short, and this book does not hold the short leg. The slow gate did not flee that episode. A fast panic rule was not added after seeing this.

### Verdict

CODMS is a drawdown-control hypothesis that, on this Yahoo path, cut the worst loss relative to a fair SPY/cash blend and gave up return and a statistically noisy amount of Sharpe to do it. It did not beat the matched blend on wealth. The rank inside the eligible set is weak. The monthly cousins look better and stay cousins. The result is consistent with H3's own failure modes: one or two crises do a lot of the drawdown work, and the Sharpe difference is inside noise. It is not a reason to trade the account, and it is not a reason to go search for a higher Sharpe.
