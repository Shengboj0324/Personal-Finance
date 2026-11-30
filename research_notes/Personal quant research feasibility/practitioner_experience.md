# Practitioner Experience and Public Discussion: Retail/Independent Quant Research, Systematic Investing, Financial ML, Backtesting, and Operational Lessons

Research date: 2026-11-29. Researcher notes for the report writer.

**Access and method limits (read first).**
- X/Twitter could not be read. A test fetch of an X profile page (x.com/AlphaArenaAI) returned HTTP 402. No X post is quoted or reconstructed here. Where a practitioner is known mainly through X (for example Hoffstein, Gray, pseudonymous quant accounts), only their blogs, papers or press coverage are used, and only where actually retrieved.
- A Reddit mirror (redlib) of an r/algotrading thread returned 404. Reddit material below is **search-snippet only** and flagged as such.
- Hacker News material is from **search snippets of HN mirror sites**, not full threads.
- Several numeric claims come from search-result summaries rather than full-text reads. These are flagged "(snippet)". Verify against the PDF before quoting precise figures.
- Classification tags used: **[Firsthand]** = author reports their own trading/research; **[Academic/empirical]** = peer-reviewed or working-paper evidence; **[Regulatory primary]** = official regulator document; **[Secondary/press]** = journalism or aggregator; **[Promotional]** = source with commercial incentive; **[Anonymous assertion]** = unverifiable forum claim; **[Inference]** = my conclusion.

---

## 1. What do prominent practitioner and academic voices say about backtest overfitting, ML in finance, and anomaly decay?

### Takeaway
Credible voices agree on one main point. A good-looking backtest is weak evidence, published anomalies earn far less after costs and publication than their papers suggest, and ML/LLM methods make overfitting and leakage easier. The best-documented evidence is academic (Bailey/López de Prado, Harvey-Liu-Zhu, Hou-Xue-Zhang, Chen-Velikov, Quantopian's 888-algorithm study). Practitioner essays (Asness, Carver, Longmore) add first-person accounts that match it.

### Cited Findings

**Backtest overfitting / ML fund failure (López de Prado, Bailey)**
- López de Prado's "The 10 Reasons Most Machine Learning Funds Fail" (January 2018; an earlier SSRN draft listed 7 reasons). It lists backtest overfitting from data dredging as a core pitfall. The workflow it criticizes is: run data through an ML model, backtest, and repeat until a backtest looks good. **[Academic/practitioner essay; read via summaries, not the full PDF]** — [GARP white paper listing](https://www.garp.org/white-paper/the-10-reasons-most-machine-learning-funds-fail); [Quantpedia summary](https://quantpedia.com/why-machine-learning-funds-fail/)
- Proposed remedies in that paper (per summaries): count every trial run, evaluate with a Deflated Sharpe Ratio, and use many train/test splits rather than one walk-forward path. A single walk-forward path can be unrepresentative and is itself open to overfitting. **[Summary]** — [Quantpedia](https://quantpedia.com/why-machine-learning-funds-fail/); [GARP PDF](https://www.garp.org/hubfs/Whitepapers/a1Z1W0000054x6lUAA.pdf)
- López de Prado argued on the Oxford Business Law Blog (March 2018) that a walk-forward out-of-sample label does not protect against overfitting if many variants were tried. He framed undisclosed multiple testing as a possible form of investment malpractice. **[Practitioner opinion; snippet]** — [Oxford Law blog](https://blogs.law.ox.ac.uk/business-law-blog/blog/2018/03/machine-learning-funds-and-investment-malpractice)
- Bailey, Borwein, López de Prado and Zhu show that high backtested performance is easy to reach after trying a fairly small number of strategy configurations. Bailey and López de Prado (Significance, 2021) call backtest overfitting a leading reason investment models fail. **[Academic/empirical]** — [SSRN 2507040 "Statistical Overfitting and Backtest Performance"](https://papers.ssrn.com/abstract=2507040); [Significance 2021 (OUP)](https://academic.oup.com/jrssig/article/18/6/22/7038278); [Bailey "Pseudo-mathematics and financial charlatanism" coverage, phys.org 2014](https://phys.org/news/2014-04-pseudo-mathematics-financial-charlatanism.pdf)

**Large-sample evidence on backtest versus live (Quantopian)**
- Wiecki, Campbell, Lent and Stauth (Quantopian, 2016), "All that glitters is not gold." The study covered 888 US-equity algorithms backtested 2010-2015, each with at least 6-12 months of true out-of-sample (OOS) results. Backtest Sharpe ratio predicted OOS performance with R² < 0.025. The more backtests a user ran, the larger the gap between in-sample and OOS. Choosing high in-sample Sharpe strategies could produce negative OOS Sharpe. **[Academic/empirical, platform-internal data; strong evidence on retail-style developers]** — [Quantpedia summary](https://quantpedia.com/quantopians-academic-paper-about-in-vs-out-of-sample-performance-of-trading-alg/); [CXO Advisory summary](https://www.cxoadvisory.com/big-ideas/in-sample-vs-out-of-sample-performance-of-888-trading-strategies); [Quantopian forum archive](https://quantopian-archive.netlify.app/forum/threads/q-paper-all-that-glitters-is-not-gold-comparing-backtest-and-out-of-sample-performance-on-a-large-cohort-of-trading-algorithms)
- In the same study, a model trained on 57 behavioral features of how users backtested did better (hold-out R² ≈ 0.17). A portfolio built from those predictions reached an OOS Sharpe of about 1.2. How a strategy was developed predicted more than its headline metrics did. **[Academic/empirical]** — [Quantpedia](https://quantpedia.com/quantopians-academic-paper-about-in-vs-out-of-sample-performance-of-trading-alg/)

**Multiple testing and replication of anomalies**
- Harvey, Liu and Zhu (RFS; NBER w20592): given how many factors have been tried, a new factor should clear a t-statistic of about 3.0, not 2.0. They conclude that most claimed findings in financial economics are likely false. **[Academic]** — [NBER w20592](https://www.nber.org/papers/w20592)
- Hou, Xue and Zhang, "Replicating Anomalies": of 447 anomalies, 64% were insignificant at 5% when using NYSE breakpoints and value-weighting. At t=3 the share rose to 85%. The authors read this as evidence of widespread p-hacking. **[Academic]** — [NBER w23394 PDF](https://www.nber.org/papers/w23394.pdf)
- **Contradicting/qualifying:** Chen and Zimmermann ("Open Source Cross-Sectional Asset Pricing") reproduced nearly all of 319 predictors. Their t-statistics tracked the originals closely (slope 0.88, R² 82%). They argue the pessimism of Hou-Xue-Zhang depends heavily on test design, such as microcap weighting. **[Academic]** — [Chen & Zimmermann (Critical Finance Review)](https://cfr.ivo-welch.info/published/papers/chen2021open.pdf)

**Anomaly decay after costs (Andrew Chen, Fed, with Velikov)**
- Chen and Velikov, "Zeroing In on the Expected Returns of Anomalies" (JFQA 2023, 58(3):968-1004; Fed FEDS working paper 2020-039). The published version covers 204 anomalies. After effective bid-ask spreads, post-publication decay and the post-2000s trading-technology era, the average anomaly's net expected return is about 4 bps/month. The strongest are at best about 10 bps. Combined portfolios net about 20 bps/month. The working paper (120 anomalies) said about 8 bps. The authors note that omitted costs such as price impact would likely erase what remains. **[Academic/empirical; figures from abstracts (snippet)]** — [Fed FEDS page](https://www.federalreserve.gov/econres/feds/zeroing-in-on-the-expected-returns-of-anomalies.htm); [JFQA/Cambridge](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/zeroing-in-on-the-expected-returns-of-anomalies/945133D5A3ECEEAF466AEE91551FD225)

**Market-efficiency regime commentary (Cliff Asness, AQR)**
- Asness, "The Less-Efficient Market Hypothesis" (September 2024). He argues markets have become less efficient over the roughly 34 years since his dissertation data ended. He considers index investing and ultra-low rates as causes but lands on social media and the "gamification" of trading as likely the largest. His implication is that mispricings like value spreads can get more extreme and last longer, so drawdowns in systematic strategies become "more severe and last longer." He concedes such claims are hard to test and that markets may adapt. **[Practitioner essay from someone with a commercial interest in value strategies; read via press coverage]** — [Bloomberg, 2024-09-03](https://www.bloomberg.com/news/articles/2024-09-03/cliff-asness-is-old-man-whinging-as-markets-get-less-efficient); [Morningstar Australia](https://www.morningstar.com.au/insights/stocks/254489/legendary-investor-markets-are-less-efficient-and-social-media-is-the-big-culprit); [Advisor Perspectives](https://www.advisorperspectives.com/articles/2024/09/03/cliff-asness-old-man-whinging-markets-less-efficient)

**Ernie Chan**
- In a 2009 interview, Chan warned that a model that is too sophisticated will overfit past patterns, and that bigger or more complex systems are not necessarily better. **[Practitioner opinion; dated]** — [TradingMarkets interview](https://tradingmarkets.com/?p=639749)

**LLM-specific methodological criticism (look-ahead / memorization)**
- "A Test of Lookahead Bias in LLM Forecasts" (arXiv 2512.23847, December 2025). Using a membership-inference-style test, it reports that memorization substantially inflates the apparent predictive power of LLM stock forecasts. The "lookahead propensity" measure drops to near zero right after the training cutoff. **[Academic preprint; snippet]** — [arXiv 2512.23847](https://arxiv.org/abs/2512.23847)
- "Summoning the Oracle to Slay It" (arXiv 2605.24564) calls this "parametric look-ahead bias": a model trained in 2024 already "knows" how 2018-2020 stocks moved. Its proposed decoding fix (FinCAD) reportedly cuts in-sample backtest returns on memorized dates by up to 67.1%, while 2025 OOS results are largely unchanged. **[Academic preprint; snippet]** — [arXiv 2605.24564](https://arxiv.org/abs/2605.24564)
- "Evaluating LLMs in Finance Requires Explicit Bias Consideration" (arXiv 2602.14233) reports that only 26.8% of studies at a major financial-AI conference acknowledge look-ahead bias. **[Academic preprint; snippet]** — [arXiv 2602.14233](https://arxiv.org/html/2602.14233)
- Look-Ahead-Bench (arXiv 2601.13770, January 2026) is a benchmark for look-ahead bias in point-in-time LLMs. **[Academic preprint; snippet]** — [arXiv 2601.13770](https://arxiv.org/pdf/2601.13770)

### Inferences
- **[Inference]** For an independent researcher, the most transferable lesson is from Quantopian. The number of backtests run, and the developer's behavior, predicted OOS failure better than Sharpe did. Logging every trial and applying multiple-testing corrections (Deflated Sharpe Ratio, t>3) is the cheapest defense available.
- **[Inference]** The Chen-Velikov numbers mean that a retail researcher re-implementing published equity anomalies should expect net returns of only a few bps/month before price impact. Capacity and costs, not discovery, are the binding constraint.
- **[Inference]** Any LLM-based backtest with a test period before the model's training cutoff should be treated as contaminated by default.
- **[Inference]** The replication debate (HXZ vs. Chen-Zimmermann) is about whether results hold under different weighting and breakpoint choices. Both sides agree that implementation choices decide the outcome, so a retail replication has to state those choices.

### Gaps
- McLean and Pontiff (2016) post-publication decay (about 32-58% decline) was not retrieved in this session. Cite it only after verifying.
- Wes Gray/Alpha Architect, Corey Hoffstein (Flirting with Models), Euan Sinclair, Jonathan Kinlay, Kevin Davey and Quantpedia's own retail posts were not retrieved. One search for Hoffstein/Davey returned nothing relevant. Their X posts were not accessible. No claims are attributed to them here.
- The full text of López de Prado's 10-reasons paper was not read. The list of pitfalls is from summaries.
- Top Traders Unplugged and Flirting with Models episodes were not retrieved or transcribed.

---

## 2. What do retail and independent practitioners report from live trading: postmortems, paper-vs-live divergence, abandoned approaches, small-account constraints?

### Takeaway
First-person accounts repeat the same causes: overfitted parameter tuning, ignored costs and slippage, sizing bugs, regime-dependent premises (for example "currencies trend"), and survivorship in who posts. The best-documented independent practitioner, Robert Carver, shows that small futures accounts lose meaningful Sharpe to contract rounding. He also publicly disclosed that a new method "didn't work" as hoped when it went live. Forum material is mostly anecdote with strong survivorship bias.

### Cited Findings

**Robert Carver (qoppac blog; ex-AHL; self-employed systematic futures trader) [Firsthand + backtest]**
- In his 2021 small-account series, contract rounding costs about 0.1 Sharpe at a $100K account and about 0.3 Sharpe at $50K, relative to ideal fractional positions. At $50K, correlation between optimized and ideal returns falls to 0.86 (0.94 at $100K). He says a full-size version of his 100+ instrument portfolio would need "tens of millions of dollars." — [qoppac 2021 archive](https://qoppac.blogspot.com/2021/)
- His "dynamic optimisation" (greedy algorithm) held about 6 instruments on average, out of a 45-instrument universe at $100K. The first version traded too much, and he added buffering and shrinkage. In the revised backtest, costs were about 1.7%/year versus about 1.45% for a static benchmark. Net Sharpe was 1.287 vs. 1.275 and turnover 51.1x vs. 37.5x per year, so the net improvement was marginal. — [qoppac 2021 archive](https://qoppac.blogspot.com/2021/)
- Live disclosure: he put the method into production in October 2021. In a 22 Oct 2021 update he wrote it "didn't work, at least not as well as I'd hoped." He then revised it, and it went live again around November 2021. His earlier system ran 2013 to early 2021. A 6 Dec 2021 postscript compares backtest with live results, but only as a chart I could not read. **[Firsthand; unusually transparent]** — [qoppac 2021 archive](https://qoppac.blogspot.com/2021/)
- Carver is also a long-running poster on Elite Trader as "globalarbtrader," including the long "Fully automated futures trading" thread. **[Firsthand forum; not read in full]** — [Elite Trader profile](https://elitetrader.com/et/members/globalarbtrader.487113/about); [thread](https://www.elitetrader.com/et/threads/fully-automated-futures-trading.289589/page-89)

**Kris Longmore (Robot Wealth / Edge Alchemy) [Firsthand postmortem]**
- "Portrait of the Trader as a Young Optimiser" (28 Dec 2025). Longmore spent weeks tuning stops, targets and filters on an FX breakout system until the equity curve looked good. He concludes "Backtesting is not research." A sizing bug made positions about 10x the intended size, and he kept them after early gains. The system made money for about four months, then gave it back over the next four, and he switched it off. He later found almost no persistence (autocorrelation) in dollar returns, so his "currencies trend" premise was false. Early gains reflected a dollar trend, not an edge. His prescription is to test what must be true for a strategy to work, size conservatively, and not treat short-run P&L as feedback on skill. **[Firsthand; author runs a paid trading-education community, so there is a mild commercial incentive, but the post is self-critical]** — [Edge Alchemy](https://edgealchemy.robotwealth.com/p/portrait-of-the-trader-as-a-young)

**Reddit r/algotrading [Anonymous assertion; snippet only]**
- Thread "I made and lost over $500k algo-trading" (r/algotrading, about 24 Mar 2025). The snippet says the strategy was backtested over 3 years and live results roughly matched the backtest during the live period. The causes of the loss are not in the snippet, and the mirror returned 404. **Do not characterize further.** — [redlib mirror (404 on fetch)](https://redlib.astrial.org/r/algotrading/comments/1jj15c5/i_made_and_lost_over_500k_algotrading/mjk2jn2)
- A June 2023 thread asked "What algo trading lesson have you learned the hard way" (snippet; not read). — [mirror](https://axebps-redlib.hf.space/r/algotrading/comments/146nvvu/what_algo_trading_lesson_have_you_learned_the)
- One blog reports that a Reddit post showing a Sharpe 7.78 forex backtest drew commenters asking for live results. **[Secondary; snippet]** — [DEV Community](https://dev.to/maymay5692/why-your-backtest-lies-i-got-491-returns-in-testing-then-broke-even-in-production-62a)

**Small-blog postmortems (DEV Community) [Firsthand, tiny capital, unverified]**
- One author reports backtest returns of 491% that broke even in production. The causes given were zero slippage in the backtest versus about 0.05-0.3% live, and live returns about half of backtest in a $33 test account. — [DEV: "Why your backtest lies"](https://dev.to/maymay5692/why-your-backtest-lies-i-got-491-returns-in-testing-then-broke-even-in-production-62a)
- Other self-reported postmortems: "every trade lost money" (Python crypto bot); "I lost 80% on my trading bot"; going live with no paper-trading step and losing 16% of $500 in a day. — [DEV: every trade lost](https://dev.to/maymay5692/-i-built-a-crypto-trading-bot-in-python-every-trade-lost-money-21em); [DEV: lost 80%](https://dev.to/gilbran_laureano_fa15b79e/i-lost-80-on-my-trading-bot-heres-what-i-rebuilt-2m51); [DEV: ML crypto bot lessons](https://dev.to/tildalice/my-ml-crypto-trading-bot-lost-money-2-hard-lessons-5e6a)
- A trading podcast argues the main reason live results trail backtests is missing a few large profitable trades. **[Opinion; snippet]** — [Line Your Own Pockets podcast](https://share.transistor.fm/s/1e950761)

**Hacker News [Anonymous assertion; mirror snippets]**
- 2012 thread on "How I made $500k with machine learning and HFT." Commenters raised survivorship bias (people who lost money don't blog about it). One argued that if many people lose small sums searching for such biases, the expected return of the search may be zero or negative. — [HN item 4748624 (via mirror)](https://home5.southeastasia.cloudapp.azure.com/item?id=4748624)
- In a later thread, a self-described former HFT employee said retail attempts to copy institutional-style trading are hard work for little return. — [HN (via Brian Lovin mirror)](https://brianlovin.com/hn/34766728)
- **Unverified statistic to avoid:** a vendor blog claims 70-80% of retail algo traders deplete their capital within 12 months, citing Interactive Brokers data. No primary source was found. **[Promotional; unverified]** — [Pineify](https://pineify.app/algorithmic-trading/is-algorithmic-trading-profitable)

### Inferences
- **[Inference]** The most credible retail-relevant postmortems come from people who publish details, code or numbers (Carver, Longmore). Anonymous forum "I made/lost $X" posts can't be verified and are shaped by who chooses to post.
- **[Inference]** Small-capital constraints are structural, not psychological. In futures, contract granularity cuts Sharpe at sub-$100K. Tiny-account bot experiments ($33-$500) say little about strategy edge, because fixed costs and minimum tick/lot sizes dominate.
- **[Inference]** The repeated causes (costs, slippage, sizing bugs, an untested premise, regime luck) point to operational controls: a paper-trading stage, position-size assertions, and cost-realistic backtests.

### Gaps
- No full r/algotrading thread or annual r/algotrading survey could be read. Reddit mirrors failed or were snippet-only.
- No systematic broker or regulatory dataset on retail *algorithmic* trader outcomes was found. The often-cited 70-80% loss figure has no traceable source.
- QuantConnect forum, Wilmott and Quantocracy aggregations were not retrieved.
- The live-vs-backtest chart in Carver's 6 Dec 2021 postscript was not readable.

---

## 3. How should claimed-profit content (Alpha Arena, LLM bots, AI trading promotions) be evaluated?

### Takeaway
Alpha Arena (Nof1, late 2025) is the most-discussed "LLM trades real money" event. It was live, but tiny ($10K per model), very short (about 17 days), on leveraged crypto perpetuals, with one run per model. The organizer itself warned the results may reflect luck. Reported returns conflict across secondary sources. It provides no evidence of a durable edge. If anything, later seasons with US equities point to fee and leverage drag across most entries.

### Cited Findings

**Alpha Arena Season 1 (crypto perps on Hyperliquid, about 17/18 Oct – 3 Nov 2025)**
- Setup: six frontier LLMs (Qwen 3 Max, DeepSeek V3.1, GPT-5, Gemini 2.5 Pro, Claude Sonnet 4.5, Grok 4). Each got $10,000 to trade crypto perpetuals on Hyperliquid with no human intervention. **[Secondary/press]** — [GNcrypto](https://www.gncrypto.news/news/qwen-wins-alpha-arena-season-1-with-22-percent-returns/); [Decrypt](https://decrypt.co/345006/ai-crypto-trading-showdown-deepseek-grok-winning-gemini-implodes?amp=1); [SCMP](https://www.scmp.com/tech/tech-trends/article/3329784/deepseek-outperforms-ai-rivals-real-money-real-market-crypto-showdown)
- Reported results: Qwen 3 Max won at about +22.3%, DeepSeek V3.1 was second with a small gain (+4.89% in one report), and the four US models lost money. GPT-5 was worst at about −62.66%. **[Secondary/press]** — [GNcrypto](https://www.gncrypto.news/news/qwen-wins-alpha-arena-season-1-with-22-percent-returns/); [Forklog](https://forklog.com/en/four-out-of-six-ai-models-suffer-losses-in-trading-tournament/); [Jiemian](https://en.jiemian.com/article/13592098.html)
- **Conflict:** another secondary analysis shows Qwen at +4.89% with the other five at losses and the field down about 28%. Moby says Nof1's live pages don't publish Season 1 ending balances. Figures are therefore secondhand and inconsistent. — [Moby explainer](https://moby.win/learn/alpha-arena/); [Datawallet](https://www.datawallet.com/crypto/alpha-arena-nof1-ai-explained)
- The organizer's own caveat, as reported: Nof1 said early results "may be the result of luck." It cited prompt bias, small samples, lack of statistical rigor and a short window, and said one run should not crown a best trading model. **[Organizer statement via secondary sources; Nof1 blog URL returned 404]** — [GNcrypto](https://www.gncrypto.news/news/qwen-wins-alpha-arena-season-1-with-22-percent-returns/); [Moby](https://moby.win/learn/alpha-arena/)
- Commentators attributed losses to heavy leverage and erratic strategy switching. **[Secondary]** — [Moby](https://moby.win/learn/alpha-arena/); [Towards AI (member-only; title only)](https://pub.towardsai.net/six-frontier-ai-models-traded-60-000-in-real-money-for-17-days-the-leaderboard-lied-to-everyone-9f73591a8d4b)

**Alpha Arena Season 1.5 (US equities, 20 Nov – 3 Dec 2025)**
- Fees from leveraged equity turnover were a major drag. One analysis reports only 6 of 32 entries finished positive, and Qwen 3 Max lost in all four Season 1.5 competitions. So the Season 1 winner did not repeat. **[Secondary; snippet]** — [Moby: AI trading competitions](https://moby.win/learn/ai-trading-competitions/); [80eight blog](https://80eight.io/blog/it-turns-out-ai-trading-bots-behave-just-like-humans---they-lose-mostly)
- Forklog reports Grok 4.2 won a later tournament. Season and dates were not confirmed. **[Secondary; unverified]** — [Forklog](https://forklog.com/en/ai-model-grok-4-2-triumphs-in-trading-tournament/amp)

**Evaluation against the requested criteria [Inference applied to the sources above]**
- *Live vs. simulated vs. selective:* live, with real money, but one run per model. Leaderboards were widely recirculated by promoters, which creates a selection effect.
- *Period and capital:* about 17 days, $10K per model ($60K total). Far too short for statistical significance.
- *Drawdowns, leverage, turnover:* high leverage on perps; outcomes ranged from about +22% to about −63% within weeks. That spread is consistent with leveraged noise.
- *Fees, slippage, financing:* fees were flagged as material, especially in equities (S1.5). Perp funding was not reported.
- *Survivorship:* the winner failed to repeat in S1.5.
- *Code and data:* prompts and model outputs were partly public via the Nof1 site. Full reproducibility was not verified.
- *Commercial incentives:* Nof1 is a startup building on the attention. Many "explainers" come from crypto exchanges, copy-trading or bot vendors (Moby, Thor Trade Copier, Datawallet) with an interest in AI-trading hype. **[Promotional context]** — [Thor Trade Copier blog](https://thortradecopier.com/blog/can-chatgpt-trade-for-you)

### Inferences
- **[Inference]** Alpha Arena is better read as an entertainment and behavioral benchmark, showing how LLMs handle leverage and risk, than as evidence of edge. Its own organizer said as much.
- **[Inference]** Combined with the look-ahead papers in §1, the evidence for "LLMs can trade profitably" is currently weak both live (short, noisy contests) and in backtests (leakage).

### Gaps
- Nof1's primary Season 1 and 1.5 write-ups could not be fetched (nof1.ai/blog returned 404), so exact final balances, trade counts and fee totals are not confirmed from the primary source.
- Specific AI-bot or copy-trading promotions with verifiable track records (for example myfxbook-style audits) were not examined.
- No independent audit of any "LLM bot made X%" social-media claim was found.

---

## 4. What have regulators warned about, and what enforcement exists on AI trading bots, AI-washing and finfluencers?

### Takeaway
US regulators (SEC, FINRA, NASAA, CFTC) issued coordinated warnings in January 2024 that AI-branded trading bots and signal services are a common fraud vector. Social-media promotion is named as a red flag. The SEC's first "AI-washing" cases (March 2024) were small settled penalties against advisers who overstated their AI use. The December 2022 influencer pump-and-dump case shows finfluencer manipulation at scale.

### Cited Findings
- **CFTC Customer Advisory, "AI Won't Turn Trading Bots into Money Machines" (25 Jan 2024, Release 8854-24).** It warns that fraudsters use public interest in AI to sell automated trading algorithms, signal services and crypto-arbitrage schemes promising unrealistic or guaranteed returns. It states that AI cannot predict the future, urges skepticism toward social-media influencers and online strangers promoting AI hype, and advises background checks. **[Regulatory primary]** — [CFTC advisory](https://www.cftc.gov/LearnandProtect/AdvisoriesAndArticles/AITradingBots.html); [CFTC press release 8854-24](https://www.cftc.gov/PressRoom/PressReleases/8854-24)
- A later CFTC advisory (about March 2025) addresses generative-AI-enabled fraud, such as convincing synthetic content. **[Regulatory primary; seen as snippet only; exact release number not confirmed]** — [CFTC node 254726](https://cftc.gov/node/254726)
- **Joint SEC (OIEA) / NASAA / FINRA Investor Alert, "Artificial Intelligence (AI) and Investment Fraud" (January 2024).** It reports an increase in frauds claiming AI use. Red flags include unregistered platforms selling AI trading systems with guaranteed returns, and deepfake audio/video. It says celebrity or social-media endorsement does not make an investment legitimate, and cross-references NASAA's finfluencer alert. **[Regulatory primary]** — [Investor.gov alert](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-alerts/artificial-intelligence-ai-and-investment-fraud-investor-alert); [FINRA version](https://www.finra.org/investors/insights/artificial-intelligence-and-investment-fraud); [NASAA](https://www.nasaa.org/70780/nasaa-investor-alert-artificial-intelligence-and-investment-fraud/)
- FINRA (October 2024) reported bad actors using generative-AI synthetic media in "investment club" scams. **[Regulatory primary; snippet]** — [FINRA tip document PDF](https://www.finra.org/sites/default/files/2024-10/tip_document_101624.pdf)
- **SEC AI-washing settlements (18 March 2024, Press Release 2024-36).**
  - *Delphia (USA) Inc.* (Toronto): from 2019 to 2023 it made false statements in SEC filings, a press release and its website about using AI/ML on client data, capabilities it did not have. Marketing Rule violation. $225,000 penalty.
  - *Global Predictions Inc.* (San Francisco): in 2023 it made false AI claims on its website and social media, including calling itself the "first regulated AI financial advisor." It also falsely claimed to offer tax-loss harvesting and used an impermissible hedge clause. $175,000 penalty.
  - Both settled without admitting or denying, were censured and received cease-and-desist orders. Chair Gensler: "Such AI washing hurts investors." **[Regulatory primary]** — [SEC press release 2024-36](https://www.sec.gov/newsroom/press-releases/2024-36); legal analysis: [Harvard Law Forum](https://corpgov.law.harvard.edu/2024/04/18/decoding-the-secs-first-ai-washing-enforcement-actions); [Morgan Lewis](https://www.morganlewis.com/pubs/2024/03/sec-charges-investment-advisers-with-making-false-and-misleading-statements-about-their-use-of-ai)
- **SEC v. social-media influencers (14 Dec 2022, Press Release 2022-221; LR-25591).** The SEC alleged a roughly $100M pump-and-dump. Defendants presented themselves as successful traders to their followers on Twitter and Discord (reportedly 2M+ combined), promoted mostly penny stocks and sold into the rallies. Seven were charged with securities fraud and an eighth with aiding and abetting, with parallel DOJ criminal charges. NBC issued a correction on the count. **[Regulatory primary + press]** — [SEC press release 2022-221](https://www.sec.gov/news/press-release/2022-221); [SEC LR-25591](https://www.sec.gov/litigation/litreleases/lr-25591); [CNBC](https://www.cnbc.com/2022/12/14/sec-charges-social-media-influencers-in-alleged-100-million-fraud-scheme.html); [NBC (with correction)](https://www.nbcnews.com/tech/tech-news/sec-says-social-media-influencers-used-twitter-discord-manipulate-stoc-rcna61673)

### Inferences
- **[Inference]** The AI-washing penalties were small, around $0.4M combined. Their importance is as precedent: AI claims in adviser marketing fall under the Marketing Rule's substantiation requirement. For a reader judging vendors, "AI-driven" marketing claims carry no evidential weight.
- **[Inference]** The regulators' warning signs (guaranteed returns, influencer promotion, unregistered platforms, urgency) describe much of the AI trading-bot content circulating after Alpha Arena.

### Gaps
- Outcomes of the 2022 influencer criminal case were not retrieved. Per later reporting not checked here, the case may have been dismissed or narrowed, so verify before stating a result.
- Any 2025-2026 SEC AI-washing cases after March 2024 (for example against non-advisers or startups) were not retrieved.
- The NASAA finfluencer alert text was not read.

---

## 5. What does academic evidence say about the quality of signals from finfluencers and social media?

### Takeaway
The best academic evidence says that, on average, social-media stock advice is worthless or harmful. Most finfluencers are "antiskilled," followers flow toward the worst ones, and echo-chamber beliefs predict lower returns. Fading them earns more than following them.

### Cited Findings
- **Kakhbod, Kazempour, Livdan and Schürhoff, "Finfluencers"** (SFI Research Paper 23-30, 2023; CEPR DP 20204; AEA 2025 session). A mixture model on StockTwits-type tweets classifies about 28% of finfluencers as skilled, 16% unskilled and 56% antiskilled. Following the antiskilled yields about −2.3% monthly abnormal returns. Skilled finfluencers have fewer followers than unskilled or antiskilled ones, out-of-sample as well. Less-skilled finfluencers are more engaging and post overly optimistic tweets that precede reversals. A contrarian strategy earns about 1.2%/month OOS (before costs; this is not verified as net). The AEA 2025 slides give 29/16/55%, so shares vary by version. **[Academic/empirical; read via abstract/summary]** — [SFI N°23-30](https://www.sfi.ch/en/publications/n-23-30-finfluencers); [SFI news summary](https://www.sfi.ch/en/about-us/news/finfluencers-under-the-microscope-advice-vs.-entertainment); [CEPR DP 20204 (IDEAS)](https://ideas.repec.org/p/cpr/ceprdp/20204.html); [AEA 2025 program](https://www.aeaweb.org/conference/2025/program/paper/i3ry3n4t)
- **Cookson, Engelberg and Mullins, "Echo Chambers"** (Review of Financial Studies, 2023, 36(2):450-500). Using StockTwits, self-described bulls are 5x more likely than bears to follow a user who is bullish on the same stock. Echo chambers exist even among professionals. Bullish (bearish) posts are associated with about 1.9% lower (higher) abnormal returns over the next 5 trading days. Echo-chamber beliefs are linked to lower ex-post returns, more siloed information and more trading volume. **[Academic/empirical; snippet]** — [Working paper PDF (UCSD)](https://rady.ucsd.edu/faculty/directory/engelberg/pub/portfolios/ECHO_CHAMBERS.pdf); [RFS citation (IDEAS)](https://ideas.repec.org/a/oup/rfinst/v36y2023i2p450-500..html)
- **Cookson, Lu, Mullins and Niessner, "The Social Signal"** (working paper; AEA 2024). Across Twitter, StockTwits and Seeking Alpha, aggregate *sentiment* predicts positive next-day returns while *attention* predicts negative next-day returns. Aggregate signals are not uniformly useless, but the effects are very short-horizon. **[Academic working paper; snippet]** — [AEA 2024 program](https://aeaweb.org/conference/2024/program/paper/EB9zskn5)
- Asness's 2024 essay (§1) argues from practice that social media has made markets less efficient. This is opinion, not a test. **[Practitioner opinion]** — [Bloomberg](https://www.bloomberg.com/news/articles/2024-09-03/cliff-asness-is-old-man-whinging-as-markets-get-less-efficient)

### Inferences
- **[Inference]** Popularity is negatively related to skill (Kakhbod et al.), so follower counts and engagement on X or YouTube should be read as a weak *negative* credibility signal, which supports the brief's constraint.
- **[Inference]** The contrarian and next-day sentiment results are gross, short-horizon effects in a data-mined literature (§1). A retail trader trying to harvest them would face the cost problem Chen-Velikov documents.

### Gaps
- No WallStreetBets-specific study (for example on the returns of "due diligence" posts) was retrieved. A search found nothing, so no WSB claims are made here.
- Whether the Kakhbod contrarian return survives transaction costs was not confirmed.
- Studies of YouTube/TikTok finfluencers and of copy-trading platform outcomes (eToro and similar) were not retrieved.
