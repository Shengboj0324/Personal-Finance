# Stock/Portfolio Strategy Families and Their Empirical Evidence (for a ~$1,000 long-only, no-leverage, US retail research project)

Research date: 2026-11-29. Scope: US equities/ETFs, long-only, no leverage, no shorting, no derivatives. This is research notes, not investment advice; nothing here is a buy or sell recommendation.

**Labels used on every bullet:**
- **[PUB]**: published finding (original paper)
- **[REP]**: replication, out-of-sample, post-publication or contradictory evidence
- **[INF]**: my inference (not a sourced fact)
- **[NV]**: the citation and link are real, but I did not re-fetch the paper's text in this session. The figure comes from my prior knowledge of the abstract or paper, so the report writer should treat the number as "verify before quoting." Bullets without [NV] were checked this session against the abstract, an official page or bibliographic records (via search results).

---

## Q0. Family-by-family assessment (mechanism, evidence, data, turnover, costs, capacity, failure modes, retail relevance)

### Takeaway
Most cross-sectional "anomalies" are real in the historical data. However, they are much weaker after publication, much weaker outside microcaps, and close to zero after realistic trading costs for long-short versions. The families that hold up best for a small long-only, low-turnover project are the broad, slow ones: market beta, value, profitability/quality, intermediate-horizon momentum, and low-volatility tilts. These are typically held through cheap multi-factor or factor ETFs, combined with simple diversification and rebalancing rules. The families that do not transfer are fast, microcap-heavy, short-leg-dependent or infrastructure-dependent: PEAD, pairs/stat-arb, short-term reversal, technical rules, microstructure and HFT.

### Cited Findings

#### A. Fundamental / valuation / profitability / quality / earnings analysis
- **Gross profitability.** [PUB][NV] Novy-Marx (2013, JFE 108(1):1–28) shows gross profits-to-assets predicts the cross-section of returns roughly as well as book-to-market, and it works among large stocks. Profitable firms tend to be growth firms, so profitability hedges value. Mechanism debated: risk vs mispricing. — [Novy-Marx 2013, "The Other Side of Value"](https://doi.org/10.1016/j.jfineco.2013.01.003)
- **Profitability in the Fama-French five-factor model.** [PUB][NV] Profitability (RMW) and investment (CMA) were added as factors in 2015. — [Fama & French 2015, JFE](https://doi.org/10.1016/j.jfineco.2014.10.010)
- **Quality Minus Junk (QMJ).** [PUB][NV] Asness, Frazzini & Pedersen define quality as profitable, growing, safe and high-payout. Quality stocks trade at higher prices, but not high enough, so QMJ earns significant risk-adjusted returns in the US and across 24 countries. Published in Review of Accounting Studies 24 (2019); SSRN working paper dates from 2013. — [AFP 2019, "Quality Minus Junk"](https://doi.org/10.1007/s11142-018-9470-2)
- **QMJ and size.** [PUB][NV] Controlling for quality/junk restores a size premium. — [Asness, Frazzini, Israel, Moskowitz & Pedersen 2018, "Size Matters, If You Control Your Junk," JFE 129(3)](https://doi.org/10.1016/j.jfineco.2018.05.006)
- **Piotroski F-score.** [PUB][NV] Piotroski (2000, Journal of Accounting Research 38 supplement) uses a 9-point accounting score within high book-to-market firms. High-F minus low-F earns large returns, and buying high-F value firms beats the value portfolio by roughly 7.5% per year. Piotroski himself reports the gains are concentrated in small and medium firms, low share turnover and no analyst following. In other words, they sit where costs and capacity are worst. — [Piotroski 2000](https://doi.org/10.2307/2672906)
- **Accruals.** [PUB][NV] Sloan (1996, The Accounting Review 71(3)) finds high-accrual firms subsequently underperform, consistent with investors fixating on earnings. — [Sloan 1996](https://www.jstor.org/stable/248290)
- **Accruals decay.** [REP][NV] Green, Hand & Soliman (2011, Management Science) document "the apparent demise of the accruals anomaly" after the mid-2000s, attributing it partly to hedge-fund capital chasing it. — [Green, Hand & Soliman 2011, "Going, Going, Gone?"](https://doi.org/10.1287/mnsc.1110.1310)
- **Data and holding period.** [PUB][NV] Data needed: point-in-time fundamentals (Compustat-style), with a lag between fiscal period end and public availability to avoid look-ahead bias. Holding periods are typically annual or quarterly rebalances, so turnover is low. — Practice documented in [Fama & French 1993](https://doi.org/10.1016/0304-405X(93)90023-5)

#### B. Factor investing (value, size, momentum, low vol/BAB, multifactor)
- **Value: original evidence.** [PUB][NV] Fama & French (1992, JF) show size and book-to-market subsume beta in explaining average returns. The three-factor model followed in 1993. — [Fama & French 1992](https://doi.org/10.1111/j.1540-6261.1992.tb04398.x)
- **Value: long side and firm size.** [PUB] Israel & Moskowitz (2013, JFE 108(2)) find long positions account for about 60% of value profits. The value premium decreases with firm size and is weak among the largest stocks. — [Israel & Moskowitz 2013](https://econpapers.repec.org/RePEc:eee:jfinec:v:108:y:2013:i:2:p:275-301); [AQR page](https://www.aqr.com/Insights/Research/Journal-Article/The-Role-of-Shorting-Firm-Size-and-Time-on-Market-Anomalies)
- **Value drawdown 2007–2020: "not dead" view.** [REP] Israel, Laursen & Richardson (AQR; working paper March 2020, Journal of Portfolio Management January 2021) call "value is dead" premature. Their evidence: industry-neutral long-short value shows little sensitivity to interest rates, and B/P shows no systematic underperformance among heavy repurchasers. — [AQR, "Is (Systematic) Value Investing Dead?"](https://www.aqr.com/Insights/Research/Journal-Article/Is-Systematic-Value-Investing-Dead)
- **Value drawdown: revaluation and intangibles.** [REP] Arnott, Harvey, Kalesnik & Linnainmaa (FAJ 77(1):44–67, 2021) make three points:
  - Post-2007 underperformance is explained by growth stocks' rising relative valuations plus "an oversampling of bad luck."
  - A value measure that capitalizes intangibles outperforms traditional book-to-market.
  - The value spread was at the 100th historical percentile at the time of writing, though they caution this is no short-run guarantee.

  — [Arnott et al. 2021 (EconPapers)](https://econpapers.repec.org/RePEc:taf:ufajxx:v:77:y:2021:i:1:p:44-67); [CFA Institute page](https://rpc.cfainstitute.org/research/financial-analysts-journal/2020/reports-of-values-death-may-be-greatly-exaggerated)
- **Size of the value drawdown.** [REP] A secondary blog figure of a -39.1% peak-to-trough HML drawdown appears in search summaries, but I could not confirm it against the paper. Treat it as unverified. — [Arnott et al. DOI](https://doi.org/10.1080/0015198X.2020.1842704)
- **Value: Fama-French reassessment.** [REP][NV] Fama & French (2021, Review of Asset Pricing Studies, "The Value Premium") find value premiums were lower in 1991–2019 than in 1963–1991. However, high volatility means the difference is not statistically reliable. — [Fama & French 2021](https://doi.org/10.1093/rapstu/raaa021)
- **Size: original finding and weakness.** [PUB][NV] Banz (1981, JFE) is the original small-firm effect. [REP][NV] Alquist, Israel & Moskowitz (2018, JPM, "Fact, Fiction, and the Size Effect") argue the size premium has been weak since its early-1980s publication. Historically it is concentrated in microcaps and in January, and it is largely absent outside those once you control for other factors. — [Banz 1981](https://doi.org/10.1016/0304-405X(81)90018-0); [AQR, Fact, Fiction and the Size Effect](https://www.aqr.com/Insights/Research/Journal-Article/Fact-Fiction-and-the-Size-Effect)
- **Size: long side.** [PUB] Israel & Moskowitz (2013) find long positions make up "almost all" of the size premium, so size is long-implementable in principle. — [Israel & Moskowitz 2013](https://ideas.repec.org/a/eee/jfinec/v108y2013i2p275-301.html)
- **Momentum: original and out-of-sample.** [PUB][NV] Jegadeesh & Titman (1993, JF 48(1)) find buying past 3–12-month winners and selling losers earns about 1% per month in 1965–1989. [REP][NV] Jegadeesh & Titman (2001, JF) confirm profits continued out-of-sample in 1990–1998. — [JT 1993](https://doi.org/10.1111/j.1540-6261.1993.tb04702.x); [JT 2001](https://doi.org/10.1111/0022-1082.00342)
- **Momentum: international evidence.** [REP][NV] Asness, Moskowitz & Pedersen (2013, JF) find value and momentum across 8 markets and asset classes, negatively correlated with each other. — [AMP 2013, "Value and Momentum Everywhere"](https://doi.org/10.1111/jofi.12021)
- **Momentum crashes.** [PUB][NV] Daniel & Moskowitz (2016, JFE 122(2)) find momentum has infrequent but severe crashes. These happen in "panic states" after market declines, when volatility is high, as the market rebounds and past losers (high-beta) surge. Examples are 1932 and March–May 2009. Crashes are partly forecastable, and a dynamic volatility-scaled momentum roughly doubles the Sharpe ratio in their sample. The crash is mainly a short-leg phenomenon, because losers rebound. — [Daniel & Moskowitz 2016](https://doi.org/10.1016/j.jfineco.2015.12.002)
- **Momentum: long side and size.** [PUB] Israel & Moskowitz (2013) find long positions contribute about half of momentum profits, and momentum shows no reliable relation with firm size. That makes it relatively more usable among large stocks than value or size. — [Israel & Moskowitz 2013](https://econpapers.repec.org/RePEc:eee:jfinec:v:108:y:2013:i:2:p:275-301)
- **Momentum: turnover and costs.** [REP][NV] Novy-Marx & Velikov (2016) classify momentum as a high-turnover strategy, with roughly 35–40%+ monthly one-sided turnover for standard construction. Its net returns are substantially reduced, though cost-mitigating construction (buy/hold spreads) preserves some profit. — [Novy-Marx & Velikov 2016, RFS 29(1)](https://doi.org/10.1093/rfs/hhv063)
- **Low beta / BAB: original.** [PUB][NV] Frazzini & Pedersen (2014, JFE 111(1)) argue leverage-constrained investors bid up high-beta stocks. A leveraged long low-beta, short high-beta factor (BAB) earns significant risk-adjusted returns across asset classes. — [Frazzini & Pedersen 2014](https://doi.org/10.1016/j.jfineco.2013.10.005)
- **BAB: critique.** [REP] Novy-Marx & Velikov (2022, JFE 143(1):80–106) attribute BAB's performance to construction choices that effectively equal-weight returns. For each $1 in BAB, about $1.05 goes to stocks in the bottom 1% of market cap. BAB stays positive after costs, but via tilts toward profitability and investment, and beta-estimation biases drive the evidence for its theory. — [Novy-Marx & Velikov 2022 (EconPapers)](https://econpapers.repec.org/RePEc:eee:jfinec:v:143:y:2022:i:1:p:80-106); [working paper PDF](https://mysimon.rochester.edu/novy-marx/research/BABAB.pdf)
- **BAB vs long-only low vol.** [INF] BAB's theory requires levering the low-beta leg. A no-leverage long-only investor captures only a low-volatility tilt: similar or lower volatility than the market, with historically comparable return. The investor does not capture the levered BAB premium.
- **Idiosyncratic volatility.** [PUB][NV] Ang, Hodrick, Xing & Zhang (2006, JF) find stocks with high idiosyncratic volatility have very low subsequent returns. This is mostly a short-leg (avoid) effect. — [AHXZ 2006](https://doi.org/10.1111/j.1540-6261.2006.00836.x)
- **Factor ETFs as the implementable form.** [INF] For $1,000, single-stock factor portfolios (needing 20–50+ names) are feasible only with fractional shares. Low-cost factor and multifactor ETFs package value, quality, momentum and min-vol tilts at roughly 0.1–0.4% expense ratios. Two caveats: they are long-only and typically large/mid-cap, so they deliver diluted, long-leg-only factor exposure. I did not find, in this session, a rigorous study of net-of-fee factor-ETF alpha (see Gaps).

#### C. Time-series momentum / trend following, short-term reversal, mean reversion
- **Time-series momentum: original.** [PUB][NV] Moskowitz, Ooi & Pedersen (2012, JFE 104(2)) find an asset's own past 12-month return predicts its next-month return across 58 liquid futures and forwards (equity indices, bonds, currencies, commodities). Diversified TSMOM performs well in extreme markets. — [MOP 2012](https://doi.org/10.1016/j.jfineco.2011.11.003)
- **Trend following: long history.** [PUB][NV] Hurst, Ooi & Pedersen (AQR; JPM 2017) report positive trend-following returns in every decade back to 1880 and good performance in most major crisis periods. — [AQR, A Century of Evidence on Trend-Following Investing](https://www.aqr.com/Insights/Research/Journal-Article/A-Century-of-Evidence-on-Trend-Following-Investing)
- **TSMOM critique.** [REP] Huang, Li, Wang & Zhou (JFE 135(3):774–794, March 2020) make four points:
  - Asset-by-asset regressions show "little evidence" of TSMOM in- and out-of-sample.
  - The large pooled t-statistic falls below bootstrap critical values.
  - TSMOM profits are virtually the same as a strategy based on historical sample means, which requires no predictability.
  - Overall, TSMOM evidence is "weak."

  — [Huang et al. 2020 (EconPapers)](https://econpapers.repec.org/RePEc:eee:jfinec:v:135:y:2020:i:3:p:774-794); [Alpha Architect summary](https://alphaarchitect.com/an-empirical-challenge-for-trend-following/)
- **Trend following under this project's constraints.** [INF] The canonical evidence is on futures, with shorting and leverage, across many asset classes. A long-only, no-derivatives US equity/ETF version reduces to "hold equities or move to cash/T-bills when the trend is negative." That keeps some crisis-protection features but gives up the short side and most diversification. Turnover is low, a few switches per year with monthly signals. The main costs are taxes and whipsaw.
- **Short-term reversal.** [PUB][NV] Jegadeesh (1990, JF) and Lehmann (1990, QJE) find one-week to one-month losers outperform winners next month. Mechanism: liquidity provision / microstructure. [REP][NV] Novy-Marx & Velikov (2016) list reversal among the highest-turnover anomalies, and its profits largely vanish after costs. — [Jegadeesh 1990](https://doi.org/10.1111/j.1540-6261.1990.tb05110.x); [Novy-Marx & Velikov 2016](https://doi.org/10.1093/rfs/hhv063)
- **Long-horizon mean reversion.** [PUB][NV] De Bondt & Thaler (1985, JF) find 3–5-year losers outperform winners, which they attribute to overreaction. This overlaps substantially with value. — [De Bondt & Thaler 1985](https://doi.org/10.1111/j.1540-6261.1985.tb05004.x)

#### D. Pairs trading / statistical arbitrage
- **Original pairs evidence.** [PUB][NV] Gatev, Goetzmann & Rouwenhorst (2006, RFS 19(3)) report a distance-based pairs rule on US stocks, 1962–2002, earning up to about 11% annualized excess return on self-financing portfolios, with declining profits in later years. — [GGR 2006](https://doi.org/10.1093/rfs/hhj020)
- **Pairs decay.** [REP] Do & Faff (FAJ 66(4):83–95, 2010) find profits fell to about 0.24% per month in 2003–2009, versus roughly 1% per month in the seminal work. They attribute up to 70% of the drop to worsening arbitrage risk. The strategy still performs strongly in prolonged turbulence, including the 2008 crisis. — [Do & Faff 2010 (EconPapers)](https://econpapers.repec.org/RePEc:taf:ufajxx:v:66:y:2010:i:4:p:83-95); [CFA Institute](https://rpc.cfainstitute.org/research/financial-analysts-journal/2010/does-simple-pairs-trading-still-work)
- **Pairs trading after costs.** [REP][NV] Do & Faff's follow-up (2012, Journal of Financial Research, "Are pairs trading profits robust to trading costs?") reports simple pairs trading is largely unprofitable after commissions, market impact and short-selling fees after 2002. — [Do & Faff 2012](https://doi.org/10.1111/j.1475-6803.2012.01317.x)
- **Fit with this project.** [INF] Pairs trading requires shorting, so it is excluded by the constraints. A long-only "buy the cheap leg" variant loses the market-neutral hedge and becomes a noisy short-term reversal bet.

#### E. Event-driven
- **PEAD: original.** [PUB][NV] Ball & Brown (1968) and Bernard & Thomas (1989, Journal of Accounting Research) find prices drift in the direction of earnings surprises for about 60 trading days. — [Bernard & Thomas 1989](https://doi.org/10.2307/2491062)
- **PEAD: decline.** [REP] Martineau (Critical Finance Review 11(3–4):613–646, 2022), "Rest in Peace Post-Earnings Announcement Drift." Per secondary summaries, PEAD began disappearing among non-microcap stocks around 2001 and was gone by about 2006. Prices now fully reflect surprises on the announcement date for large stocks, and drift persists mainly in microcaps. I did not read the full text this session. — [Martineau 2022 (Now Publishers)](https://nowpublishers.com/article/Details/CFR-0122); [CFR PDF](https://cfr.ivo-welch.info/published/papers/martineau2021rest.pdf); [UCLA Anderson Review discussion](https://anderson-review.ucla.edu/is-post-earnings-announcement-drift-a-thing-again)
- **Lazy Prices (SEC filings / text).** [PUB] Cohen, Malloy & Nguyen (JF 75(3):1371–1415, 2020; NBER w25084, 2018):
  - Firms that do not change their 10-K/10-Q language ("non-changers") outperform "changers." Sample: 1995–2014.
  - Long-short alpha reaches up to 188 bps/month (about 22% per year), using risk-factor-section changes.
  - There is no announcement-day reaction. Returns accrue up to 18 months later and do not reverse.
  - Changes about executives, litigation or risk factors are the most informative.

  — [NBER w25084](https://www.nber.org/papers/w25084); [NBER Digest](https://www.nber.org/digest/nov18/w25084.shtml); [JF record](https://econpapers.repec.org/RePEc:bla:jfinan:v:75:y:2020:i:3:p:1371-1415)
- **Lazy Prices: fit with this project.** [INF] Lazy Prices is slow (monthly to quarterly holding) and the data are free from SEC EDGAR, so it is one of the few text signals a hobbyist can build. Two caveats: the headline figure is long-short, and I found no post-publication replication in this session.
- **Analyst revisions.** [PUB][NV] Chan, Jegadeesh & Lakonishok (1996, JF) find earnings-revision momentum and price momentum each predict returns. — [CJL 1996](https://doi.org/10.1111/j.1540-6261.1996.tb05222.x)
- **Index additions.** [REP][NV] Greenwood & Sammon ("The Disappearing Index Effect," NBER w30748, 2022) report the S&P 500 inclusion abnormal return fell from about 7% in the 1990s to under 1% in the 2010s. — [NBER w30748](https://www.nber.org/papers/w30748)
- **Announcement-day premium.** [PUB][NV] Savor & Wilson (2013, JFQA 48(2)) find equity excess returns are much higher on days with scheduled CPI, employment and FOMC announcements. — [Savor & Wilson 2013](https://doi.org/10.1017/S0022109013000141)
- **Pre-FOMC drift: original.** [PUB][NV] Lucca & Moench (2015, JF 70(1)) find large average S&P 500 excess returns in the 24 hours before scheduled FOMC announcements, 1994–2011. — [Lucca & Moench 2015](https://doi.org/10.1111/jofi.12196)
- **Pre-FOMC drift: disappearance.** [REP] Kurov, Wolfe & Gilbert (Finance Research Letters vol. 40, 2021) extend the sample to December 2019. They find the pre-FOMC drift essentially disappeared after 2015, and they attribute it to reduced uncertainty about market conditions. — [Kurov, Wolfe & Gilbert 2021 (IDEAS)](https://ideas.repec.org/a/eee/finlet/v40y2021ics1544612320315956.html); [working-paper PDF](https://www.skidmore.edu/economics/documents/KurovWolfeGilbert-TheDisappearingPre-FOMC-Announce-Drift-200914.pdf)

#### F. Sector rotation / macro conditioning / regime / market-timing predictability
- **Welch & Goyal (2008).** [PUB][NV] In RFS 21(4), classic equity-premium predictors (dividend yield, term spread, etc.) performed poorly out-of-sample and were unstable. They did not beat the historical mean for real-time investors. — [Welch & Goyal 2008](https://doi.org/10.1093/rfs/hhm014)
- **Goyal, Welch & Zafirov (2024).** [REP] RFS 37(11):3490–3557 re-examines 29 newer variables from 26 post-2008 papers plus the original 17, with data through 2021. Results:
  - Over a third of the new variables lose significance even in-sample.
  - About half of the remaining in-sample-significant variables perform poorly out-of-sample.
  - Only a few work both in- and out-of-sample.

  — [GWZ 2024 (EconPapers)](https://econpapers.repec.org/RePEc:oup:rfinst:v:37:y:2024:i:11:p:3490-3557.); [SFI page](https://sfi.ch/en/publications/a-comprehensive-2022-look-at-the-empirical-performance-of-equity-premium-prediction)
- **Industry momentum.** [PUB][NV] Moskowitz & Grinblatt (1999, JF) find industry momentum explains much of individual-stock momentum. This is the best academic basis for "sector rotation" via sector ETFs. — [Moskowitz & Grinblatt 1999](https://doi.org/10.1111/0022-1082.00146)
- **Macro timing under these constraints.** [INF] Given GWZ 2024, macro/regime timing of the aggregate market has a weak out-of-sample record. With a small, long-only account, timing mostly adds tracking error, taxes and behavioral risk. Sector ETFs are cheap to trade, but the signals are the weak link.

#### G. Portfolio construction, diversification, rebalancing, risk forecasting
- **1/N vs optimization.** [PUB][NV] DeMiguel, Garlappi & Uppal (2009, RFS 22(5)) find none of 14 optimized models consistently beats naive 1/N out-of-sample in Sharpe ratio, certainty equivalent or turnover. Estimation error dominates: with 25 assets, about 3,000 months of data would be needed for sample-based mean-variance to beat 1/N. — [DGU 2009](https://doi.org/10.1093/rfs/hhm075)
- **Risk parity.** [PUB][NV] Asness, Frazzini & Pedersen (2012, FAJ 68(1)) argue risk parity's historical Sharpe advantage comes from leverage aversion. Realizing its return target requires leverage, which this project rules out. — [AFP 2012, "Leverage Aversion and Risk Parity"](https://doi.org/10.2469/faj.v68.n1.1)
- **Volatility-managed portfolios: original.** [PUB][NV] Moreira & Muir (2017, JF 72(4)) scale exposure by inverse lagged realized variance and find significant alphas for the market and many factors. — [Moreira & Muir 2017](https://doi.org/10.1111/jofi.12513)
- **Volatility management: critique.** [REP] Cederburg, O'Doherty, Wang & Yan (JFE 138(1):95–117, 2020) find real-time out-of-sample versions generally earn lower certainty-equivalent returns and Sharpe ratios than unscaled portfolios. Across 103 equity portfolios, the scaled version wins 53 and the original 50. They blame structural instability in the spanning regressions. — [COWY 2020 PDF](https://www.lehigh.edu/~xuy219/research/COWY.pdf); [EconPapers](https://econpapers.repec.org/RePEc:eee:jfinec:v:138:y:2020:i:1:p:95-117)
- **Volatility management: follow-ups.** [REP] Wang & Yan (2021, Journal of Banking & Finance) find downside-volatility management produces positive alphas for 89 of 94 anomalies. Barroso & Detzel (2021) find none survive transaction costs. Both are reported via search snippets, not verified in full text. — [Alpha Architect summary](https://alphaarchitect.com/does-portfolio-timing-based-on-volatility-signals-outperform-buy-and-hold/)
- **Volatility targeting and leverage.** [INF] Without leverage, volatility targeting can only scale down, into cash. It then behaves like a de-risking rule, which reduces drawdowns in some samples at the cost of expected return.
- **Rebalancing.** [INF] For a single-ETF or few-ETF portfolio of $1,000 with commission-free trading, calendar or threshold rebalancing costs mainly bid-ask spreads and taxable events. The academic evidence (DGU) favors simple rules over estimated optimizers.

#### H. Price-volume / technical indicators and microstructure
- **Technical rules: original.** [PUB][NV] Brock, Lakonishok & LeBaron (1992, JF 47(5)) find moving-average and trading-range-break rules on the DJIA from 1897–1986 had predictive power. — [BLL 1992](https://doi.org/10.1111/j.1540-6261.1992.tb04681.x)
- **Technical rules: replication failure.** [REP][NV] Sullivan, Timmermann & White (1999, JF 54(5)) apply White's Reality Check for data-snooping across about 8,000 rules. The best rule in the BLL sample was significant in-sample but did not outperform in the 1987–1996 out-of-sample period. — [STW 1999](https://doi.org/10.1111/0022-1082.00163)
- **Microstructure signals.** [INF] Order-book imbalance and sub-second flow signals require co-location, direct feeds and maker rebates. They decay within milliseconds to minutes, so retail latency and costs make them inaccessible.

#### I. Text-based signals
- **Media pessimism.** [PUB][NV] Tetlock (2007, JF 62(3)) finds high pessimism in the WSJ "Abreast of the Market" column predicts downward pressure on prices followed by reversion. That pattern is consistent with noise-trader sentiment, and the effect is short-horizon. — [Tetlock 2007](https://doi.org/10.1111/j.1540-6261.2007.01232.x)
- **Finance-specific dictionaries.** [PUB][NV] Loughran & McDonald (2011, JF 66(1)) show general-purpose negative-word lists (Harvard GI) misclassify financial text. Their finance-specific dictionaries, free online, relate better to 10-K filing returns, volume and volatility. — [Loughran & McDonald 2011](https://doi.org/10.1111/j.1540-6261.2010.01625.x); [LM dictionary site](https://sraf.nd.edu/)
- **Lazy Prices.** See Section E. — [NBER w25084](https://www.nber.org/papers/w25084)

#### J. Hybrid / machine-learning approaches
- **ML return prediction.** [PUB][NV] Gu, Kelly & Xiu (2020, RFS 33(5)) find ML methods (trees, neural nets) roughly double the Sharpe ratio of linear models in predicting the cross-section. The dominant predictors are momentum, liquidity and volatility variants. — [GKX 2020](https://doi.org/10.1093/rfs/hhaa009)
- **Where ML gains come from.** [REP][NV] Avramov, Cheng & Metzker (2023, Management Science) find ML gains are concentrated in microcaps, distressed firms and high-turnover trades. They shrink sharply when these are excluded or when costs are considered. — [ACM 2023](https://doi.org/10.1287/mnsc.2022.4449)
- **Hybrids for this project.** [INF] The practical hybrid for a small account is a slow composite score (value + profitability/quality + 12-1 momentum) on liquid large/mid caps, or a combination of multifactor ETFs with a trend or cash overlay. Meta-evidence suggests combinations diversify factor drawdowns (value and momentum are negatively correlated per AMP 2013), but combined net-of-cost alphas remain small (Chen-Velikov 2023, about 20 bps/month for long-short combinations; see Q1).

#### K. Institutional approaches (stat arb, HFT, market making): conceptual only
- [INF] These earn returns from liquidity provision, latency, rebates, inventory management and financing. They require prime brokerage, shorting, leverage, co-location and large data budgets. They are inaccessible at $1,000 and are excluded by the no-shorting, no-leverage constraints. The decay evidence for simple pairs (Do & Faff 2010) shows even the retail-visible version has been arbitraged. — [Do & Faff 2010](https://econpapers.repec.org/RePEc:taf:ufajxx:v:66:y:2010:i:4:p:83-95)

### Inferences
- [INF] Ranking families by fit with a ~$1,000 long-only, low-turnover US project. "Fit" means evidence of surviving out-of-sample, the long leg, large caps and costs:
  1. Broad market beta via index ETF, as the benchmark.
  2. Profitability/quality tilts.
  3. Intermediate momentum (12-1) on large caps or via ETF.
  4. Value, which has a strong long history but a deep 2007–2020 drawdown and weak in large caps.
  5. Low-vol tilt, without the levered BAB.
  6. Trend/cash overlay, with weak statistical evidence per Huang et al. but some drawdown control.
  7. Text signals (Lazy Prices).

  Poor fit: size, PEAD, pairs, short-term reversal, technical rules, macro timing, microstructure/HFT.
- [INF] The biggest practical issue at $1,000 is less "which anomaly" than whether any tilt's expected net excess return (likely 0–2% per year, if any) is distinguishable from noise. At $1,000, 1% per year is $10. The project's value is mainly educational and methodological (backtesting hygiene), not economic.

### Gaps
- No rigorous, recent (2024–2026) study found this session on net-of-fee alpha of US factor/smart-beta ETFs against their target factors. Morningstar and academic ETF studies exist but were not retrieved.
- Post-2020 performance of value, momentum and quality (2021–2026 rebound or decay) was not quantified from Ken French or AQR data in this session. The report writer should pull the [Ken French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) or the [AQR datasets](https://www.aqr.com/Insights/Datasets) directly.
- No independent post-publication replication of Lazy Prices was retrieved.
- Several figures are tagged [NV] (from my prior knowledge of the papers). The links are correct to my knowledge, but exact numbers should be checked against the full text.

---

## Q1. Which effects survive post-publication, out-of-sample, and after realistic costs, especially long-only, low-turnover implementations?

### Takeaway
Statistically, most published factors replicate, and they cluster into about 13 themes (JKP 2023). Economically, average anomaly returns roughly halve after publication (McLean-Pontiff). Once costs and data mining are accounted for, typical long-short anomaly expected returns are about 4 bps/month (Chen-Velikov 2023). Low-turnover anomalies (value, profitability, investment, issuance) survive costs far better than high-turnover ones (reversal, short-horizon signals).

### Cited Findings
- **McLean & Pontiff (2016).** [REP][NV] In JF 71(1):5–32, across 97 predictors, returns are about 26% lower out-of-sample (statistical bias) and about 58% lower post-publication. The difference implies about 32% decay from publication-informed trading. — [McLean & Pontiff 2016](https://doi.org/10.1111/jofi.12365)
- **Hou, Xue & Zhang (2020).** [REP] RFS 33(5):2019–2133 uses NYSE breakpoints and value-weighting to mitigate microcaps. Of 452 anomalies, 65% fail |t| ≥ 1.96, including 96% of the trading-frictions category. At |t| ≥ 2.78 the failure rate is 82%. Even replicated anomalies are "much smaller than originally reported." Working-paper versions report 64% of 447. — [HXZ 2020 (EconPapers)](https://econpapers.repec.org/RePEc:oup:rfinst:v:33:y:2020:i:5:p:2019-2133.); [NBER w23394](https://www.nber.org/papers/w23394)
- **Jensen, Kelly & Pedersen (2023).** [REP] JF 78(5):2465–2518 uses a Bayesian framework accounting for publication bias and multiple testing. Most factors replicate (a replication rate of about 82.4% vs HXZ's 35%), cluster into 13 themes, and work out-of-sample across 93 countries. Data are at jkpfactors.com. — [NBER w28432](https://www.nber.org/papers/w28432); [CBS publisher's version](https://research-api.cbs.dk/ws/portalfiles/portal/95651880/theis_ingerslev_jensen_et_al_is_there_a_replication_crisis_in_finance_publishersversion.pdf); [code](https://github.com/bkelly-lab/ReplicationCrisis)
- **Reconciling HXZ and JKP.** [INF] The two answer different questions. JKP asks "is the in-sample effect real?" (mostly yes, after shrinkage). HXZ asks whether it survives value-weighting with NYSE breakpoints (often no, especially for frictions-based signals). Neither study is net of trading costs.
- **Chen & Zimmermann, Open Source Asset Pricing.** [REP][NV] The project reproduces about 200+ published predictors. Their Critical Finance Review paper (2022, "Open Source Cross-Sectional Asset Pricing") reports that most clear predictors replicate with t-stats close to the originals. Data and code are public. — [openassetpricing.com](https://www.openassetpricing.com/); [Chen & Zimmermann 2022, CFR](https://doi.org/10.1561/104.00000112)
- **Harvey, Liu & Zhu (2016).** [REP][NV] RFS 29(1):5–68 argues that, given 300+ tested factors, a new factor should clear t > 3.0 rather than 2.0, and that many published factors are likely false discoveries. — [HLZ 2016](https://doi.org/10.1093/rfs/hhv059)
- **Novy-Marx & Velikov (2016).** [REP][NV] RFS 29(1):104–147 studies 23 anomalies with realistic effective spreads. Strategies with low turnover (below about 50% monthly one-sided) generally remain profitable after costs. High-turnover strategies, such as short-term reversal and some momentum variants, mostly do not. Buy/hold-spread cost mitigation helps the most. — [Novy-Marx & Velikov 2016](https://doi.org/10.1093/rfs/hhv063)
- **Chen & Velikov (2023).** [REP] JFQA 58(3):968–1004 studies 204 long-short anomalies after costs and post-publication decay. The average anomaly's expected return is about 4 bps/month, and the best net about 10 bps after controlling for data mining. Combination methods net about 20 bps/month. The FEDS 2020-039 working paper reported 8 bps/month. — [Fed FEDS page](https://www.federalreserve.gov/econres/feds/zeroing-in-on-the-expected-returns-of-anomalies.htm); [JFQA](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/zeroing-in-on-the-expected-returns-of-anomalies/945133D5A3ECEEAF466AEE91551FD225)
- **Active managers (SPIVA year-end 2025).** [REP] Published March 3, 2026: 79% of active US large-cap funds underperformed the S&P 500 in 2025, up from 65% in 2024. It was the fourth-worst year in 25 years of SPIVA. 55% of mid-cap and 41% of small-cap funds underperformed. The SPIVA mid-year 2026 report notes improvement versus 2025, but most managers still lagged; I did not retrieve the exact figure. — [SPIVA US Year-End 2025](https://www.spglobal.com/spdji/en/spiva/article/spiva-us-year-end-2025/); [SPIVA US Mid-Year 2026 PDF](https://www.spglobal.com/spdji/en/documents/spiva/spiva-us-mid-year-2026.pdf); [Persistence Scorecard YE2025](https://www.spglobal.com/spdji/en/documents/spiva/persistence-scorecard-year-end-2025.pdf)
- **Retail trading: US.** [REP][NV] Barber & Odean (2000, JF 55(2)) study 66,465 US discount-broker households, 1991–1996. The most active trading quintile earned 11.4% per year net, versus 16.4% for the average household and 17.9% for the market. — [Barber & Odean 2000](https://doi.org/10.1111/0022-1082.00226)
- **Retail trading: Taiwan losses.** [REP][NV] Barber, Lee, Liu & Odean (2009, RFS 22(2)) find individual investors' aggregate trading losses in Taiwan equal about 3.8 percentage points of annual return. — [BLLO 2009](https://doi.org/10.1093/rfs/hhn046)
- **Retail trading: Taiwan day traders.** [REP][NV] Barber, Lee, Liu & Odean (2014, Journal of Financial Markets, "The cross-section of speculator skill: Evidence from day trading") find less than 1% of day traders predictably earn positive abnormal returns net of fees. — [BLLO 2014](https://doi.org/10.1016/j.finmar.2013.05.006)
- **Retail trading: Brazil day traders.** [REP] Chague, De-Losso & Giovannetti ("Day Trading for a Living?," SSRN 2019/2020) study all individuals who began day trading Brazilian equity index futures in 2013–2015. Of those who persisted more than 300 days, 97% lost money, and only 1.1% earned more than the minimum wage. Versions differ slightly on the bank-teller comparison (0.5% vs 0.4%). — [EconPapers](https://econpapers.repec.org/paper/spawpaper/2019wpecon47.htm); [Bloomberg coverage](https://www.bloombergquint.com/onweb/day-traders-in-brazil-study-would-ve-done-better-with-9-to-5-job)

### Inferences
- [INF] Survivors, roughly in descending confidence for a long-only, low-turnover, large-cap implementation:
  - market beta;
  - profitability/quality (low turnover, works in large caps, fits FF5 and JKP themes);
  - value (low turnover, but weak in large caps per Israel-Moskowitz, plus a deep 2007–2020 drawdown);
  - intermediate momentum (persistent and size-independent, but moderate-to-high turnover and crash risk);
  - low-vol tilt (long-only version is a risk reducer, not a levered premium).
- [INF] Chen-Velikov's ~4–20 bps/month figures are for long-short institutional implementations. A long-only retail portfolio collects roughly the long leg only, so a smaller gross premium. It also pays different costs: often zero commission, but spreads, ETF fees and taxes. The net is likely in the same "small" range. This is a hypothesis to test in the project, not a sourced fact.
- [INF] SPIVA plus the retail-trader evidence form the strongest base-rate prior. Most active attempts, professional or retail, underperform a cheap index after costs. A personal project should use a cap-weighted index ETF as the default benchmark and judge every strategy net of costs and taxes against it.

### Gaps
- No study found that directly measures net-of-cost, long-only-only anomaly returns for retail-sized accounts with fractional shares and zero commissions.
- McLean-Pontiff figures are tagged [NV]. I did not retrieve any post-2016 update of McLean-Pontiff's decay estimate, beyond Chen-Velikov's incorporation of it.

---

## Q2. Which effects are concentrated in microcaps/illiquid stocks or the short leg (thus not usable long-only)?

### Takeaway
A large share of anomaly profits sits in microcaps, illiquid stocks and the short leg. That includes most trading-friction anomalies, PEAD after about 2006, Piotroski's F-score gains, idiosyncratic volatility, BAB's equal-weighted construction, ML-predicted returns and the size effect outside January. Exceptions where the long leg matters substantially: size (almost all long), value (about 60% long), and momentum (about half long, size-independent).

### Cited Findings
- **Trading-friction anomalies.** [REP] Hou, Xue & Zhang (2020) find 96% of trading-frictions anomalies fail once microcaps are mitigated via NYSE breakpoints and value weights. — [HXZ 2020](https://econpapers.repec.org/RePEc:oup:rfinst:v:33:y:2020:i:5:p:2019-2133.)
- **Long vs short leg by factor.** [PUB] Israel & Moskowitz (2013): long side ≈ all of size, 60% of value, 50% of momentum. The value premium is weak among the largest stocks, and momentum has no reliable relation with size. — [Israel & Moskowitz 2013](https://econpapers.repec.org/RePEc:eee:jfinec:v:108:y:2013:i:2:p:275-301)
- **Mispricing and the short leg.** [PUB][NV] Stambaugh, Yu & Yuan (2012, JFE 104(2), "The Short of It") study 11 anomalies. Profits are stronger following high investor sentiment and come primarily from the short leg, consistent with short-sale impediments. — [SYY 2012](https://doi.org/10.1016/j.jfineco.2011.12.001)
- **BAB construction.** [REP] Novy-Marx & Velikov (2022): BAB effectively equal-weights, putting about $1.05 per $1 in bottom-1%-market-cap stocks. — [NMV 2022](https://econpapers.repec.org/RePEc:eee:jfinec:v:143:y:2022:i:1:p:80-106)
- **PEAD.** [REP] Martineau (2022), per summaries: since about 2006, residual drift exists mainly in microcaps. — [Martineau 2022](https://nowpublishers.com/article/Details/CFR-0122)
- **Piotroski F-score.** [PUB][NV] Piotroski (2000): gains concentrated in small/medium, low-turnover, no-analyst-following firms. — [Piotroski 2000](https://doi.org/10.2307/2672906)
- **Machine-learning predictions.** [REP][NV] Avramov, Cheng & Metzker (2023): ML gains come from microcaps and distressed firms. — [ACM 2023](https://doi.org/10.1287/mnsc.2022.4449)
- **Momentum crashes.** [PUB][NV] Daniel & Moskowitz (2016): momentum crashes are driven by the loser (short) leg rebounding. A long-only winners portfolio still suffers, but less than the long-short. — [Daniel & Moskowitz 2016](https://doi.org/10.1016/j.jfineco.2015.12.002)
- **Idiosyncratic volatility.** [PUB][NV] Ang et al. (2006): the anomaly is "avoid high-IVOL stocks," so it is a short-leg effect; long-only can only underweight. — [AHXZ 2006](https://doi.org/10.1111/j.1540-6261.2006.00836.x)

### Inferences
- [INF] For long-only, the usable version of a short-leg anomaly is an exclusion screen: avoid junk, high IVOL, high accruals, recent issuers and lottery-like stocks. Within a large-cap universe, the benefit of exclusion is likely smaller than the published long-short spreads.
- [INF] Any backtest in the project should use NYSE-breakpoint or market-cap floors, for example excluding stocks below the 20th NYSE percentile. It should also use value-weighting or liquidity screens. Otherwise results will be dominated by untradeable microcaps, as HXZ demonstrate.

### Gaps
- No single source was found that gives long-leg vs short-leg decomposition for quality/profitability specifically. Israel-Moskowitz cover size, value and momentum only.

---

## Q3. What is credible evidence of crowding or decay?

### Takeaway
Credible decay evidence exists for several effects: post-publication average decline (McLean-Pontiff), the accruals anomaly, pairs trading, PEAD in non-microcaps, the pre-FOMC drift, the index-inclusion effect, technical rules, and post-1980s size. Direct "crowding" evidence, meaning capital inflow causing decay, is thinner and more contested. Israel-Moskowitz find little evidence that changes in trading costs or institutional/hedge-fund ownership affected size, value or momentum returns.

### Cited Findings
- **Post-publication decay.** [REP][NV] McLean & Pontiff (2016) find about 58% lower returns post-publication and about 32% attributable to publication-informed trading. They also report larger decay for anomalies with higher in-sample returns and in more liquid, easier-to-arbitrage stocks, consistent with arbitrage. — [McLean & Pontiff 2016](https://doi.org/10.1111/jofi.12365)
- **Accruals.** [REP][NV] Green, Hand & Soliman (2011) find the accruals anomaly "apparently" disappeared, coinciding with hedge-fund attention. — [GHS 2011](https://doi.org/10.1287/mnsc.1110.1310)
- **Pairs trading.** [REP] Do & Faff (2010) find pairs profits fell from about 1% per month to about 0.24% per month in 2003–2009. — [Do & Faff 2010](https://econpapers.repec.org/RePEc:taf:ufajxx:v:66:y:2010:i:4:p:83-95)
- **PEAD.** [REP] Martineau (2022) dates PEAD's disappearance in non-microcaps to about 2001–2006. — [Martineau 2022](https://nowpublishers.com/article/Details/CFR-0122)
- **Pre-FOMC drift.** [REP] Kurov, Wolfe & Gilbert (2021) find the drift disappeared after 2015, but they attribute this to reduced uncertainty rather than explicitly to crowding. — [KWG 2021](https://ideas.repec.org/a/eee/finlet/v40y2021ics1544612320315956.html)
- **Index effect.** [REP][NV] Greenwood & Sammon (2022) find the S&P 500 inclusion effect shrank to about zero. Plausible channels include better anticipation and liquidity provision by arbitrageurs. — [NBER w30748](https://www.nber.org/papers/w30748)
- **Technical rules.** [REP][NV] Sullivan, Timmermann & White (1999): BLL's best rules failed out of sample after 1986. — [STW 1999](https://doi.org/10.1111/0022-1082.00163)
- **Evidence against simple crowding.** [PUB] Israel & Moskowitz (2013) find little evidence that size, value and momentum returns were significantly affected by changes in trading costs or institutional and hedge-fund ownership over time. — [Israel & Moskowitz 2013](https://econpapers.repec.org/RePEc:eee:jfinec:v:108:y:2013:i:2:p:275-301)
- **Value spread as a crowding gauge.** [REP] During the 2007–2020 drawdown, value spreads widened to historical extremes (100th percentile per Arnott et al.). That is the opposite of what crowding into value would imply, and AQR (Israel-Laursen-Richardson) likewise argue against the "value is dead" thesis. — [Arnott et al. 2021](https://econpapers.repec.org/RePEc:taf:ufajxx:v:77:y:2021:i:1:p:44-67); [AQR](https://www.aqr.com/Insights/Research/Journal-Article/Is-Systematic-Value-Investing-Dead)
- **Comomentum.** [PUB][NV] Lou & Polk (RFS 2022, "Comomentum: Inferring Arbitrage Activity from Return Correlations") propose excess return correlation among momentum stocks as a crowding measure. High comomentum predicts lower, and subsequently reversing, momentum returns. — [Lou & Polk 2022](https://doi.org/10.1093/rfs/hhab117)
- **Anomalies in the high-liquidity era.** [REP][NV] Chordia, Subrahmanyam & Tong (2014, Journal of Accounting and Economics) find many anomaly returns attenuated in the post-decimalization, high-liquidity era (after 2001). — [CST 2014](https://doi.org/10.1016/j.jacceco.2014.06.001)

### Inferences
- [INF] The pattern across sources: effects that are cheap to arbitrage, short-horizon, event-based, and studied on liquid stocks decayed fastest (PEAD, pre-FOMC, index inclusion, pairs, accruals). Effects tied to plausible risk or limits-to-arbitrage with long, painful drawdowns (value, momentum, profitability) persisted statistically, though with lower magnitudes. Being slow and uncomfortable may be what protects a premium from being arbitraged away.
- [INF] For a retail project, "it worked in the paper" should be discounted by at least the McLean-Pontiff post-publication haircut (about half) before costs. After that, apply Novy-Marx-Velikov / Chen-Velikov style cost adjustments.

### Gaps
- The exact publication venue and year for Greenwood & Sammon ("The Disappearing Index Effect") and Lou & Polk ("Comomentum") should be confirmed. My [NV] DOIs and years for these are from prior knowledge.
- No 2024–2026 papers were retrieved on factor crowding in the ETF era, such as smart-beta flows and factor returns. This is a gap worth a dedicated search.
- The post-2020 status of momentum crashes (for example the 2020 COVID-rebound episode) was not retrieved this session.
