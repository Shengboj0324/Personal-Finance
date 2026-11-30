# Evaluation Standards for Investment-Strategy Hypotheses (Methodology Only)

Research date: 2026-11-29. Scope: how to judge whether a backtested or paper-traded strategy hypothesis deserves more work, is inconclusive, or is falsified. No implementation, no buy/sell advice.

How to read this file:
- **Cited Findings** are published results or official figures, each with a link. Items tagged **[verified 2026-11-29]** were checked against live search or fetch results this session. Untagged items are standard findings from the peer-reviewed literature, cited by DOI or SSRN link but not re-fetched this session. Check the exact numbers against the original before quoting them.
- **Inferences** are my synthesis or arithmetic. Every worked number is labeled **ILLUSTRATIVE**.

---

## Q1. How should data be split and validated in time-series strategy research (chronological splits, walk-forward, purged/embargoed CV, CPCV, overlapping labels, HAC errors)?

### Takeaway
Use chronological splits with an untouched final test period. Use walk-forward or purged/embargoed (combinatorial) cross-validation inside the development window. Correct standard errors for overlapping labels with HAC/Newey-West. Standard shuffled k-fold CV leaks future information when labels overlap in time, and so do test sets that get reused.

### Cited Findings
- López de Prado's *Advances in Financial Machine Learning* (Wiley, 2018) argues that standard k-fold CV fails in finance for two reasons: observations are not IID, and labels built from forward windows overlap, so training rows carry information about test rows. His remedies are **purging** and an **embargo**. Purging removes training observations whose label horizon overlaps any test label. The embargo drops a buffer of observations right after each test fold, because serial correlation can carry information backward ([Wiley book page](https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086); ch. 7 "Cross-Validation in Finance", ch. 12 "Backtesting through Cross-Validation").
- **Combinatorial Purged CV (CPCV)** (same book, ch. 12): split T observations into N groups and use every combination of k groups as the test set. That gives C(N,k) train/test splits, which recombine into φ = (k/N)·C(N,k) full out-of-sample backtest paths. The result is a *distribution* of out-of-sample Sharpe ratios rather than a single walk-forward path. López de Prado also notes that walk-forward tests only one historical path, which is easy to overfit, and uses less data early on ([Wiley](https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086)).
- López de Prado also argues that "backtesting while researching" turns the backtest into a selection tool rather than a test. He lists it among the main reasons ML funds fail ([López de Prado, "The 10 Reasons Most Machine Learning Funds Fail," JPM 2018, SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3104816)).
- The Newey-West (1987) estimator gives positive semi-definite, heteroskedasticity- and autocorrelation-consistent (HAC) covariance matrices ([Newey & West 1987, Econometrica](https://doi.org/10.2307/1913610)). Newey-West (1994) proposed automatic, data-driven lag selection ([Newey & West 1994, REStud](https://doi.org/10.2307/2297912)).
- Arnott, Harvey and Markowitz's backtesting protocol calls for these steps: specify the out-of-sample design before testing, avoid repeatedly "peeking" at holdout data, and treat cross-validation choices as part of the multiple-testing burden ([Arnott, Harvey & Markowitz 2019, "A Backtesting Protocol in the Era of Machine Learning," SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3275654)).

### Inferences
- A practical three-tier layout:
  1. A **development** window, where you explore and use CPCV or purged walk-forward for model selection.
  2. A **validation** window, used a handful of times for go/no-go on a pre-specified short list.
  3. An **untouched test** window, run once, with the result recorded whatever it is.

  Once the test window is looked at and the strategy is revised, it becomes development data. It must be relabeled as such in the research log.
- With overlapping labels (for example, 20-day forward returns sampled daily), the effective number of independent observations is roughly T/h, not T. **ILLUSTRATIVE:** 10 years of daily data (about 2,520 rows) with h = 20 has about 126 non-overlapping observations. Naive t-statistics from 2,520 rows can be inflated by roughly √20 ≈ 4.5×. Use Newey-West with at least h−1 lags, or subsample non-overlapping points.
- A reasonable embargo is at least the label horizon h. López de Prado's examples use a small fraction of T (around 1%); treat that as a starting point, not a rule.
- With CPCV, report the median and lower quantiles of the out-of-sample Sharpe distribution across paths, not the best path.

### Gaps
- I did not re-fetch the book chapters this session. The CPCV path formula and the purging/embargo descriptions come from the published text as I know it, so check equation numbering against your copy.
- There is no consensus rule for the embargo length or the HAC lag count; the choice depends on the data.

---

## Q2. Which biases most often invalidate backtests (look-ahead, leakage, survivorship, selection, data-snooping)?

### Takeaway
Most spurious backtests fail through information that would not have been available at decision time (look-ahead or leakage), through universes built from today's survivors, or through searching many variants and reporting the best. Each of these biases inflates results in a predictable direction: upward.

### Cited Findings
- **Survivorship bias:** Brown, Goetzmann, Ibbotson and Ross show that survivorship alone can create the appearance of performance persistence when none exists ([Brown et al. 1992, RFS](https://doi.org/10.1093/rfs/5.4.553)).
- **Delisting bias:** Shumway shows that CRSP delisting returns are often missing, which biases returns upward for stocks that delist for performance reasons ([Shumway 1997, JF](https://doi.org/10.1111/j.1540-6261.1997.tb03818.x)).
- **Data-snooping in technical rules:** Sullivan, Timmermann and White apply White's Reality Check to about 8,000 technical trading rules on the DJIA. After adjusting for the full universe of rules searched, the best rule's in-sample superiority largely does not carry over to later out-of-sample periods ([Sullivan, Timmermann & White 1999, JF](https://doi.org/10.1111/0022-1082.00163)).
- **Data-snooping in portfolio formation:** Lo and MacKinlay show that sorting portfolios on characteristics that earlier research found to correlate with returns can produce large, spurious rejections of asset-pricing models ([Lo & MacKinlay 1990, RFS](https://doi.org/10.1093/rfs/3.3.431)).
- **Out-of-sample failure of in-sample predictors:** Welch and Goyal find that many published equity-premium predictors perform poorly out of sample, often worse than the historical mean ([Welch & Goyal 2008, RFS](https://doi.org/10.1093/rfs/hhm014)).
- **Post-publication decay:** McLean and Pontiff find that anomaly returns are about 26% lower out of sample (pre-publication) and about 58% lower post-publication. They read this as a mix of statistical bias and arbitrage by informed traders ([McLean & Pontiff 2016, JF](https://doi.org/10.1111/jofi.12365)).

### Inferences
Checklist of common look-ahead and leakage channels for a personal project:
- Fundamentals stamped with fiscal-period dates instead of filing or availability dates.
- Restated data (use point-in-time vintages).
- Index membership taken from today's constituents.
- Same-bar signal and fill (signal computed on the close and filled at that same close).
- Normalizing or z-scoring with full-sample means and volatilities.
- Hyperparameters tuned on the full sample.
- Corporate-action adjustments that use future split or dividend information inconsistently.
- Timezone or calendar misalignment across data sources.

Selection bias also covers *researcher* choices: start date, universe, rebalance day and holding period. Each one silently adds a "trial" to the multiple-testing count (see Q3).

### Gaps
- I found no recent, authoritative, quantified estimate of how large survivorship or point-in-time bias is for free or retail-grade data vendors. Their size has to be estimated case by case.

---

## Q3. How should multiple testing and backtest overfitting be controlled (PBO, Deflated Sharpe, MinBTL, t>3, haircut Sharpe, Reality Check/SPA/Romano-Wolf, FDR), and what is the counterpoint?

### Takeaway
A backtest Sharpe ratio means little unless you know how many configurations were tried. Deflate it for the number of trials and for non-normality, estimate the probability of backtest overfitting, and apply family-wise or FDR control. The published replication literature (Chen-Zimmermann, Jensen-Kelly-Pedersen) suggests that *peer-reviewed* anomalies replicate better than feared. That does not rescue an individual's unlogged search over many variants.

### Cited Findings
- **Probability of Backtest Overfitting (PBO):** Bailey, Borwein, López de Prado and Zhu propose Combinatorially Symmetric Cross-Validation (CSCV). It partitions the matrix of trial returns into S blocks and forms all C(S, S/2) in-sample/out-of-sample combinations. For each one, it checks where the in-sample-best configuration ranks out of sample. PBO is the share of combinations in which that configuration ranks below the out-of-sample median ([Bailey et al., "The Probability of Backtest Overfitting," J. Computational Finance 2017; SSRN 2326253](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253)).
- **Minimum Backtest Length (MinBTL):** The same authors show that as the number of independent trials N grows, the expected maximum in-sample Sharpe ratio grows even when the true Sharpe is zero. The backtest length needed to avoid selecting a false strategy therefore rises with N. Their bound is approximately MinBTL ≲ 2·ln(N)/E[max SR]². A widely cited worked example: with about 5 years of data, trying more than about 45 independent configurations almost guarantees finding one with an in-sample annualized SR of about 1 whose expected out-of-sample SR is 0 ([Bailey, Borwein, López de Prado & Zhu, "Pseudo-Mathematics and Financial Charlatanism," Notices of the AMS 2014; SSRN 2308659](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2308659); [author PDF](https://carmamaths.org/jon/backtest.pdf); 45-configuration/5-year example as summarized by [CXO Advisory](https://www.cxoadvisory.com/big-ideas/insidiousness-of-overfitting-investment-strategies-via-iterative-backtests) and the [authors' tools note](https://www.davidhbailey.com/dhbpapers/overfit-tools-at.pdf)) **[verified 2026-11-29: 45/5-year claim via secondary summaries; full formula not re-read]**.
- **Probabilistic and Deflated Sharpe Ratio (PSR/DSR):**
  - PSR(SR*) = Φ( (SR̂ − SR*)·√(T−1) / √(1 − γ₃·SR̂ + ((γ₄−1)/4)·SR̂²) ). Here γ₃ is skewness, γ₄ is kurtosis, and the Sharpe ratio is measured at the sampling frequency.
  - DSR sets SR* to the expected maximum Sharpe among N trials: SR₀ ≈ √V[SR_n] · ((1−γ)·Φ⁻¹(1−1/N) + γ·Φ⁻¹(1−1/(N·e))), where γ ≈ 0.5772 (the Euler-Mascheroni constant) and V[SR_n] is the variance of Sharpe ratios across trials.
  - Sources: [Bailey & López de Prado, "The Deflated Sharpe Ratio," JPM 2014; SSRN 2460551](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551); PSR and the Minimum Track Record Length come from [Bailey & López de Prado, "The Sharpe Ratio Efficient Frontier," J. Risk 2012; SSRN 1821643](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1821643).
- **t > 3 hurdle:** Harvey, Liu and Zhu catalog 316 published factors. They argue that, given the scale of multiple testing, a newly proposed factor should clear a t-statistic of about 3.0 rather than 2.0 ([Harvey, Liu & Zhu 2016, RFS "...and the Cross-Section of Expected Returns"](https://doi.org/10.1093/rfs/hhv059); [SSRN 2249314](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2249314)).
- **Haircut Sharpe:** Harvey and Liu convert a Sharpe ratio to a p-value, adjust it for multiple testing (Bonferroni, Holm, BHY), and convert back. The haircut is **nonlinear**: very high Sharpe ratios are cut modestly, while marginal ones are cut heavily, often by far more than the "50% haircut" rule of thumb ([Harvey & Liu, "Backtesting," JPM 2015; SSRN 2345489](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2345489)).
- **White's Reality Check:** a bootstrap test (using the stationary bootstrap) of whether the *best* of many models beats a benchmark, accounting for the whole search ([White 2000, Econometrica](https://doi.org/10.1111/1468-0262.00152)).
- **Hansen's SPA:** Hansen's Superior Predictive Ability test studentizes the statistics and down-weights poor and irrelevant alternatives. It is less conservative and more powerful than the Reality Check when the search includes many bad models ([Hansen 2005, JBES](https://doi.org/10.1198/073500105000000063)).
- **Romano-Wolf stepdown:** a stepwise bootstrap method that controls the family-wise error rate. It identifies *which* strategies beat the benchmark, not just whether the best one does ([Romano & Wolf 2005, Econometrica](https://doi.org/10.1111/j.1468-0262.2005.00615.x)).
- **False discovery rate:** Benjamini-Hochberg controls the expected proportion of false discoveries under independence or positive dependence ([Benjamini & Hochberg 1995, JRSS-B](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x)). Benjamini-Yekutieli extends this to arbitrary dependence ([Benjamini & Yekutieli 2001, Ann. Stat.](https://doi.org/10.1214/aos/1013699998)). Barras, Scaillet and Wermers apply FDR to mutual funds and find that very few funds show genuine positive alpha after costs ([Barras, Scaillet & Wermers 2010, JF](https://doi.org/10.1111/j.1540-6261.2009.01527.x)).
- **Counterpoint (Jensen-Kelly-Pedersen):** A Bayesian model that accounts for multiple testing and publication bias, applied to 153 factors across 93 countries, finds that most factors replicate. They report a replication rate of about 82% versus about 35% in Hou-Xue-Zhang (2020). The factors cluster into 13 themes, and the result holds across the size distribution ([Jensen, Kelly & Pedersen 2023, JF](https://doi.org/10.1111/jofi.13249); [NBER w28432](https://www.nber.org/papers/w28432)) **[verified 2026-11-29 via search summaries]**. The contrasting pessimistic study: [Hou, Xue & Zhang 2020, RFS "Replicating Anomalies"](https://doi.org/10.1093/rfs/hhy131).
- **Counterpoint (Chen-Zimmermann):** Their review of publication bias in cross-sectional predictability estimates that empirical-Bayes shrinkage removes only about 10–15% of in-sample mean returns, and that the false discovery rate among published predictors is below 10%. An earlier 2018 version estimated about 12% shrinkage and an FDR of about 1.5% ([Chen & Zimmermann, "Publication Bias in Asset Pricing Research," arXiv 2209.13623](https://arxiv.org/abs/2209.13623v3); [2018 FEDS working paper](https://www.federalreserve.gov/econres/feds/files/2018033pap.pdf); open data at [openassetpricing.com](https://www.openassetpricing.com/)) **[verified 2026-11-29 via search summaries; figures differ by vintage]**. Chen also argues that published data are only weakly informative about the "right" t-hurdle ([Chen, arXiv 2204.10275](https://arxiv.org/pdf/2204.10275v2)).

### Inferences
- The two camps answer different questions. JKP and Chen-Zimmermann ask whether *published, peer-reviewed, mostly simple* anomalies were real in sample. A personal project asks whether *my* best variant, picked from an unlogged search, will work in my future, net of my costs. The second question is much closer to the MinBTL/DSR setting, so the optimistic replication results should not loosen a personal hurdle. McLean-Pontiff decay (Q2) also applies even to real effects.
- **ILLUSTRATIVE expected-max-Sharpe arithmetic.** Suppose N = 20 independent trials, each with true SR = 0, and an annualized-SR standard error of about 0.32 (10 years of data; see Q4).
  - Φ⁻¹(1 − 1/20) = Φ⁻¹(0.95) ≈ 1.645.
  - Φ⁻¹(1 − 1/(20e)) = Φ⁻¹(0.9816) ≈ 2.09.
  - E[max] ≈ 0.32 × (0.4228 × 1.645 + 0.5772 × 2.09) ≈ 0.32 × 1.90 ≈ **0.61**.

  So a best-of-20 Sharpe of about 0.6 over 10 years is roughly what pure noise delivers.
- Count trials honestly. Correlated variants count as fewer than N independent trials, but more than one. López de Prado suggests clustering trials to estimate the effective N.
- A PBO above about 0.5 means the selection process does no better than chance. A low PBO is necessary but not sufficient.

### Gaps
- I did not re-read the full MinBTL derivation this session, so the formula above is the commonly quoted approximation and bound.
- There is no settled method for estimating the "effective number of trials" when variants are highly correlated; methods differ.

---

## Q4. How do nonstationarity, robustness, block bootstrap, and statistical power limit what a backtest can show, and how many years are needed to separate a Sharpe of 0.3–0.5 from zero?

### Takeaway
Under IID assumptions, telling an annualized Sharpe ratio of 0.3–0.5 apart from zero at conventional significance takes roughly **17–45 years** of data, and about **35–90 years** for 80% power. Sampling more often (daily instead of monthly) does not shorten this, because the binding constraint is calendar time. Most personal backtests therefore cannot *confirm* a modest edge. They can mainly *falsify* big claims and screen for fragility.

### Cited Findings
- Lo derives the sampling distribution of the Sharpe ratio. Under IID returns, the asymptotic standard error is SE(SR̂) ≈ √((1 + SR²/2)/T), with SR and T at the same frequency. With serial correlation, annualizing a monthly Sharpe ratio by √12 is wrong; for hedge funds, the annual Sharpe ratio can be overstated by as much as about 65% ([Lo 2002, "The Statistics of Sharpe Ratios," FAJ 58(4)](https://doi.org/10.2469/faj.v58.n4.2453)).
- Ledoit and Wolf propose a studentized circular block bootstrap test for comparing two strategies' Sharpe ratios that is robust to fat tails and time-series dependence ([Ledoit & Wolf 2008, J. Empirical Finance](https://doi.org/10.1016/j.jempfin.2008.03.002)).
- **Block bootstrap:** the moving block bootstrap ([Künsch 1989, Ann. Stat.](https://doi.org/10.1214/aos/1176347265)), the stationary bootstrap with random block lengths ([Politis & Romano 1994, JASA](https://doi.org/10.1080/01621459.1994.10476870)), and automatic block-length selection ([Politis & White 2004, Econometric Reviews](https://doi.org/10.1081/ETC-120028836)).
- **Structural breaks:** Bai and Perron give tests and estimators for multiple structural breaks at unknown dates in linear models ([Bai & Perron 1998, Econometrica](https://doi.org/10.2307/2998540)).
- **Nonstationarity in practice:** published predictors fail out of sample ([Welch & Goyal 2008](https://doi.org/10.1093/rfs/hhm014)), and anomaly returns decay after publication ([McLean & Pontiff 2016](https://doi.org/10.1111/jofi.12365)).

### Inferences

**ILLUSTRATIVE power arithmetic** (annualized SR, T in years, IID normal approximation SE = √((1 + SR²/2)/T)). The required years are T = z²·(1 + SR²/2)/SR².

| True SR | T for t = 1.96 (α = 5%, 2-sided, 50% power) | T for 80% power (z = 1.96 + 0.84 = 2.80) | T for t = 3.0 (HLZ hurdle, 50% power) |
|---|---|---|---|
| 0.3 | 3.8416 × 1.045 / 0.09 ≈ **44.6 yrs** | 7.84 × 1.045 / 0.09 ≈ **91 yrs** | 9 × 1.045 / 0.09 ≈ **104.5 yrs** |
| 0.4 | 3.8416 × 1.08 / 0.16 ≈ **25.9 yrs** | 7.84 × 1.08 / 0.16 ≈ **53 yrs** | 9 × 1.08 / 0.16 ≈ **60.8 yrs** |
| 0.5 | 3.8416 × 1.125 / 0.25 ≈ **17.3 yrs** | 7.84 × 1.125 / 0.25 ≈ **35 yrs** | 9 × 1.125 / 0.25 ≈ **40.5 yrs** |

- **ILLUSTRATIVE confidence interval:** with 10 years of data and an observed SR of 0.5, SE ≈ √(1.125/10) ≈ 0.335. The 95% CI is about 0.5 ± 0.66, or **[−0.16, 1.16]**, which is consistent with zero.
- **ILLUSTRATIVE confidence interval:** with 5 years of data and an observed SR of 1.0, SE ≈ √(1.5/5) ≈ 0.55. The 95% CI is about **[−0.07, 2.07]**.
- Non-normality (negative skew, fat tails) and positive autocorrelation widen these intervals further, so the IID figures are a *best case*.
- Comparing two strategies, or a strategy against a benchmark, is harder still. The relevant standard error is on the *difference*, so it depends on tracking error and on the correlation between the two strategies.
- **Robustness tests suited to small projects:**
  - **Parameter-sensitivity surfaces:** performance should degrade smoothly near the chosen parameters, not sit on an isolated peak.
  - **Leave-one-out:** drop the top 1, 5 and 10 contributing securities, and drop each calendar year or regime in turn.
  - **Subperiod sign consistency.**
  - **Block-bootstrapped confidence intervals** for Sharpe and max drawdown, with block length of at least the autocorrelation horizon and holding period.
  - **Placebo tests:** randomized signals, signals lagged one extra period, or shuffled cross-sectional assignments.
- A result that depends on one security, one year (for example 2020 or 2022), or one parameter value should be classified as inconclusive at best.

### Gaps
- Lo's non-IID GMM standard-error formula is not reproduced here; see the paper for the exact autocorrelation adjustment.
- There is no single accepted block-length rule for Sharpe-ratio bootstraps; Politis-White automatic selection is one option.

---

## Q5. How should benchmarks and factor attribution be chosen, and how should alpha and beta be separated?

### Takeaway
Pick the benchmark *before* testing, based on what the strategy actually holds: a market ETF or index, an equal-weight index, 60/40, or T-bills for absolute-return claims. Then regress the strategy's excess returns on standard factor models. Apparent "alpha" is often beta, size, value, momentum, or profitability/investment exposure, and the alpha estimate itself carries wide uncertainty.

### Cited Findings
- **Factor models:**
  - Fama-French three-factor model (market, SMB, HML) ([Fama & French 1993, JFE](https://doi.org/10.1016/0304-405X(93)90023-5)).
  - Carhart momentum factor ([Carhart 1997, JF](https://doi.org/10.1111/j.1540-6261.1997.tb03808.x)).
  - Fama-French five-factor model, adding RMW and CMA ([Fama & French 2015, JFE](https://doi.org/10.1016/j.jfineco.2014.10.010)).
  - Hou-Xue-Zhang q-factor model (market, size, investment, ROE) ([Hou, Xue & Zhang 2015, RFS](https://doi.org/10.1093/rfs/hhu068)).
  - Free factor return series are available from the [Kenneth French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), and global factor data from [jkpfactors.com](https://jkpfactors.com) (per [JKP 2023](https://doi.org/10.1111/jofi.13249)).
- **Mutual fund evidence:** after controlling for factors and costs, very few mutual funds show genuine positive alpha once false discoveries are accounted for ([Barras, Scaillet & Wermers 2010](https://doi.org/10.1111/j.1540-6261.2009.01527.x)).

### Inferences
Benchmark mapping:
- **Long-only large-cap equity:** cap-weighted market ETF or index, plus an equal-weight version to separate out a size or rebalancing tilt.
- **Small-cap or microcap tilt:** a small-cap index.
- **Multi-asset:** a 60/40 portfolio with matched rebalancing.
- **Market-timing or cash-heavy strategies:** both T-bills and a volatility-matched blend of market and T-bills. A strategy that is in cash half the time should be compared with a half-equity, half-bill portfolio, not with 100% equity.

Attribution steps:
1. Regress excess returns on CAPM, FF3 + momentum, FF5 + momentum, and q-factors.
2. Report alpha with HAC t-statistics, the factor loadings, and R².
3. Treat "alpha that disappears under FF5 + momentum" as known-factor exposure, not a new edge.

Expect wide intervals. **ILLUSTRATIVE:** a strategy with 10% tracking error and 2% true alpha has an information ratio of 0.2. It would take about (1.96/0.2)² ≈ 96 years to reach t = 1.96. That is why point estimates of alpha from 5–15 years are mostly uninformative.

Also report time-varying beta (rolling or regime-conditioned). Market-timing strategies can show positive alpha in a static regression simply because their beta changed.

### Gaps
- Factor data from academic libraries are gross of costs and use academic portfolio construction, so they are not directly investable benchmarks.
- I did not verify current update schedules for the French or JKP libraries.

---

## Q6. How do research simulation, paper trading, and live execution differ, and what fill assumptions are typical?

### Takeaway
A backtest tests the *idea*, paper trading tests the *pipeline* (data timing, order logic, operational errors), and only live trading tests *execution quality*. Paper-trading fills are generally optimistic, so treat them as an upper bound on live results.

### Cited Findings
- Price improvement differs substantially across brokers for identical simultaneous orders (see Q7). Fill quality is broker-specific, so a generic simulator cannot know a given broker's real fills ([Schwarz, Barber, Huang, Jorion & Odean, JF 2025](https://ideas.repec.org/a/bla/jfinan/v80y2025i5p2507-2541.html)) **[verified 2026-11-29]**.
- In a companion paper using the same 85,000 real trades, the commonly used TAQ-based method for identifying retail trades detects only about 35% of them and mis-signs about 28% of those it detects. Inferences about "retail" order flow from public data are therefore noisy ([Barber, Huang, Jorion, Odean & Schwarz, "A (Sub)penny For Your Thoughts," JF 2024; SSRN 4202874](https://papers.ssrn.com/abstract=4202874)) **[verified 2026-11-29 via search summary]**.

### Inferences
Typical paper-trading simplifications to assume until documentation says otherwise:
- Market orders fill at the displayed quote or last price, with no market impact and no queue position.
- Limit orders are assumed filled when the price touches the limit. Reality: queue priority means touches often do not fill, and fills that do happen are adversely selected.
- No partial fills, no rejects or halts, no borrow constraints for shorts.
- No latency between signal and order.
- No odd-lot or fractional-share routing differences.

Conservative fill conventions for research:
- **Signal timing:** compute the signal on bar t and fill at the open, or at a VWAP proxy, of bar t+1.
- **Market orders:** charge at least half the quoted spread per side, plus a cost buffer.
- **Limit orders:** require the price to trade *through* the limit, not just touch it, and haircut the fill rate.
- **Missed trades:** model unfilled orders as missed trades, and measure the performance of the trades you would have missed (adverse selection).
- **Delayed data:** free or delayed quotes, often 15 minutes late, make intraday signals unreliable. Daily-bar strategies are less sensitive but still need the t+1 convention.

A "paper → small live" stage measures **implementation shortfall** per trade: decision price minus actual fill, plus fees. This is the only way to calibrate a cost model to one's own broker.

### Gaps
- I did not verify any specific broker's current paper-trading fill rules this session (for example, whether a given platform simulates partial fills, slippage, or queue position). Check that platform's own documentation.

---

## Q7. What are realistic trading costs today (spreads, slippage, impact, ADV limits, PFOF and price improvement, regulatory fees)?

### Takeaway
For small orders in liquid large caps, explicit costs are tiny and spreads are a few basis points, so cost mostly bites through **turnover**. For small caps and microcaps, spreads of tens of basis points and square-root market impact can erase paper alpha. Regulatory fees are negligible per trade but should still be modeled correctly, including the 2026 changes.

### Cited Findings
**Spreads**
- An October 2023 research brief on Nasdaq Nordic stocks found quoted spreads of about 9.1 bps for large stocks versus 84.3 bps for small stocks in January 2022, more than a 9× gap that persists as spreads fall ([Swedish House of Finance research brief](https://www.hhs.se/globalassets/swedish-house-of-finance/data-center/research-brief---the-retail-investment-boom-and-the-cost-of-trading-small-stocks-1-1.pdf)) **[verified 2026-11-29 via search snippet; Nordic market, not US]**.
- A Nasdaq economic-research piece puts average large-cap spreads at around 6 bps. It says the spread needed to attract quotes in smaller stocks is at least about 15 bps ([Nasdaq, "Comparing AAPLs to Oranges"](https://www.nasdaq.com/articles/comparing-aapls-to-oranges)) **[snippet only; undated in result]**. Another Nasdaq piece puts the spread cost of trading the whole S&P 500 at just over 4.5 bps ([Nasdaq](https://www.nasdaq.com/articles/sampling-sp-500-minimize-spreads)) **[snippet only; fetch timed out]**.
- State Street reports spread costs relative to the NBBO midpoint of about 0.04 bps for SPY, 0.13 bps for IVV and 0.11 bps for VOO ([SSGA](https://www.ssga.com/us/en/etfs/insights/spy-liquidity-flexibility-to-navigate-any-market)) **[issuer source; snippet]**.
- SEC staff found that US stocks under $1B market cap had substantially wider quoted and effective spreads, and much lower volume, than $1–5B stocks (2013 data) ([SEC staff, "Small Cap Liquidity"](https://www.sec.gov/files/marketstructure/research/small_cap_liquidity.pdf)).

**Market impact**
- Metaorder impact scales approximately with the **square root** of size relative to daily volume: I ≈ Y·σ_daily·√(Q/V), with Y of order 1. Tóth et al. explain this through a locally vanishing, V-shaped latent liquidity profile ([Tóth et al. 2011, Phys. Rev. X; arXiv 1105.1694](https://www.arxiv.org/pdf/1105.1694)) **[verified 2026-11-29]**.
- Zarinelli et al. find the square root fits over only about two orders of magnitude of size and propose a logarithmic form ([arXiv 1412.2152](https://arxiv.org/pdf/1412.2152)) **[verified 2026-11-29]**.
- A survey of empirical evidence, theory and practice is [Bouchaud et al., arXiv 2205.07385](https://arxiv.org/pdf/2205.07385) **[verified 2026-11-29]**.

**Costs versus anomalies**
- Novy-Marx and Velikov find that transaction costs eliminate many high-turnover anomalies, while lower-turnover ones tend to survive. Cost-mitigation methods (buy/hold spreads, for example) help substantially ([Novy-Marx & Velikov 2016, RFS](https://doi.org/10.1093/rfs/hhv063)).
- Frazzini, Israel and Moskowitz, using a large institution's live trade data, estimate actual costs well below many academic estimates, and argue that size, value and momentum survive costs at substantial scale ([Frazzini, Israel & Moskowitz, "Trading Costs," SSRN 3229719](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3229719)). Institutional algorithmic execution is not the same as retail execution.

**PFOF and price improvement**
- Schwarz, Barber, Huang, Jorion and Odean placed about 85,000 simultaneous market orders across six accounts at five brokers over about six months. They found economically large dispersion in execution prices for identical trades. Average price improvement ranged from about 3 to 8 cents per share, and costs excluding commissions ranged from −0.07% to −0.46% of trade value. The dispersion came from wholesalers giving different brokers different prices, and **PFOF variation did not explain it**. In their sample, TD Ameritrade had the best prices, followed by Fidelity, E*Trade and Robinhood, with the two Interactive Brokers platforms last. The average retail trade is about $8,000, and each basis point of execution difference is worth about $2.8B per year across these brokers ([JF 2025, 80(5):2507–2541](https://ideas.repec.org/a/bla/jfinan/v80y2025i5p2507-2541.html); [SSRN 4189239](https://papers.ssrn.com/abstract=4189239); [WashU Olin summary](https://olin.washu.edu/about/news-and-media/news/2022/10/study-finds-astonishing-differences-in-brokers-pricing-of-stock-trades.php)) **[verified 2026-11-29]**. The data come from 2021–2022 and the broker landscape has changed since (for example, TD Ameritrade's integration into Schwab).

**Regulatory fees (sales only)**
- **SEC Section 31 fee:** set to **$20.60 per million dollars** of covered sales effective **April 4, 2026**. It was **$0.00 per million** through April 3, 2026, after the FY2025 mid-year adjustment ([SEC Fee Rate Advisory 2026-2](https://www.sec.gov/rules-regulations/fee-rate-advisories/2026-2); [Release 34-104909](https://www.sec.gov/files/rules/other/2026/34-104909.pdf); [FINRA Information Notice 3/17/26](https://www.finra.org/rules-guidance/notices/information-notice-20260317)) **[verified 2026-11-29]**.
- **FINRA Trading Activity Fee (covered equity sales):** **$0.000195 per share, max $9.79 per trade for 2026**, up from $0.000166 and $8.30 in 2024–2025. The original schedule ran to $0.000249 and $12.50 by 2029 ([FINRA fee adjustment schedule, SR-FINRA-2024-019](https://www.finra.org/rules-guidance/rule-filings/sr-finra-2024-019/fee-adjustment-schedule)) **[verified 2026-11-29]**.
  - FINRA filed **SR-FINRA-2026-021** to **pause TAF assessment for transactions October 1 – December 31, 2026**. It was labeled a notice of filing and immediate effectiveness, apparently published at 91 FR 60435 ([FINRA filing page](https://www.finra.org/rules-guidance/rule-filings/sr-finra-2026-021)).
  - **SR-FINRA-2026-020** would hold fees at 2026 rates from January 1, 2027 through December 31, 2028 ([SR-FINRA-2026-020](https://www.finra.org/rules-guidance/rule-filings/sr-finra-2026-020)) **[verified 2026-11-29 via search summary; effectiveness status not confirmed]**.
  - Brokers may pass these fees through with their own rounding.

### Inferences

**ILLUSTRATIVE regulatory fees** on a $10,000 sale of 100 shares (April 4 – September 30, 2026 rates):
- Section 31: $10,000 × 20.60/1,000,000 = **$0.206**, about 0.21 bps.
- TAF: 100 × $0.000195 = **$0.0195** (pass-through often rounded to $0.02).
- Total is about 0.2 bps on the sell side only. This is negligible next to spreads but should still appear in the cost model.

**ILLUSTRATIVE square-root impact:**
- **Large cap:** $10,000 order, $1B ADV, 1.5% daily volatility, Y = 1. Q/V = 1e-5, √ ≈ 0.0032, impact ≈ 0.015 × 0.0032 ≈ **0.5 bps**. Spread dominates.
- **Microcap:** $10,000 order, $200,000 ADV, 4% daily volatility. Q/V = 0.05, √ ≈ 0.224, impact ≈ 0.04 × 0.224 ≈ **90 bps**, before the spread. Rule of thumb: keep order size well under about 1% of ADV, and test capacity by scaling notional.

**ILLUSTRATIVE turnover drag:** a strategy with 100% one-way monthly turnover (1,200% per year) and an all-in cost of 5 bps per side pays 2 × 12 × 5 bps = **120 bps per year**. At 25 bps per side (small caps) the drag is **600 bps per year**. Compare this with the backtest's gross excess return before anything else.

**Fractional and odd-lot orders:** execution of fractional or odd-lot orders may route differently, for example internalized or batched at intervals. Simulate fills at the NBBO minus a cushion, not at the midpoint, unless your own fills show otherwise.

**Execution-quality data:** amended SEC Rule 605 execution-quality reports, once available for a broker or market center, give a way to calibrate effective spreads and price improvement. The adoption and compliance timeline is not verified here.

### Gaps
- I found **no clean, current (2025–2026) US source** giving quoted or effective spreads in bps by market-cap bucket (S&P 500 vs Russell 2000 constituents). The figures above are a Nordic study, undated Nasdaq snippets, and 2013 SEC data. Treat "a few bps for mega/large caps; tens of bps for small/microcaps" as a directional inference, not a measured current figure.
- I did not verify the status and effects of the 2024 SEC Regulation NMS amendments (tick sizes, access fees, round-lot definitions) or the Rule 605 compliance dates this session.
- I could not confirm whether SR-FINRA-2026-020 (fee freeze for 2027–28) is effective.

---

## Q8. Which performance metrics should be reported, and why can't win rate or any single ratio establish quality?

### Takeaway
Report a *panel* of metrics, net of costs and relative to a pre-chosen benchmark, each with uncertainty bands. Every single ratio can be gamed or misread. Win rate means nothing without the payoff ratio, and Sharpe assumes away skew, fat tails and autocorrelation.

### Cited Findings
- **Sharpe ratio:**
  - It needs autocorrelation-aware annualization ([Lo 2002](https://doi.org/10.2469/faj.v58.n4.2453)).
  - Its significance must account for skew, kurtosis and the number of trials ([Bailey & López de Prado 2014, DSR](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551)).
  - Goetzmann, Ingersoll, Spiegel and Welch show that Sharpe and similar measures can be manipulated by option-like strategies, such as selling tail risk, and propose a manipulation-proof performance measure ([Goetzmann et al. 2007, RFS](https://doi.org/10.1093/rfs/hhm025)).
- **Smoothed returns:** serial correlation from illiquid or smoothed returns artificially lowers measured volatility and raises Sharpe ([Getmansky, Lo & Makarov 2004, JFE](https://doi.org/10.1016/j.jfineco.2004.04.001)).
- **Downside-risk measures:** Sortino-style ratios use downside deviation below a minimum acceptable return ([Sortino & van der Meer 1991, JPM](https://doi.org/10.3905/jpm.1991.409343)).

### Inferences
Recommended panel (all net of modeled costs):
- **Returns:** CAGR and arithmetic mean; excess return versus the benchmark and versus T-bills.
- **Risk:** volatility; downside deviation; Sortino ratio; maximum drawdown and **max drawdown duration** (time to recover); Calmar ratio (CAGR divided by max drawdown).
- **Risk-adjusted:** Sharpe, with Lo-adjusted annualization, PSR and DSR; information ratio versus the benchmark.
- **Exposure:** beta and factor loadings (Q5).
- **Trading:** annual turnover; cost drag in bps; capacity estimate.
- **Concentration:** HHI of weights, HHI = Σwᵢ², with effective N = 1/HHI; share of P&L from the top 5 names.
- **Return shape:** skewness and kurtosis; hit rate and average win / average loss.

Why single metrics mislead:
- **Win rate:** expectancy per trade = p·W̄ − (1−p)·L̄.
  - **ILLUSTRATIVE:** a 70% win rate with W̄ = 1 and L̄ = 3 gives 0.7 − 0.9 = **−0.2** per unit, a losing strategy.
  - **ILLUSTRATIVE:** a 35% win rate with W̄ = 3 and L̄ = 1 gives 1.05 − 0.65 = **+0.40**.
  - High-win-rate strategies are often short-volatility or short-tail payoffs whose rare losses are not in the sample.
- **Max drawdown:** it is a single path statistic. It is highly sample-dependent and grows with sample length, so compare it across bootstrapped paths.
- **Calmar:** it divides by that single extreme, so it inherits the same instability.
- **Sharpe:** it penalizes upside volatility and ignores negative skew.
- **Information ratio:** its meaning depends entirely on the benchmark choice.
- **Practical rule:** a hypothesis is not supported unless the excess return over the right benchmark is positive with an uncertainty band, survives costs, is not explained by known factors, and is not concentrated in a few names or periods.

### Gaps
- There is no consensus on a single "best" composite metric. The panel approach is a practitioner convention, not a published standard.

---

## Q9. What pre-registration and research-log practices guard against the garden of forking paths?

### Takeaway
Write down the hypothesis, data, universe, period splits, metrics, benchmark, cost model, and pass/fail thresholds *before* running tests. Log every trial, including failures. That record is what makes deflated statistics such as DSR, PBO and multiple-testing haircuts computable and honest.

### Cited Findings
- Gelman and Loken argue that the "garden of forking paths" (data-dependent analysis choices) yields misleading p-values even without conscious fishing, because the analysis could have gone differently with different data ([Gelman & Loken 2013](http://www.stat.columbia.edu/~gelman/research/unpublished/p_hacking.pdf)).
- Simmons, Nelson and Simonsohn show that undisclosed flexibility in data collection and analysis can push false-positive rates far above the nominal 5% ([Simmons, Nelson & Simonsohn 2011, Psych. Science](https://doi.org/10.1177/0956797611417632)).
- Nosek et al. describe pre-registration as separating hypothesis-generating (exploratory) from hypothesis-testing (confirmatory) research ([Nosek et al. 2018, PNAS](https://doi.org/10.1073/pnas.1708274114)).
- Arnott, Harvey and Markowitz's protocol for finance covers several areas: economic motivation before data, multiple testing and trial counting, data and sample choice, cross-validation discipline, model dynamics and complexity, and research culture ([SSRN 3275654](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3275654)).
- Harvey-Liu haircuts and Bailey-López de Prado DSR both require the number of trials as an input ([SSRN 2345489](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2345489); [SSRN 2460551](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551)).

### Inferences
Minimal personal pre-registration template, committed to git *before* the test run so the timestamp proves the order:
1. Economic rationale: who is on the other side, and why the effect should persist.
2. Exact signal definition.
3. Universe and point-in-time data sources.
4. Development, validation and test date boundaries.
5. Rebalance and fill conventions.
6. Cost model.
7. Benchmark(s) and factor model(s).
8. Primary metric and threshold. For example: net DSR > 0.95 on the test window, *and* FF5 + momentum alpha with HAC t > 2, *and* PBO < 0.3.
9. Robustness checks.
10. A stop rule.

Research log fields: trial ID, timestamp, git commit hash, parameter set, data window, metrics, and whether the holdout was touched. The trial count N and the variance of trial Sharpe ratios feed DSR.

Separate exploratory notebooks from a confirmatory script that runs once on the test window.

**Decision rubric** (synthesis of Q1–Q9):
- **Supports further investigation.** Typically paper trading, then a tiny live test to measure costs. All of these hold:
  - A positive net excess return that survives conservative costs, preferably at 2× the modeled cost.
  - DSR or haircut Sharpe still meaningfully above 0 given the logged N.
  - PBO well below 0.5.
  - The out-of-sample or CPCV distribution is mostly positive.
  - Alpha is not fully explained by FF5 + momentum or the q-factors.
  - Results are stable across parameter neighborhoods, subperiods and leave-top-names-out tests.
  - There is a plausible economic mechanism.
- **Inconclusive** (the most common honest outcome, given Q4 power limits):
  - Positive point estimates, but confidence intervals include zero.
  - The result clears t = 2 but not trial-adjusted hurdles.
  - Results depend on one regime or a few names.
  - Too few years to have power. For SR of about 0.3–0.5, essentially any backtest under 17–45 years.
- **Falsifies** (for the stated hypothesis and data):
  - The pre-registered test-window metric falls below threshold or turns negative net of costs.
  - Performance vanishes with a one-bar execution lag or realistic costs.
  - PBO ≥ 0.5.
  - Alpha is fully absorbed by known factors (the effect is then real but not new).
  - Performance collapses when a single parameter is perturbed.
  - Placebo or shuffled signals perform comparably.
  - Live implementation shortfall exceeds the gross edge.

### Gaps
- I found no finance-specific pre-registration registry or standard comparable to clinical trials or OSF use in psychology. Practice relies on protocols such as Arnott-Harvey-Markowitz and on self-maintained logs.
- The numeric thresholds in the rubric (DSR > 0.95, PBO < 0.3, 2× costs) are **my proposals, not published standards**. Adjust them, and pre-register the chosen values.
