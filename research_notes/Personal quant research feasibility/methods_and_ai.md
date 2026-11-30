# Statistical, ML and AI Methods for Financial Prediction, Ranking, Portfolio Research and Document Analysis: Evidence vs Simple Baselines

Research date: 2026-11-29. Scope: methods survey plus local-compute feasibility. No buy/sell advice.

Evidence labels used throughout:
- **[PUB]** = peer-reviewed journal or conference finding
- **[WP]** = working paper / preprint; findings are author-reported and not yet peer reviewed
- **[MEDIA]** = press / secondary report
- **[INF]** = my inference from the cited material
- **[NRV]** = source cited from prior knowledge, canonical link given, but not re-fetched in this session; verify exact numbers before quoting

Quick reference table (each row is detailed in the sections below; contents are [INF] syntheses of the cited findings):

| Method family | Actual task | Typical target | Inputs | Data needs | Compute | Interpretability | Uncertainty handling | Evidence vs simple baseline |
|---|---|---|---|---|---|---|---|---|
| OLS / ridge / lasso / ENet / PCA / PLS | Return prediction (time-series: equity premium; cross-section: monthly stock returns) | Next-month excess return | Valuation ratios, rates, firm characteristics | Decades of monthly data; point-in-time characteristics | Trivial (laptop, seconds) | High | Standard errors, bootstrap; usually ignored in practice | Equity-premium: mostly fails OOS vs historical mean; cross-section: regularized linear is a strong baseline |
| ARIMA | Price/return level forecasting | Next return / price | Own lags | Short series | Trivial | High | Forecast intervals (Gaussian) | Rarely beats random walk for returns |
| GARCH / HAR-RV | Volatility estimation | Conditional variance / realized variance | Squared returns, intraday RV | Daily or intraday data | Trivial | High | Distributional forecasts | Strong: volatility is persistent and forecastable; GARCH(1,1) and HAR are hard to beat |
| Trees / GBM (LightGBM, XGBoost) | Cross-sectional ranking | Next-period return or rank | Firm characteristics, technicals | Panel, 10k+ rows/month ideal | Laptop CPU, minutes | Medium (SHAP) | Quantile objectives; rarely calibrated | Beat linear in GKX-style panels; gains concentrated in small/illiquid stocks |
| Learning-to-rank | Cross-sectional ranking | Rank / top-decile membership | Same as GBM | Panel | Laptop | Medium | Little | Author-reported gains; limited independent replication |
| Clustering / HMM / Markov switching | Regime detection, risk grouping | Latent state | Returns, vol, macro | Long history (few regimes observed) | Trivial | Medium | Posterior state probabilities | Weak OOS evidence; prone to look-ahead via smoothed probabilities |
| Bayesian / shrinkage / Black-Litterman | Portfolio construction | Weights / covariance | Returns, views | Moderate | Trivial | High | Explicit priors/posteriors | Shrinkage covariance robustly helps; mean-variance with estimated means often fails vs 1/N |
| Conformal prediction | Uncertainty quantification wrapper | Prediction intervals | Any model's residuals | Calibration set | Trivial | High | Coverage guarantee only under exchangeability | Adaptive variants needed under drift |
| LSTM / transformers | Return / direction prediction | Next-day sign or return | Price/volume sequences | Large | GPU helpful | Low | Usually none | Early gains decayed; simple linear often matches transformers on TS benchmarks |
| TS foundation models (Chronos, TimesFM, Moirai, Lag-Llama, Kronos) | Zero-shot price/return/vol forecasting | Next-k values | Univariate history | None (zero-shot) to large (fine-tune) | Small models run locally | Low | Probabilistic outputs (quantiles) | On returns: rarely beat random walk / GBMs; slightly negative OOS R2 reported |
| FinBERT / dictionary sentiment | Text classification, event identification | Sentiment label | News, filings, calls | Labeled text | Laptop (110M params) | Medium | Softmax probs (poorly calibrated) | Beats dictionaries on labeling; return value modest |
| General LLMs (GPT-4 class) | Sentiment, earnings-direction, extraction | Return sign, earnings change | Headlines, statements | Zero-shot | Hosted (or quantized local) | Low (post-hoc rationales) | Unreliable self-reports | Return-prediction claims contaminated by look-ahead/memorization; key paper withdrawn |
| RAG / document QA / XBRL extraction | Document extraction & QA | Numeric facts, answers | 10-K/10-Q, XBRL | Filings | Hosted or local 7–32B | Medium if source-cited | Citations; refusals | High error rates on FinanceBench/FinQA vs humans; deterministic XBRL APIs preferable for numbers |
| RL / LLM agents | Portfolio/trading decisions | P&L | Prices, news, fundamentals | Simulator | Moderate–high | Low | Rare | Short windows, simulation assumptions; most fail to beat buy-and-hold in contamination-free tests |

---

## 1. Linear and regularized models; equity-premium predictability; ML cross-section (GKX), complexity debate, economic restrictions

### Takeaway
Time-series prediction of the aggregate equity premium with classic predictors mostly fails out of sample against the historical mean, and the 2024 Goyal-Welch-Zafirov update reconfirms this. In the cross-section, ML (trees, neural nets) improves monthly stock-return R^2 only to roughly 0.3–0.4%. Those gains shrink by a similar proportion to traditional methods once microcaps, distressed firms and trading costs are excluded. The "virtue of complexity" claim is actively contested: Nagel (2025) argues the gains are an artifact (volatility-timed momentum), and Kelly-Malamud respond that the critiques do not overturn their result.

### Cited Findings
- **Welch & Goyal (2008) [PUB, NRV]**: most popular equity-premium predictors (dividend yield, earnings yield, term spread, etc.) performed poorly both in-sample and out-of-sample and were unstable. Simple historical-mean forecasts were hard to beat. — [Welch & Goyal, RFS 2008](https://doi.org/10.1093/rfs/hhm014)
- **Goyal, Welch & Zafirov (2024) [PUB]**: re-tested 29 variables from 26 post-2008 papers plus the original 17, with data through 2021. More than a third of the newer variables are no longer significant in-sample. About half of the remaining in-sample-significant ones perform poorly OOS, and only a few hold up. RFS 37(11):3490–3557, Oct 2024. — [RePEc/RFS](https://econpapers.repec.org/RePEc:oup:rfinst:v:37:y:2024:i:11:p:3490-3557.); [SFI page](https://sfi.ch/en/publications/a-comprehensive-2022-look-at-the-empirical-performance-of-equity-premium-prediction)
- **Campbell & Thompson (2008) [PUB, NRV]**: imposing economically motivated restrictions (non-negative premium forecasts, theoretically signed coefficients) yields small positive OOS R^2. They argue that even a monthly OOS R^2 around 0.5% can be economically meaningful for a mean-variance investor. — [Campbell & Thompson, RFS 2008](https://doi.org/10.1093/rfs/hhm055)
- **Rapach, Strauss & Zhou (2010) [PUB, NRV]**: equal-weight combinations of individual predictive-regression forecasts produce consistent, small positive OOS R^2 gains vs the historical mean. Combination works as shrinkage. — [RFS 2010](https://doi.org/10.1093/rfs/hhp063)
- **Gu, Kelly & Xiu (2020) [PUB]**: comparative study of linear, penalized linear (ENet), PCR/PLS, GLM, random forests, GBRT and neural nets for measuring stock risk premia. Trees and neural nets perform best, and the gains come from capturing nonlinear predictor interactions that other methods miss. RFS 33(5):2223–2273. — [NBER w25398](https://nber.org/papers/w25398); [RePEc](https://econpapers.repec.org/RePEc:oup:rfinst:v:33:y:2020:i:5:p:2223-2273.)
  - Commonly cited figures, not re-verified this session (the PDF could not be text-extracted) [NRV]: monthly pooled OOS R^2 of about 0.40% for the best neural net (NN3). OLS with all ~900 predictors has negative R^2, and OLS-3 (size, B/M, momentum) is about 0.16%. The dominant predictors are price trends (momentum, short-term reversal), liquidity and volatility. Predictability is higher for small stocks than for the largest 1,000. Long-short decile strategies on NN forecasts reach high Sharpe ratios, but they are much higher equal-weighted than value-weighted. — [NBER PDF](https://www.nber.org/papers/w25398.pdf)
  - The 2018 working-paper version claimed portfolio strategies from ML forecasts "earn annualized Sharpe ratios in excess of 2.0" [WP]. — [AEA 2019 conference draft](https://aeaweb.org/conference/2019/preliminary/paper/T25E7rfe)
- **Avramov, Cheng & Metzker (2023) [PUB]**: Management Science 69(5):2587–2619. ML beats traditional methods before restrictions. Excluding microcaps or distressed firms, or accounting for turnover and costs, reduces payoffs for both ML and traditional methods by a similar proportion. Profitability concentrates in hard-to-arbitrage stocks and is "considerably attenuated" when microcaps, distressed stocks or high-volatility episodes are excluded. Deep-learning signals remain profitable in long positions and recent years, with low downside risk. — [SSRN 3450322](https://papers.ssrn.com/abstract=3450322); [INFORMS](https://pubsonline.informs.org/doi/suppl/10.1287/mnsc.2022.4449)
- **Kelly, Malamud & Zhou, "The Virtue of Complexity in Return Prediction" [PUB]**: Journal of Finance 79(1):459–503 (2024). Argues that "complex" models with more parameters than observations, estimated with ridge or ridgeless regression on random Fourier features, deliver better market-timing performance than simple models. — [RePEc](https://econpapers.repec.org/RePEc:bla:jfinan:v:79:y:2024:i:1:p:459-503); [JF PDF via Yale](https://economics.yale.edu/sites/default/files/2024-01/The%20Journal%20of%20Finance%20-%202023%20-%20KELLY%20-%20The%20Virtue%20of%20Complexity%20in%20Return%20Prediction%20%281%29.pdf)
- **Nagel, "Seemingly Virtuous Complexity in Return Prediction" (NBER w34104, Aug 2025) [WP]**: with P >> T (e.g., T = 12 months, P = 12,000 RFF), the ridgeless forecast reduces to a similarity-weighted average of past training returns. In practice this is a volatility-timed momentum strategy. On artificial data with reversals instead of momentum, the method builds the same strategy and performs poorly. Conclusion: the historical success reflects a momentum pattern that happened to work, not learned predictive structure. Buncic is thanked for comments. — [NBER w34104](https://www.nber.org/papers/w34104); [BFI WP 2025-104](https://bfi.uchicago.edu/wp-content/uploads/2025/08/BFI_WP_2025-104.pdf); [NBER conf. PDF](https://conference.nber.org/conf_papers/f221481/f221481.pdf)
- **Kelly & Malamud, "Understanding the Virtue of Complexity" (SSRN 5346842, Jul 2025, rev. Nov 2025) [WP]**: response to the critiques. Argues they "have little bearing" on the KMZ theory or empirics, and distinguishes nominal from effective complexity, implicit regularization and limits to learning. — [SSRN](https://papers.ssrn.com/abstract=5346842); [SFI](https://www.sfi.ch/en/publications/n-25-96-understanding-the-virtue-of-complexity)
- **Factor zoo and decay [PUB, NRV]**: McLean & Pontiff (2016) find anomaly returns are about 26% lower out-of-sample and about 58% lower post-publication. — [JF 2016](https://doi.org/10.1111/jofi.12365). Harvey, Liu & Zhu (2016) argue new factors need t > ~3.0 because of multiple testing. — [RFS 2016](https://doi.org/10.1093/rfs/hhv059). Novy-Marx & Velikov (2016) show transaction costs eliminate most high-turnover anomalies. — [RFS 2016](https://doi.org/10.1093/rfs/hhv063). Jensen, Kelly & Pedersen (2023) find most factors replicate in a Bayesian framework. — [JF 2023](https://doi.org/10.1111/jofi.13249). Open-source replication data: [Chen & Zimmermann Open Source Asset Pricing](https://www.openassetpricing.com/).
- **Shrinkage in the cross-section [PUB, NRV]**: Kozak, Nagel & Santosh (2020) show strong L2 shrinkage of SDF coefficients on many characteristics, or their PCs, performs well OOS, while sparse characteristic-based models do poorly. — [JFE 2020](https://doi.org/10.1016/j.jfineco.2019.06.008). Kelly, Pruitt & Su IPCA (2019) model a few latent factors with characteristic-driven loadings. — [JFE 2019](https://doi.org/10.1016/j.jfineco.2019.05.001)

### Inferences
- [INF] For a personal researcher, ridge/ENet/PLS on point-in-time characteristics is the correct baseline. It is cheap, interpretable and close to ML performance once microcaps and costs are handled. Any GBM or neural-net gain must be shown on a universe the person can actually trade, net of costs.
- [INF] Monthly R^2 of 0.3–0.4% means individual-stock forecasts are mostly noise. Value comes only from breadth (many bets) and careful portfolio construction, and survives only where trading is cheap relative to the signal.
- [INF] The complexity debate is unresolved as of Nov 2026. Treat high-dimensional RFF market timing as unproven for practical use.

### Gaps
- I could not locate a Buncic critique paper by title via search. Buncic appears only in the acknowledgments of KMZ and Nagel. If the user has a specific Buncic paper in mind (possibly titled "Simplified..."), it needs manual lookup.
- Exact GKX table values (R^2 by model, Sharpe by weighting) were not re-verified from the full text in this session.

---

## 2. Time-series and volatility models (ARIMA, GARCH, HAR-RV): why volatility is more predictable than returns

### Takeaway
Return levels and signs are close to unpredictable at daily horizons, and ARIMA rarely beats a random walk. Volatility is strongly persistent (clustering), so GARCH(1,1) and HAR-RV deliver large, robust forecast gains, especially when evaluated against realized volatility rather than noisy squared returns. Volatility forecasting is the most reliable "prediction" task available to a personal researcher. Its economic use is in risk sizing, not alpha.

### Cited Findings
- **Andersen & Bollerslev (1998), "Answering the Skeptics" [PUB, NRV]**: GARCH forecasts look weak (low R^2) when evaluated against daily squared returns, because squared returns are a very noisy volatility proxy. Against intraday realized volatility, GARCH forecasts explain a large share of variation. — [IER 1998](https://doi.org/10.2307/2527343)
- **Andersen, Bollerslev, Diebold & Labys (2003) [PUB, NRV]**: simple long-memory models fit directly to realized volatility outperform GARCH-type models on daily returns for volatility forecasting. — [Econometrica 2003](https://doi.org/10.1111/1468-0262.00418)
- **Corsi (2009) HAR-RV [PUB, NRV]**: a regression of future RV on daily, weekly and monthly averages of past RV captures long memory with OLS. It is a standard benchmark that is very hard to beat. — [J. Financial Econometrics 2009](https://doi.org/10.1093/jjfinec/nbp001)
- **Hansen & Lunde (2005) [PUB, NRV]**: comparing 330 ARCH-type models, they found no evidence that GARCH(1,1) is beaten for exchange rates. For IBM stock returns GARCH(1,1) is inferior to models with a leverage effect. — [J. Applied Econometrics 2005](https://doi.org/10.1002/jae.800)
- **Patton (2011) [PUB, NRV]**: only certain loss functions (MSE, QLIKE) give consistent volatility-forecast rankings when the true variance is replaced by a noisy proxy. — [J. Econometrics 2011](https://doi.org/10.1016/j.jeconom.2010.03.034)
- **Volatility-managed portfolios [PUB, NRV]**: Moreira & Muir (2017) report higher Sharpe ratios from scaling factor exposure by inverse past variance. — [JF 2017](https://doi.org/10.1111/jofi.12513). Cederburg, O'Doherty, Wang & Yan (2020) find these gains are not robust in implementable out-of-sample tests across 103 strategies. — [JFE 2020](https://doi.org/10.1016/j.jfineco.2020.04.015)
- TSFMs on volatility: Marconi (2025) [WP] reports TSFMs (Tiny Time Mixers, Chronos) beat naive baselines in some tasks, including EUR/USD volatility, but specialized models matched or beat them in two of three tasks. — [arXiv 2507.07296](https://arxiv.org/abs/2507.07296v1)

### Inferences
- [INF] Use HAR-RV or GARCH(1,1)/GJR-GARCH as the volatility baseline. Any ML or TSFM volatility model should be judged with QLIKE/MSE against realized variance and must beat HAR.
- [INF] Why volatility is predictable and returns are not: volatility is a second moment with strong persistence, and a forecastable volatility is not directly arbitraged away. A forecastable mean return would be traded away by arbitrageurs. This is standard theory; the empirical support is the sources above.

### Gaps
- No single source in this session gave a clean side-by-side R^2 comparison of return forecasts vs RV forecasts on the same data. The contrast (under 1% for monthly returns vs substantial for RV) is drawn across papers.

---

## 3. Classification, regression, cross-sectional ranking, learning-to-rank, tree ensembles/GBMs; IC and rank-IC evaluation

### Takeaway
For panels of stock characteristics, gradient-boosted trees (LightGBM/XGBoost) are the practical default ML model. They are fast on a laptop CPU, handle missing values and nonlinear interactions, and in GKX-style studies match or beat neural nets. Evaluation should be rank-based (Spearman rank IC per date, IC t-stat, decile spreads net of costs), not price-level accuracy. Learning-to-rank gains are mostly author-reported.

### Cited Findings
- GKX (2020) [PUB]: trees and neural nets were the best performers, with gains from nonlinear interactions. — [NBER w25398](https://nber.org/papers/w25398)
- **Grinsztajn, Oyallon & Varoquaux (2022) [PUB, NeurIPS Datasets track, NRV]**: on medium-sized tabular data (~10k samples), tree-based models still outperform deep learning, partly because NNs are not robust to uninformative features. — [arXiv 2207.08815](https://arxiv.org/abs/2207.08815)
- **LightGBM (Ke et al., 2017) [PUB, NRV]**: histogram-based GBDT with gradient-based sampling and feature bundling, designed for speed and memory efficiency. — [NeurIPS 2017](https://papers.nips.cc/paper/6907-lightgbm-a-highly-efficient-gradient-boosting-decision-tree)
- **TSFM vs GBM on returns [WP]**: Rahimikia, Ni & Wang (arXiv 2511.18578, v1 Nov 2025, v2 Nov 2026) find off-the-shelf Chronos/TimesFM are weak at zero-shot daily excess-return forecasting and trail tree ensembles (CatBoost, LightGBM). Reported examples: Chronos-large with 512-day context has OOS R^2 of about -1.37%, and TimesFM-500M about -2.80%. — [arXiv 2511.18578](https://arxiv.org/abs/2511.18578); [HTML v1](https://arxiv.org/html/2511.18578v1)
- **Learning-to-rank [WP/PUB, NRV]**: Poh, Lim, Zohren & Roberts (2021) apply RankNet/LambdaMART/ListNet to cross-sectional momentum and report large Sharpe improvements over traditional ranking heuristics (author-reported). — [arXiv 2012.07149](https://arxiv.org/abs/2012.07149). LambdaMART background: [Burges 2010, Microsoft Research](https://www.microsoft.com/en-us/research/publication/from-ranknet-to-lambdarank-to-lambdamart-an-overview/)
- **Open-source benchmark infrastructure [NRV]**: Microsoft Qlib provides LightGBM, MLP, LSTM, Transformer and other baselines on Alpha158/Alpha360 features with IC/rank-IC reporting, on Chinese A-shares by default. — [Qlib GitHub](https://github.com/microsoft/qlib)
- **Market differences [PUB, NRV]**: Leippold, Wang & Zhou (2022) find ML return predictability in China is stronger and driven more by small stocks and retail trading; liquidity features matter. — [JFE 2022](https://doi.org/10.1016/j.jfineco.2021.08.017)
- **Image/CNN approach [PUB, NRV]**: Jiang, Kelly & Xiu (2023), "(Re-)Imag(in)ing Price Trends", train CNNs on price-chart images and report predictive power for short-horizon returns beyond standard trend signals (author-reported in a published paper). — [JF 2023](https://doi.org/10.1111/jofi.13268)

### Inferences
- [INF] Evaluation protocol: walk-forward (expanding or rolling) training, purged/embargoed CV for overlapping labels, per-date cross-sectional rank IC with Newey-West t-stats, decile or quintile long-short and long-only returns, turnover, and costs. Report results separately for size buckets (e.g., excluding below the NYSE 20th percentile) because of Avramov et al.
- [INF] By the "fundamental law" heuristic (IR ≈ IC × √breadth), a monthly rank IC of 0.02–0.05 is typical of usable equity signals. Small ICs need many independent bets, which favors broad universes over concentrated personal portfolios.
- [INF] Classification of return sign (up/down) discards magnitude information and typically yields ~50–53% accuracy. Accuracy alone is not evidence of economic value.

### Gaps
- No independent replication of learning-to-rank gains on US equities net of costs was found in this session.
- Specific Qlib benchmark IC numbers were not fetched.

---

## 4. Clustering, dimensionality reduction, regime detection (HMMs, Markov switching): evidence and look-ahead pitfalls

### Takeaway
PCA and latent-factor models are well established for risk modeling and covariance estimation. Regime models (Hamilton Markov switching, HMMs) describe history well, but their out-of-sample allocation value is fragile. The most common pitfall is using smoothed state probabilities, which condition on the full sample including future data, instead of filtered real-time probabilities. Retrospectively fitted regimes also flatter backtests because parameters are estimated on the whole sample.

### Cited Findings
- **Hamilton (1989) [PUB, NRV]**: Markov-switching model of GNP growth, with the filter (real-time) and smoother (full-sample) inference. — [Econometrica 1989](https://doi.org/10.2307/1912559)
- **Ang & Bekaert (2002) [PUB, NRV]**: international asset allocation with regime shifts. Regime-switching gains are modest when a risk-free asset is available and larger for constrained portfolios. — [RFS 2002](https://doi.org/10.1093/rfs/15.4.1137)
- **Hierarchical Risk Parity (López de Prado 2016) [PUB, NRV]**: clustering-based allocation that avoids matrix inversion. Author-reported Monte Carlo shows lower OOS variance than CLA mean-variance. Independent evidence vs 1/N or shrinkage minimum-variance is mixed. — [JPM 2016](https://doi.org/10.3905/jpm.2016.42.4.059)
- IPCA latent factors, characteristic-driven [PUB]: [Kelly, Pruitt & Su, JFE 2019](https://doi.org/10.1016/j.jfineco.2019.05.001)
- KNS 2020: PCs of characteristics plus shrinkage approximate the SDF well [PUB]. — [JFE 2020](https://doi.org/10.1016/j.jfineco.2019.06.008)

### Inferences
- [INF] Look-ahead checklist for regimes: (1) use filtered, not smoothed, probabilities; (2) re-estimate HMM parameters only on data available at each date; (3) do not choose the number of states or labels using the full sample; (4) account for detection lag, since regimes are often identified only after the turning point; (5) clusters fit on full-sample correlations leak future information.
- [INF] Few distinct regimes (e.g., a handful of crises) exist in any history, so regime models are estimated from very few effective observations and overfit easily.

### Gaps
- I did not retrieve a recent large-scale OOS study quantifying HMM-based tactical allocation vs static allocation net of costs.

---

## 5. Bayesian/probabilistic forecasting, shrinkage, Black-Litterman, conformal prediction; portfolio construction

### Takeaway
In portfolio construction, uncertainty in estimated means dominates. Sample mean-variance optimization typically loses to naive 1/N out of sample unless estimation windows are extremely long. Shrinkage (Ledoit-Wolf covariance; Bayesian or BL priors toward equilibrium or equal weights) is the highest-value "statistical" improvement available to a personal portfolio. Conformal prediction gives distribution-free intervals, but its guarantees assume exchangeability, so adaptive variants are needed in drifting markets.

### Cited Findings
- **DeMiguel, Garlappi & Uppal (2009) [PUB, NRV]**: none of 14 optimizing models consistently beats 1/N OOS in Sharpe, certainty-equivalent or turnover. Estimation windows of roughly 3,000 months (25 assets) would be needed for sample mean-variance to beat 1/N. — [RFS 2009](https://doi.org/10.1093/rfs/hhm075)
- **Ledoit & Wolf (2004) [PUB, NRV]**: well-conditioned shrinkage estimator for large covariance matrices. — [J. Multivariate Analysis 2004](https://doi.org/10.1016/S0047-259X(03)00096-4)
- **Black & Litterman (1992) [PUB, NRV]**: combine market-equilibrium implied returns with investor views weighted by confidence. This yields stable, intuitive weights instead of extreme mean-variance corners. — [FAJ 1992](https://doi.org/10.2469/faj.v48.n5.28)
- **Conformal prediction [PUB, NRV]**: distribution-free finite-sample coverage under exchangeability. — [Angelopoulos & Bates, arXiv 2107.07511](https://arxiv.org/abs/2107.07511). Adaptive conformal inference (Gibbs & Candès 2021) keeps long-run coverage under distribution shift and was demonstrated on stock-market volatility forecasting. — [NeurIPS 2021, arXiv 2106.00170](https://arxiv.org/abs/2106.00170)

### Inferences
- [INF] For personal portfolio research: shrinkage covariance, risk parity or minimum variance, and BL-style tilts with explicitly low confidence are low-compute, interpretable and better supported by evidence than ML-forecast-driven optimization.
- [INF] Any ML return forecast fed into an optimizer should be shrunk heavily toward zero or the equilibrium. With R^2 ≈ 0.4%, raw forecasts produce extreme, high-turnover weights.

### Gaps
- No recent independent evaluation of conformal prediction intervals on equity returns over multiple regimes was retrieved.

---

## 6. Neural networks, sequence models (LSTM, transformers) and time-series foundation models (Chronos, TimesFM, Moirai, Lag-Llama, Kronos)

### Takeaway
Early deep-learning return-prediction gains (e.g., LSTMs on S&P 500 constituents) decayed after the early 2010s. On general TS benchmarks, simple linear models often match transformers. Generic TSFMs were pretrained mostly on non-financial series. On financial returns they generally fail to beat random-walk or historical-mean baselines and trail GBMs. Finance-native pretraining helps somewhat but does not consistently beat strong benchmarks (2025–2026 preprints). Kronos (a K-line/candlestick foundation model) reports gains, but these are author-reported.

### Cited Findings
- **Fischer & Krauss (2018) [PUB, NRV]**: LSTM on S&P 500 constituents (1992–2015) beat RF, DNN and logistic regression pre-costs. Excess returns largely disappeared after 2010, which the authors attribute to arbitrage. — [EJOR 2018](https://doi.org/10.1016/j.ejor.2017.11.054)
- **Zeng et al. (2023), "Are Transformers Effective for Time Series Forecasting?" [PUB, AAAI, NRV]**: a one-layer linear model (DLinear) outperformed sophisticated transformer forecasters on standard long-horizon benchmarks. One of those benchmarks is exchange rates, where the naive repeat-last-value forecast is very strong. — [arXiv 2205.13504](https://arxiv.org/abs/2205.13504)
- **Chen, Pelger & Zhu (2024) [PUB, NRV]**: a GAN/SDF deep-learning asset-pricing model using no-arbitrage conditions outperforms benchmark models on Sharpe and pricing errors (author-reported in a published paper). — [Management Science 2024](https://doi.org/10.1287/mnsc.2023.4695)
- TSFM model cards and papers (all [PUB/WP], author-reported generic benchmark results, NRV): Chronos (Amazon; T5-based, tokenized values) — [arXiv 2403.07815](https://arxiv.org/abs/2403.07815); TimesFM (Google; decoder-only, ~200M params in v1) — [arXiv 2310.10688](https://arxiv.org/abs/2310.10688); Moirai (Salesforce; universal masked encoder) — [arXiv 2402.02592](https://arxiv.org/abs/2402.02592); Lag-Llama (probabilistic, lag features) — [arXiv 2310.08278](https://arxiv.org/abs/2310.08278); Kronos (foundation model trained on K-line/OHLCV data from many exchanges; author-reported improvements in price-series forecasting and volatility vs TSFMs and baselines) — [arXiv 2508.02739](https://arxiv.org/abs/2508.02739)
- **Rahimikia, Ni & Wang (2025/2026) [WP]**: off-the-shelf TSFMs "generally perform poorly". Finance-native pretraining improves long-window gross portfolio performance. Larger pretraining sets and synthetic augmentation help some specifications. TSFMs "do not consistently beat strong benchmarks". Zero-shot OOS R^2 is slightly negative (Chronos-large about -1.37%, TimesFM-500M about -2.80%) and trails CatBoost/LightGBM. — [arXiv 2511.18578](https://arxiv.org/abs/2511.18578)
- **Noguer i Alonso & Franklin (arXiv 2606.27100, Jun 2026) [WP]**: TimesFM-2.5, Chronos, Chronos-2 and others vs neural baselines and random walk on five US equities. Gains over random walk were small and sparse; TSFMs are "useful priors but not reliable sources of alpha". — [arXiv 2606.27100](https://arxiv.org/pdf/2606.27100); [EconPapers](https://econpapers.repec.org/paper/arxpapers/2606.27100.htm)
- **Marconi (2025) [WP]**: TSFMs beat naive baselines in some tasks (Treasury yield changes, EUR/USD volatility, equity spreads), but specialized models matched or exceeded them in two of three. — [arXiv 2507.07296](https://arxiv.org/abs/2507.07296v1)
- **Kourntidis (Leiden thesis, 2026) [thesis]**: on MSFT, naive and ARIMA were strongest at short horizons. TimesFM was slightly ahead of naive only at 21 days. — [Leiden thesis PDF](https://theses.liacs.nl/pdf/2025-2026-KourntidisDDimitrios.pdf)

### Inferences
- [INF] TSFMs may be worth testing for volatility or volume forecasting, where structure exists. Even there, HAR is the bar.
- [INF] TSFM pretraining corpora may include public financial series overlapping the test period (look-ahead). Use test periods after each model's training-data cutoff.
- [INF] Price-level forecasting metrics (MAE on prices) make any model look good, because prices are persistent. Always evaluate on returns vs a zero/random-walk baseline.

### Gaps
- Kronos: no independent replication found in this session. Its numbers are author-reported.
- Moirai and Lag-Llama finance-specific OOS evaluations were not separately located.

---

## 7. Financial LMs (FinBERT, BloombergGPT, FinGPT) and general LLMs for return prediction; look-ahead bias, memorization and point-in-time models

### Takeaway
LLM-based sentiment from news headlines shows author-reported next-day return predictability, strongest in small stocks and after negative news. The strategy returns decline as LLM adoption rises. The central validity problem is look-ahead bias: LLMs memorize historical prices and macro data before their cutoff, and prompting or masking does not prevent recall. Pre-cutoff backtests of general LLMs therefore cannot separate skill from memory. The headline "LLM beats analysts at financial statement analysis" paper (Kim-Muhn-Nikolaev) was withdrawn after a co-author found data inconsistencies. Point-in-time models (ChronoBERT/ChronoGPT, TimeMachineGPT, NoLBERT) are the methodological fix. ChronoBERT's authors find look-ahead bias in their news-return application to be modest.

### Cited Findings
- **Lopez-Lira & Tang, "Can ChatGPT Forecast Stock Price Movements?" [WP, arXiv 2304.07619, v6 Oct 2025]**:
  - ChatGPT headline scores significantly predict OOS daily returns and subsume traditional sentiment methods. Predictability is stronger in small stocks (below the NYSE 10th size percentile; coefficient more than 4x the rest of the sample) and after negative news.
  - GPT-1, GPT-2 and BERT cannot forecast returns. GPT-4 long-short has the highest Sharpe.
  - The latest version reports that GPT-4 scores capture initial reactions and predict subsequent drift for post-cutoff headlines, and that strategy returns decline as LLM adoption rises.
  - Figures differ across versions (e.g., earlier ">500% cumulative Oct 2021–Dec 2022" vs later "38 bps daily pre-cost"), so cite the version used. — [arXiv abs](https://arxiv.org/abs/2304.07619); [v5 PDF](https://arxiv.org/pdf/2304.07619v5.pdf)
- **Glasserman & Lin (2023) [WP, arXiv 2309.17322]**: GPT-3.5 headline sentiment strategies, original vs anonymized headlines (company identifiers removed). In-sample, anonymized headlines produce higher returns, which implies a negative "distraction effect" from the model's general firm knowledge that outweighs look-ahead bias. The effect is strongest for large firms. Out-of-sample, the difference loses significance, suggesting the in-sample distraction effect comes largely from knowledge of the future. — [arXiv 2309.17322](https://arxiv.org/abs/2309.17322); [Columbia poster](https://datascience.columbia.edu/wp-content/uploads/2024/01/P021_FB_PosterSession_Fall2023.pdf)
- **Sarkar & Vafa, "Lookahead Bias in Pretrained Language Models" [PUB, ICML 2025]**: statistical tests based on events that should be unpredictable given a fixed information set. They find lookahead bias in (a) predicting risk factors from earnings calls and (b) predicting election winners from candidate bios. Prompting-based fixes are limited; their recommended remedy is models trained only on pre-period data. — [ICML 2025](https://icml.cc/virtual/2025/48685); [NBER conf. PDF](https://conference.nber.org/conf_papers/f205530/f205530.pdf)
- **Lopez-Lira, Tang & Zhu, "The Memorization Problem: Can We Trust LLMs' Economic Forecasts?" [WP, arXiv 2504.14765, Apr 2025, v2 Dec 2025; AFA listing]**: GPT-4o recalls some S&P 500 closing values with perfect precision on specific dates, and unemployment rates to within 0.1pp, before its cutoff. There is no recall after the cutoff. Instructions to respect historical boundaries fail, masking fails (the LLM reconstructs entities and dates from minimal context), and memorization extends to embeddings. Pre-cutoff forecasting results are "consistent with both genuine skill and memorization". — [arXiv 2504.14765](https://arxiv.org/abs/2504.14765v2); [SSRN 5217505](https://papers.ssrn.com/abstract=5217505)
- Follow-up detection method [WP]: "Detecting Lookahead Bias in LLM Forecasts" — [arXiv 2512.23847](https://arxiv.org/pdf/2512.23847)
- **Kim, Muhn & Nikolaev, "Financial Statement Analysis with Large Language Models" [WP, WITHDRAWN]**:
  - Claims in v2 (Nov 2024): GPT-4, given anonymized standardized statements and a chain-of-thought prompt, predicted earnings-change direction with about 60.4% accuracy. Median analysts were in the low-to-mid 50s, and a specialized ANN was about 60%.
  - arXiv v3 states the paper was withdrawn by Valeri Nikolaev after a co-author identified "inconsistencies in the data and analyses" while replicating. **Do not rely on its numbers.** — [arXiv 2407.17866 (v3 withdrawal)](https://arxiv.org/abs/2407.17866v3); [v2](https://arxiv.org/abs/2407.17866v2)
- **Point-in-time LLMs**:
  - **ChronoBERT/ChronoGPT** (He, Lv, Manela & Wu; arXiv 2502.21206; AEA 2026 program) [WP]: a model trained per year from 1999 on text available at that time. On GLUE it beats other no-leakage models such as StoriesLM and FinBERT. In a news-based return forecasting test, real-time outputs reach Sharpe ratios comparable to a much larger Llama model; the authors conclude lookahead bias is "modest" in that setting but model- and application-dependent. A comparison model from earlier work was retracted from Hugging Face. Released at huggingface.co/manelalab. — [arXiv 2502.21206](https://arxiv.org/abs/2502.21206v3); [AEA 2026](https://www.aeaweb.org/conference/2026/program/paper/BrRDGQHe)
  - **NoLBERT** (no-lookahead/lookback BERT) [WP] — [arXiv 2509.01110](https://arxiv.org/pdf/2509.01110)
  - **Time Machine GPT** (Drinkall, Rahimikia, Pierrehumbert & Zohren, 2024) [PUB, NAACL Findings, NRV]: a series of point-in-time LLMs. — [arXiv 2404.18543](https://arxiv.org/abs/2404.18543)
  - Chronology understanding [WP]: "Do LLMs Understand Chronology?" — [arXiv 2511.14214](https://arxiv.org/pdf/2511.14214)
- **FinBERT [PUB/WP, NRV]**: Araci (2019) is a BERT fine-tuned on financial text (Financial PhraseBank). — [arXiv 1908.10063](https://arxiv.org/abs/1908.10063). Huang, Wang & Yang (2023) find FinBERT outperforms Loughran-McDonald and other ML algorithms at labeling sentiment in analyst reports and filings, and its sentiment explains returns around releases better (author-reported, published). — [Contemporary Accounting Research 2023](https://doi.org/10.1111/1911-3846.12832). Dictionary baseline: [Loughran & McDonald, JF 2011](https://doi.org/10.1111/j.1540-6261.2010.01625.x)
- **BloombergGPT (Wu et al. 2023) [WP, NRV]**: a 50B-parameter model trained on about 363B financial tokens plus about 345B general tokens. Author-reported outperformance on financial NLP tasks vs similar-size open models. — [arXiv 2303.17564](https://arxiv.org/abs/2303.17564). Later evaluation suggests general GPT-4 matches or beats it on many financial text tasks. — [Li et al., arXiv 2305.05862](https://arxiv.org/abs/2305.05862)
- **FinGPT [WP, NRV]**: open-source, data-centric framework of LoRA-fine-tuned open LLMs for financial tasks (sentiment, etc.). — [arXiv 2306.06031](https://arxiv.org/abs/2306.06031)
- **LLM embeddings for returns [WP, NRV]**: Chen, Kelly & Xiu, "Expected Returns and Large Language Models", report that news-text embeddings from larger LLMs outperform smaller ones and word-count sentiment for return prediction in many markets (author-reported). — [SSRN 4416687](https://papers.ssrn.com/abstract=4416687)

### Inferences
- [INF] Any backtest that uses a general LLM on data before its training cutoff is not credible evidence of predictive skill. Valid designs use only post-cutoff periods (short samples), point-in-time models (ChronoBERT/TimeMachineGPT), or anonymized "economic-logic" inputs, and even anonymization is imperfect per Lopez-Lira-Tang-Zhu.
- [INF] Where LLM sentiment works, the return concentrates in small stocks and short horizons (next day). These are the hardest settings for a retail investor to capture after costs, and the value is decaying as adoption spreads (Lopez-Lira-Tang v6).
- [INF] FinBERT-class models (110M parameters) give most of the labeling benefit at trivial cost. Larger LLMs help more for nuanced classification and extraction than for return prediction per se.

### Gaps
- No independent, cost-adjusted replication of Lopez-Lira-Tang on US large caps after 2024 was found.
- The replacement or corrected version of Kim-Muhn-Nikolaev, if any, was not found.

---

## 8. Retrieval-augmented document analysis, structured extraction from SEC filings/XBRL, source-grounded summarization: measured accuracy and hallucination

### Takeaway
On open-book financial QA over real 10-K/10-Q filings, LLMs with retrieval made frequent errors at the time of the benchmarks. On FinanceBench (Nov 2023), GPT-4-Turbo with a retrieval system answered incorrectly or refused 81% of 150 sampled questions. On FinQA (2021), models were far below human experts on numerical reasoning. Errors concentrate in retrieval (wrong section/period) and multi-step arithmetic. For numeric facts, deterministic XBRL APIs are more reliable than LLM extraction; LLMs add value for locating, classifying and summarizing text with citations.

### Cited Findings
- **FinanceBench (Islam et al., arXiv 2311.11944, Nov 2023) [WP; Patronus AI]**: 10,231 questions on public-company filings; 16 model configurations evaluated on a 150-case sample with 2,400 manually reviewed answers. GPT-4-Turbo with a retrieval system incorrectly answered or refused 81% of questions. Llama 2 was more prone to hallucination, while GPT-4-Turbo was more prone to refusal. A secondary write-up attributes the 81% to the shared-vector-store setup (19% correct, 68% refused) and gives about 50% correct for per-document vector stores [MEDIA/secondary; unverified against full text]. — [arXiv 2311.11944](https://arxiv.org/abs/2311.11944v1); [Patronus PDF](https://patronus.ai/financebench.pdf); [Patronus announcement](https://patronus.ai/announcements/patronus-ai-launches-financebench-the-industrys-first-benchmark-for-llm-performance-on-financial-questions); [The Decoder summary](https://the-decoder.com/language-models-are-a-poor-choice-for-answering-financial-questions-study-says/)
- **FinQA (Chen et al., EMNLP 2021) [PUB, NRV]**: 8,281 QA pairs requiring numerical reasoning over earnings reports (tables plus text). At release, the best model reached about 61% execution accuracy vs about 91% for human experts and about 51% for non-expert crowd workers. — [arXiv 2109.00122](https://arxiv.org/abs/2109.00122)
- **DocFinQA (Reddy et al., 2024) [PUB/WP, NRV]**: a long-context version of FinQA using full filings (~100k+ tokens). Performance drops substantially vs short-context FinQA. — [arXiv 2401.06915](https://arxiv.org/abs/2401.06915)
- **Hallucination in finance [WP, NRV]**: Kang & Liu (2023) document LLM hallucination on financial tasks (e.g., financial term explanations, historical stock-price queries) and test mitigations such as RAG and few-shot prompting. — [arXiv 2311.15548](https://arxiv.org/abs/2311.15548)
- **Deterministic alternative [primary docs, NRV]**: SEC EDGAR APIs (companyfacts, companyconcept, frames) return XBRL-tagged financial data as JSON. — [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)

### Inferences
- [INF] Recommended design: pull numbers from XBRL or deterministic parsers; use LLMs to find, classify and summarize text sections (risk factors, MD&A changes, guidance language) with mandatory verbatim citations and page/section anchors; compute ratios in code, not in the LLM; spot-check against source.
- [INF] Frontier models in 2025–2026 likely score much higher on FinanceBench than the 2023 GPT-4-Turbo baseline. Benchmarks are public, though, so contamination is possible, and per-question audit is still required for anything used in decisions.
- [INF] Refusal is preferable to hallucination. Prompt and evaluate for "cannot find in source" behavior.

### Gaps
- Current (2026) frontier-model scores on FinanceBench/FinQA/DocFinQA were not retrieved in this session.
- No rigorous study of LLM-based XBRL tag extraction accuracy was retrieved.

---

## 9. Reinforcement learning and agent-based approaches (FinRL, FinAgent, TradingAgents, StockBench, InvestorBench, Alpha Arena)

### Takeaway
RL and LLM trading-agent papers mostly report backtests over short windows (often a few months), on a handful of tickers, with simplified execution (no slippage or market impact, close-price fills), and frequently inside the LLM's pretraining period. Contamination-aware benchmarks tell a different story. In StockBench (Mar–Jul 2025 data), most LLM agents failed to beat equal-weight buy-and-hold, and performance degraded as the universe grew from 5 to 30 stocks. In the live Alpha Arena Season 1 (Oct–Nov 2025, crypto perpetuals, $10k each), 4 of 6 frontier models lost money. A 17-day, single-run live contest is statistically meaningless as evidence of skill either way.

### Cited Findings
- **FinRL (Liu et al., 2020) [WP/PUB workshop, NRV]**: an open-source DRL library (DQN, DDPG, PPO, A2C, SAC) for trading environments. Its backtests rely on simulated fills and assumptions about transaction costs. — [arXiv 2011.09607](https://arxiv.org/abs/2011.09607)
- **FinAgent (Zhang et al., KDD 2024) [PUB, NRV]**: a multimodal LLM trading agent with tool use and reflection. Author-reported large profit improvements over baselines on several stocks/crypto over short test periods. — [arXiv 2402.18485](https://arxiv.org/abs/2402.18485)
- **TradingAgents (Xiao et al., 2024) [WP, NRV]**: a multi-agent LLM "trading firm" (analysts, researchers, trader, risk). Author-reported improvements in cumulative return and Sharpe over baselines on a few US stocks over roughly three months in early 2024. — [arXiv 2412.20138](https://arxiv.org/abs/2412.20138)
- **InvestorBench (Li et al., 2024) [WP, NRV]**: a benchmark for LLM agents across stocks, crypto and ETFs. — [arXiv 2412.18174](https://arxiv.org/abs/2412.18174)
- **StockBench (Chen et al., arXiv 2510.02209, Oct 2025, rev. Mar 2026) [WP]**: agents get daily prices, fundamentals and news, and must buy, sell or hold. Test data run Mar–Jul 2025 for contamination control, with metrics of cumulative return, max drawdown and Sortino vs equal-weight buy-and-hold. "Most models struggle to outperform the simple buy-and-hold baseline". Models evaluated include GPT-5, Claude-4, Qwen3, Kimi-K2 and GLM-4.5. Performance declined for almost all agents as the universe grew from 5 to 30 stocks. — [arXiv 2510.02209](https://arxiv.org/abs/2510.02209v1); [project page](https://stockbench.github.io)
- **Long-run evaluation [WP, NRV]**: "Can LLM-based Financial Investing Strategies Outperform the Market in Long Run?" (FINSABER; Li et al., 2025) re-tests published LLM strategies over longer periods and broader universes. Reported advantages deteriorate; the strategies are overly conservative in bull markets and overly aggressive in bear markets. — [arXiv 2505.07078](https://arxiv.org/abs/2505.07078)
- **Alpha Arena (nof1) Season 1 [MEDIA]**:
  - Setup: six models (Qwen 3 Max, DeepSeek v3.1, GPT-5, Gemini 2.5 Pro, Claude Sonnet 4.5, Grok 4), each trading $10k of crypto perpetuals on Hyperliquid autonomously; ended Nov 3, 2025 after about 17 days.
  - Results: Qwen 3 Max won with about +22%. Only Qwen and DeepSeek were profitable, and GPT-5 lost more than 62% per one report.
  - nof1's founder: giving an LLM money and "just having it go — that's not a thing yet". — [ForkLog](https://forklog.com/en/four-out-of-six-ai-models-suffer-losses-in-trading-tournament/); [GNcrypto](https://www.gncrypto.news/news/qwen-wins-alpha-arena-season-1-with-22-percent-returns/); [Decrypt interim](https://decrypt.co/345006/ai-crypto-trading-showdown-deepseek-grok-winning-gemini-implodes)
  - Season 1.5 reportedly went to a "mystery model" (Grok 4.20) at about +12% average [MEDIA]. — [ForkLog](https://forklog.com/en/ai-model-grok-4-2-triumphs-in-trading-tournament/amp)
  - A separate report describes a US-tech-stock format where only 6 of 32 trading results gained and the aggregate fell about 33% [MEDIA; format unclear]. — [KuCoin News](https://www.kucoin.com/news/flash/ai-trading-models-struggle-in-live-market-tests-majority-of-systems-report-losses)
  - Trade press commentary (May 2026) on AI bots not being ready to replace fund managers [MEDIA]. — [ThinkAdvisor](https://www.thinkadvisor.com/amp/2026/05/06/why-ai-bots-arent-ready-to-replace-your-fund-manager/)
- **Backtest overfitting [PUB, NRV]**: Bailey, Borwein, López de Prado & Zhu propose the Probability of Backtest Overfitting (CSCV). Trying many configurations makes the best in-sample Sharpe an upward-biased estimate. — [J. Computational Finance 2016](https://doi.org/10.21314/JCF.2016.322)

### Inferences
- [INF] Common simulation flaws to check in any agent or RL paper: (1) test period inside LLM pretraining data; (2) few tickers or months, so there is no statistical power; (3) fills at close or next open with no slippage, spread, borrow cost or market impact; (4) leverage or perps with liquidation dynamics ignored; (5) a single run, although LLM outputs are stochastic; (6) hyperparameter and prompt selection on the test window; (7) a weak baseline (e.g., not buy-and-hold or equal-weight).
- [INF] Alpha Arena is a marketing and entertainment event. Six models over 17 days with leverage is dominated by luck and risk-taking, not skill.

### Gaps
- No peer-reviewed, cost-adjusted, multi-year live record of an autonomous LLM trading agent was found.

---

## 10. Cross-cutting failure modes: model drift and nonstationarity, hallucination, inconsistent arithmetic, unsupported causal explanations

### Takeaway
Financial relationships decay: anomalies shrink after publication, ML strategies attenuate in recent years and under frictions, and LLM-sentiment returns decline with adoption. LLM-specific risks add memorization or look-ahead, hallucinated figures, arithmetic errors in multi-step calculations, and post-hoc rationales that sound causal but are not evidence of causation.

### Cited Findings
- Post-publication decay of anomalies: about 58% lower post-publication [PUB, NRV]. — [McLean & Pontiff, JF 2016](https://doi.org/10.1111/jofi.12365)
- ML profits are attenuated under economic restrictions and high-volatility episodes [PUB]. — [Avramov, Cheng & Metzker, SSRN](https://papers.ssrn.com/abstract=3450322)
- LLM news-strategy returns decline as LLM adoption rises [WP]. — [Lopez-Lira & Tang v6](https://arxiv.org/abs/2304.07619)
- LSTM excess returns vanished after 2010 [PUB, NRV]. — [Fischer & Krauss 2018](https://doi.org/10.1016/j.ejor.2017.11.054)
- Memorization: exact recall of index levels before cutoff; masking and instructions fail [WP]. — [Lopez-Lira, Tang & Zhu](https://arxiv.org/abs/2504.14765v2)
- Hallucination vs refusal trade-off on filing QA [WP]. — [FinanceBench](https://arxiv.org/abs/2311.11944v1)
- Numerical reasoning gap vs experts on FinQA [PUB, NRV]. — [FinQA](https://arxiv.org/abs/2109.00122)
- Withdrawal of a high-profile LLM finance paper due to data and analysis inconsistencies [WP]. — [arXiv 2407.17866v3](https://arxiv.org/abs/2407.17866v3)
- Distraction effect: LLM general firm knowledge hurts sentiment classification, especially for large firms [WP]. — [Glasserman & Lin](https://arxiv.org/abs/2309.17322)

### Inferences
- [INF] Controls: rolling re-estimation with fixed retraining schedules; monitoring of live IC vs backtest IC; deflated Sharpe or PBO for multiple testing; LLM arithmetic offloaded to code; required citations; temperature 0 plus multiple samples to measure answer stability; treating LLM "explanations" as hypotheses to test, never as evidence.
- [INF] Unsupported causal explanations are particularly dangerous because LLM narratives are fluent. A model that explains why a stock moved has not shown it could predict the move.

### Gaps
- No systematic quantitative study of LLM arithmetic error rates on financial ratio calculations in 2025–2026 frontier models was retrieved. FinQA and FinanceBench are the best proxies found.

---

## 11. Compute feasibility on the existing laptop (MacBook Pro M4 Max, 14-core CPU, 32-core GPU, 36 GB unified memory, ~38 GB free disk, PyTorch 2.2 + MPS, transformers; no Ollama/llama.cpp/MLX)

### Takeaway
Almost all evidence-supported methods run comfortably on this laptop: linear and regularized models, GARCH/HAR, GBMs on daily or monthly panels, PCA/HMM, shrinkage optimizers, FinBERT and small TSFMs. 7–14B LLMs at 4-bit fit easily. A 32B model at 4-bit (~20 GB of weights) fits within the default GPU-wired limit of about 75% of 36 GB (~27 GB), but leaves limited room for long-context KV cache, other apps and disk. 70B-class models (about 40 GB at Q4) do not fit. Frontier-quality document QA over long filings is better done via hosted APIs. Disk (~38 GB free) is a binding constraint: a few 4-bit models plus datasets will fill it. More hardware is justified only by a concrete workload, not by any expectation that bigger models improve investment results.

### Cited Findings
- **GGUF Q4_K_M sizes [model cards/secondary]**:
  - 32B: Qwen3-32B Q4_K_M is about 19.8 GB. — [ggml-org/Qwen3-32B-GGUF](https://huggingface.co/ggml-org/Qwen3-32B-GGUF); [bartowski/Qwen_Qwen3-32B-GGUF (19.76 GB)](https://huggingface.co/bartowski/Qwen_Qwen3-32B-GGUF)
  - 14B: about 8.5–9.0 GB. — [webscraft guide](https://webscraft.org/blog/kvantuvannya-gguf-dlya-ollama-scho-oznachayut-q4km-q80-ta-iq4xs-yake-vibrati-pid-svoye-zalizo?lang=en); [tinyweights](https://tinyweights.dev/posts/how-much-ram-for-local-llms/)
  - 7B: about 3.8–4.7 GB. — [tinyweights](https://tinyweights.dev/posts/how-much-ram-for-local-llms/)
  - KV cache adds roughly 4–8 GB at 32K context in FP16, depending on architecture [secondary]. — [tinyweights](https://tinyweights.dev/posts/how-much-ram-for-local-llms/)
- **Metal GPU memory cap [primary docs and community]**:
  - Metal exposes `recommendedMaxWorkingSetSize` (the GPU-usable limit). — [Apple developer docs](https://developer.apple.com/tutorials/data/documentation/metal/mtldevice/recommendedmaxworkingsetsize.md)
  - Community guides put the default at about 75% of RAM. It can be raised via the undocumented `sudo sysctl iogpu.wired_limit_mb=...`, which is not guaranteed stable across macOS versions; setting it too high risks instability or panic. — [llmconfigurator guide](https://llmconfigurator.com/en/guides/troubleshooting/increase-metal-vram-limit-apple-silicon); [Apple forums thread](https://developer.apple.com/forums/thread/732035)
  - MLX `set_wired_limit` cannot exceed the system wired limit. — [MLX docs](https://ml-explore.github.io/mlx/build/html/python/_autosummary/mlx.core.set_wired_limit.html)
  - mlx_lm.server wires about 75% of RAM by default; wired memory cannot be swapped. — [mlx-lm issue #883](https://github.com/ml-explore/mlx-lm/issues/883)
- BloombergGPT-scale pretraining (50B parameters, about 700B tokens) is far outside personal compute [WP, NRV]. — [arXiv 2303.17564](https://arxiv.org/abs/2303.17564)
- ChronoBERT/ChronoGPT are released on Hugging Face (manelalab) [WP]. They are BERT- or GPT-2-scale and run locally. — [arXiv 2502.21206](https://arxiv.org/abs/2502.21206v3)

### Inferences
All items in this section are [INF], based on the sizes above and standard model parameter counts.

**Runs locally, comfortably:**
- OLS/ridge/lasso/ENet/PLS, GARCH/HAR (arch, statsmodels), and HMMs (hmmlearn): seconds to minutes on CPU.
- LightGBM/XGBoost on a monthly CRSP-scale panel (about 3–4M stock-months × ~100–200 features), or on daily data for a few thousand stocks. LightGBM is CPU-efficient; 36 GB RAM handles monthly panels in memory, and daily panels with float32 and feature selection.
- FinBERT (~110M parameters, ~0.44 GB fp32) inference and fine-tuning on MPS: thousands of sentences per minute.
- Small TSFMs (Chronos-T5-small/base, TimesFM ~200–500M, Kronos small): inference is fine on MPS or CPU.
- Note: PyTorch 2.2's MPS backend is dated. Some ops fall back to CPU or are unsupported, and bf16 support is limited. Upgrading PyTorch is cheap and advisable.

**Runs locally with setup** (install MLX/mlx-lm or llama.cpp; neither is currently installed):
- 7–8B at 4-bit (~4–5 GB) handles fast classification and extraction over many documents.
- 14B at 4-bit (~9 GB) is a good quality/speed balance for structured extraction with citations.
- 32B at 4-bit (~20 GB) fits under the ~27 GB default GPU cap with modest context (e.g., 8–16K). Long contexts over full 10-Ks push close to the limit. Expect a slower single-stream token rate than with smaller models.
- Disk budget: a 32B model at about 20 GB plus a 14B model at about 9 GB would use most of the ~38 GB free. Plan for one or two models at a time, plus space for datasets.

**Better hosted:**
- Frontier-model QA over long filings, multi-document reasoning, large batch backfills over years of filings, any 70B+ model, and fine-tuning above ~7B (QLoRA on a 7B model is borderline-feasible locally with MLX but slow).

**What would justify more hardware:**
- A demonstrated, repeatable workflow where local inference is the bottleneck, such as nightly extraction over thousands of filings, privacy requirements that rule out hosted APIs, or 70B-class local models (64–128 GB unified memory).
- Any upgrade should be judged by throughput and privacy needs, not expected returns. Nothing in the evidence above links model size or compute to investment performance. The papers with the strongest out-of-sample support use small models: ridge, GBMs, HAR and shrinkage. The large-model results are either contaminated by look-ahead or fail to beat buy-and-hold in clean tests (StockBench, Alpha Arena, TSFM studies).
- The second laptop's specs are unknown and cannot be assessed.

### Gaps
- MLX 4-bit file sizes for specific models were not retrieved. They are roughly comparable to GGUF Q4 but not identical; check the mlx-community Hugging Face pages.
- Tokens per second on M4 Max for 14B/32B models were not benchmarked or retrieved in this session.

---

## 12. Where AI adds measurable value vs where it adds complexity without demonstrated benefit

### Takeaway
Measurable value, with evidence:
- Volatility and risk forecasting (classical models).
- Covariance shrinkage and robust portfolio construction.
- GBM or regularized-linear cross-sectional ranking, but with gains mostly in small, illiquid, costly-to-trade stocks.
- Text-to-label tasks (FinBERT/LLM sentiment and classification) and locating, summarizing and extracting text from filings with source citations, used as research aids.

Weak or unproven value:
- LLM or TSFM return forecasting on liquid assets.
- Autonomous LLM or RL trading agents.
- High-complexity RFF market timing (contested).
- Regime-switching tactical allocation.

### Cited Findings
- ML return-prediction gains are real but small (R^2 below 1%/month) and concentrated in hard-to-arbitrage stocks [PUB]. — [GKX](https://nber.org/papers/w25398); [Avramov et al.](https://papers.ssrn.com/abstract=3450322)
- Most equity-premium predictors fail OOS [PUB]. — [Goyal, Welch & Zafirov 2024](https://econpapers.repec.org/RePEc:oup:rfinst:v:37:y:2024:i:11:p:3490-3557.)
- TSFMs do not consistently beat strong benchmarks on returns [WP]. — [Rahimikia et al.](https://arxiv.org/abs/2511.18578); [Noguer i Alonso & Franklin](https://arxiv.org/pdf/2606.27100)
- LLM agents mostly fail to beat buy-and-hold in a contamination-controlled benchmark [WP]. — [StockBench](https://arxiv.org/abs/2510.02209v1)
- LLM pre-cutoff forecasts are confounded by memorization [WP]. — [Lopez-Lira, Tang & Zhu](https://arxiv.org/abs/2504.14765v2); [Sarkar & Vafa, ICML 2025](https://icml.cc/virtual/2025/48685)
- 1/N is hard to beat with estimated means [PUB, NRV]. — [DeMiguel et al. 2009](https://doi.org/10.1093/rfs/hhm075)
- Document QA error rates were high in 2023 benchmarks [WP]. — [FinanceBench](https://arxiv.org/abs/2311.11944v1)

### Inferences
- [INF] A practical hierarchy for a personal quant research setup, from highest to lowest evidence-per-unit-complexity:
  1. Data hygiene: point-in-time data, survivorship-free universes, realistic costs.
  2. Shrinkage-based portfolio construction and volatility targeting/risk sizing.
  3. Regularized linear and GBM cross-sectional ranking with IC evaluation on a tradable universe.
  4. LLMs as research assistants for filings (extraction with citations, change detection between filings), verified against XBRL.
  5. Point-in-time LM sentiment as one feature among many.
  6. TSFMs or LLM agents only as experiments with strict post-cutoff evaluation.
- [INF] Each added layer of model complexity adds new failure modes (leakage, drift, nondeterminism, cost) faster than it adds documented out-of-sample performance.
- [INF] The strongest generalizable lesson from the literature: the baseline (historical mean, random walk, buy-and-hold, 1/N, HAR, ridge) must always be reported, and most published "AI beats market" claims shrink or vanish under clean OOS tests, frictions and post-cutoff evaluation.

### Gaps
- No study was found that directly quantifies personal-investor (small-account, retail-cost) net benefit from ML or AI methods vs passive baselines.
