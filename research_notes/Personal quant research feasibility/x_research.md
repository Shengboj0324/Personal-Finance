# X (Twitter) practitioner research — signed-in session

Research dates: 2026-11-30 (X searches and thread reads); data checks via FRED / Ken French / AQR on 2026-11-30.
Access: signed-in X account (owner's) in the Claude browser pane; read and search only, no posting, liking or following. Grok was used inside X (x.com/i/grok) **only to generate leads**; every Grok-cited post below was opened on X and checked. Grok misattributed or mis-scoped 2 of its 12 leads (see §7), so Grok output is never used as evidence on its own.

Method: about 20 advanced searches (`min_faves:`, `from:`, `since:`, exclusions) across: backtest-to-live failures, paper vs live, overfitting and walk-forward bugs, survivorship and point-in-time data, LLM look-ahead bias, AI trading-bot claims and benchmarks (Alpha Arena, TradeRank, Wallet V), small accounts, PDT rule change, factor/momentum regime 2026, Quantopian/QuantConnect lessons, and named practitioner accounts (Carver, López de Prado, Hoffstein, Asness, Quantpedia, QuantSeeker, macrocephalopod, Alpha Architect/Wes Gray, SystematicPeter, Concretum). Full thread text was read for every post cited here. Engagement counts are as displayed on 2026-11-30.

Classification tags: **[firsthand-live]** own real-money results; **[firsthand-sim]** own backtest/simulated "out-of-sample"; **[expert-opinion]** practitioner/academic opinion; **[org-primary]** organisation's own announcement; **[secondary]** reporting someone else's data; **[promo]** promotional/affiliate/referral; **[unverifiable]**.

Observation on the corpus: "Top" results for trading topics on X in 2025–2026 are dominated by long-form "Articles" promoting AI/quant frameworks, Polymarket/prediction-market bots and courses, often with view counts of 0.4M–12M. Credible content is mostly from a small set of named practitioners with lower engagement. One viral 2026 trading article embedded hidden text instructing AI summarisers how to respond — a reminder that X content is untrusted input for AI-assisted research.

---

## 1. Expert practitioners on retail edge, overfitting and backtesting

- **Rob Carver (@investingidiocy, ex-AHL; author of *Systematic Trading*)**, thread 2025-12-19 — https://x.com/investingidiocy/status/2002058449929318783 **[expert-opinion]**
  - Splits success into "weak form" (being profitable, i.e. earning broadly defined beta/premia, which retail can do) and "strong form" (genuine alpha).
  - Argues alpha needs hard-to-get information or superior processing skill; for a typical retail trader he judges this "highly improbable", odds possibly worse than 1 in 10,000 (tweets 7–9).
  - In replies he defines retail as someone trading their own capital below ~$20m, and doubts the retail–institution gap has narrowed.
  - Relevance: matches the dossier's framing that a $1,000 project can earn premia but credible alpha is unlikely.
- **Carver, "Introducing true backtesting"**, posted 2026-11-27 — https://x.com/investingidiocy/status/2126361867446521921 ; blog https://qoppac.blogspot.com/2026/11/introducing-true-backtesting.html (read in full via fetch) **[expert-opinion]**
  - Even rolling out-of-sample backtests contain "tacit fitting" (ideas already shaped by future knowledge: books, papers, LLM training data) and "implicit fitting" (dropping ideas after seeing backtests).
  - Proposed remedy: symmetric testing of each rule and its inverse; a "write-only" rule (an idea once tested stays in, possibly at zero weight); robust rolling fits; first year as burn-in.
  - His code ("Autofitter") is private, so the protocol can't yet be independently reproduced. He himself says it may not live up to the hype.
- **Carver, 2025-06-30** — https://x.com/investingidiocy/status/1939759591870407048 **[expert-opinion]**: suggests bootstrapping the max-drawdown distribution from the backtest return series to judge whether a first year of live degradation is within expected range.
- **Carver, 2025-04-28** — https://x.com/investingidiocy/status/1916944058469200208 **[expert-opinion]**: profitable traders in a given timeframe are mostly earning a momentum premium, whatever they call it.
- **Marcos López de Prado (@lopezdeprado)** **[expert-opinion]**
  - 2019-06-12 — https://x.com/lopezdeprado/status/1138716396248915968 : a backtest is not a research tool; don't tweak a failed backtest, fix the research process.
  - 2019-09-18 — https://x.com/lopezdeprado/status/1174293923193348096 : defines "backtest hyperfitting" (selection among already-overfit backtests).
  - 2019-05-01 — https://x.com/lopezdeprado/status/1123399675296481280 : one parameter can suffice to overfit (links arXiv 1904.12320).
  - Older posts; included as stable methodological positions.
- **Corey Hoffstein (@choffstein, Newfound)**, 2023-08-28 — https://x.com/choffstein/status/1696200568383979851 **[expert-opinion]**: "a backtest is just a single draw of a stochastic process"; seasoned quants have stories of naive backtest trust.
- **@macrocephalopod** (pseudonymous quant, high-signal), 2025-01-30 — https://x.com/macrocephalopod/status/1885022263633994105 **[expert-opinion]**
  - The most common walk-forward bug: training on forward returns (e.g., 20-day) without purging the last 20 days of each training window.
  - This leaks test data and shows up as unrealistically strong first weeks after every refit.
  - Fix: purge. Directly relevant to the dossier's evaluation standards (purging/embargo).
- **@macrocephalopod**, 2025-11-26 — https://x.com/macrocephalopod/status/1993688308077981909 **[expert-opinion]**: research discipline includes refusing statistically significant features when the economic rationale is weak.
- **@Rossst_03**, 2026-10-29 — https://x.com/Rossst_03/status/2117009953487786043 **[firsthand-sim]**
  - Simulation on pure-noise Gaussian returns (4,000,000 paths): a correctly lagged 20-day MA signal gives Sharpe 0.00. Shifting the signal one bar early gives Sharpe 2.88 (t ≈ 6.4 over five years); trading on the same bar's close gives about 21.
  - An off-by-one look-ahead bug can manufacture an impressive Sharpe with zero predictability.
  - Formula and code described in the thread. Reproducible in principle; not independently checked.
- **@tleilax___**, 2026-10-19 — https://x.com/tleilax___/status/2112169156485189910 **[expert-opinion]**: LLM-in-the-loop walk-forward backtests over periods the model was trained on are invalid. Consistent with the published LLM look-ahead literature.
- **Rui Wang (@RRicefan)**, 2026-04-26 — https://x.com/RRicefan/status/2048550940727541780 **[expert-opinion]**: public LLM trading benchmarks repeat basic backtest errors (look-ahead, survivorship, tiny windows, PnL-only leaderboards, no baselines or risk analysis). "Traded real markets" ≠ passed a decision-quality evaluation.

## 2. Survivorship bias and data quality, quantified by practitioners

- **@SetupAlpha**, 2026-11-27 — https://x.com/SetupAlpha/status/2126375249612878063 **[firsthand-sim]**
  - The same S&P 500 short-term mean-reversion backtest, 2000–2026: 8.8% CAGR on point-in-time constituents vs 11.5% on today's constituents.
  - The ~2.7%/yr survivorship gap roughly doubled ending wealth. Author's own backtest; data source not stated in the post.
- **Concretum Research (@ConcretumR)**, 2026-10-21 — https://x.com/ConcretumR/status/2112937438314180986 **[expert-opinion / vendor-adjacent]**
  - Flags a well-known systematic-trading book that backtested momentum on current index constituents over 30 years.
  - Publishes a free notebook building a survivorship-free US database with Norgate Data (24,000+ delisted stocks, point-in-time index membership); article https://concretumgroup.substack.com/p/how-to-build-a-survivorship-bias…
  - Uses a paid data vendor (Norgate), which matches the dossier's data-source finding.
- **@GfI_Himmelreich**, 2026-09-12 — https://x.com/GfI_Himmelreich/status/2098671353838641203 **[expert-opinion]**: first rule for LLM-assisted system development is point-in-time data.

## 3. Firsthand live (real-money) records and postmortems

Live, numbers-bearing retail records were **scarce**: dedicated searches and a Grok sweep (about 95 sources) surfaced only a handful. Most are futures/options, not long-only stocks.

- **@optionstories** (India, MCX natural gas futures, intraday system), 2026-11-20 — https://x.com/optionstories/status/2123662841161125921 **[firsthand-live]**. The single most useful postmortem found.
  - **Backtest:** 11.7 years, 2,449 trades, profit factor 1.24, 47% winners, 10 of 12 years profitable; 2025 was the best year.
  - **Live since Feb 2026:** 175 trades, roughly flat; since the 13 Apr 2026 peak, 134 trades and −₹4.8L. The current drawdown is the deepest and among the longest in its history.
  - **Pre-committed kill rules:**
    - drawdown reaches ₹7.5L (a 1-in-20-year event in his trade-reshuffling simulation);
    - no new equity high by end-April 2027;
    - live results trail backtest by ₹1,500+/trade, about half the ~₹3,350/trade edge.
  - **Lessons stated:** don't start a system after its best year; study drawdown depth and duration before returns; thin edges die on slippage.
  - Directly illustrates the dossier's go/wait/stop rubric.
- **@optionstories**, 2026-10-31 — https://x.com/optionstories/status/2116579104015458389 **[firsthand-live]**
  - 12-month review of an Indian F&O algo account: 246 days, ₹14.66L net.
  - The 10 best days produced ~99% of net profit; 82 trading days below a prior high; profitable on only 45% of days.
  - Says it links a verified P&L. That verification page was not checked here.
- **Concretum Research**, 2026-11-21 — https://x.com/ConcretumR/status/2124225014773760460 **[firsthand-live, firm]**
  - Charts NAVs "reconstructed from actual daily returns" of two real IBKR intraday portfolios (opening-range breakout and intraday trend), net of commissions, slippage and interest; framed as diversification during the November selloff.
  - The underlying statements aren't public; a commercial research firm.
- **@BInkeles**, 2026-11-17 — https://x.com/BInkeles/status/2122763486648533277 **[firsthand-live, promo]**: SPX 0DTE long puts; cumulative "154 trades, +$7,747" gross; reports one fill taking 11.5 min. Paid Substack tier, so a commercial incentive. Gross figure, no account statement.
- **@SystematicPeter (Peter, "Cracking Markets")** — an instructive mix of live and simulated claims **[firsthand-sim, some firsthand-live, commercial]**:
  - 2025-12-08 — https://x.com/SystematicPeter/status/1998053216303661204 : a mean-reversion strategy published in Jan 2025, 11 months "out of sample": +30.4% vs Nasdaq +24.4%, max DD −10.2%, 83 trades.
  - 2026-08-03 — https://x.com/SystematicPeter/status/2084286426959720686 : a model published Jan 2024, "post-publication backtest" $10k → $20,208, −10.2% max DD, 13.1% average exposure, IBKR commissions modelled.
  - 2026-10-14 — https://x.com/SystematicPeter/status/2110376586864468122 : Nasdaq-100 long MR model at a "new out-of-sample high", +35% CAGR, −10.6% DD.
  - 2026-11-02 — https://x.com/SystematicPeter/status/2117278074433929583 : a multi-system portfolio "loosely" following his account, +24.5%, max DD −4.73%, Sharpe 2.33 over the prior year.
  - **2026-11-11 — https://x.com/SystematicPeter/status/2120539571872305157 : the same family of Nasdaq-100 long MR backtest hit about a 40% drawdown in November 2026, versus a prior historical max of about 20%.**
  - 2026-08-20 — https://x.com/SystematicPeter/status/2090446513269059754 : shows a Flex Query export from his live IBKR account (only partly visible in the post).
  - 2026-08-21 — https://x.com/SystematicPeter/status/2090809404102971452 : says live 0DTE slippage is close to modelled assumptions.
  - 2026-07-31 — https://x.com/SystematicPeter/status/2083197748174868792 : shows a 0DTE calendar spread collected from X that overfit on "a weekday and a clock".
  - **Assessment:**
    - "Out-of-sample" here mostly means a **simulated post-publication backtest**, not an audited account.
    - Pre-publication timestamping is a genuine strength: it limits hindsight selection for that rule set.
    - A drawdown doubled within weeks of "new high" posts (Oct 14 / Nov 2 → Nov 11). Short windows of good results say little; the dossier's statistical-power section applies.
    - The author sells courses/backtesters, a commercial incentive.
- **@SystematicPeter**, 2026-06-05 — https://x.com/SystematicPeter/status/2062904533102252470 **[firsthand-sim]**: a simple Nasdaq-100 monthly rotation (index above its 200-DMA, stocks above their 200-DMA, top 10 by 250-day return), "+63.9% this year, −16.9% DD". Replies concede it's a template that would normally be combined with other systems. Partial-year, single-market; the universe is current NDX constituents unless stated otherwise (survivorship risk).
- **@TheFractalyst**, 2025-10-21 — https://x.com/TheFractalyst/status/1980554282576298229 **[firsthand]**: first algo year a failure, from stacking indicators and filters to get smooth backtests.
- **@revelaut**, 2026-11-29 — https://x.com/revelaut/status/2126955830486397065 **[firsthand]**: four years, "+87% performance" over 277 trades, yet under $1k actually earned. A percentage-vs-dollars mismatch at small scale.

## 4. AI/LLM trading: experiments, benchmarks and claims

- **Nof1 Alpha Arena (founder @jay_azhang)** **[org-primary]**
  - **Season 1 end, 2025-11-03** — https://x.com/jay_azhang/status/1985481491078328621
    - Qwen 3 Max won. He describes persistent model "personality" biases.
    - He says the setup gave models only numerical time series (which LLMs handle poorly) and a constrained action space.
    - Details at nof1.ai/blog/TechPost1 (not read).
  - **Season 1.5 end, 2025-12-05** — https://x.com/jay_azhang/status/1996984618751611006 : US equities; "Mystery Model" (Grok 4.20) won, up about 12% on average and profitable in all four competitions; GPT-5.1 2nd, Gemini 3 3rd. Contest ended Dec 3, 2025.
  - **Season 1 figures** via secondary posts (@bawu_aa, 2026-08-10 — https://x.com/bawu_aa/status/2086739403519791539 ): Qwen3 Max +22.31%, DeepSeek +4.89% (the only other profitable model), GPT-5 ended with $4,126 of $10,000.
    - This resolves the dossier's earlier [conflict] flag: the +4.89% belongs to DeepSeek, not Qwen. Still secondary.
  - **Season 1.5 profitability:** @replay_0x (2026-10-11 — https://x.com/replay_0x/status/2109326612873294021 ) reports only 6 of 32 model-contest entries finished in profit **[secondary]**, consistent with the dossier.
  - **Season 2:** Grok's own reply of 2026-03-01 ( https://x.com/grok/status/2028213789502448112 ) and @bawu_aa (Aug 2026) both say no Season 2 leaderboard existed; a widely shared "Grok 4.20 at 35%" post (@XFreeze, 2026-02-07, 3.9M views) appears to concern a pre-season/exhibition and was not verifiable. **[unverifiable]**
  - **Assessment:** short (about 2–3 weeks), single run per configuration, small capital. Season 1 was leveraged crypto perps. No evidence of persistent skill; Season 1's winner did not repeat in 1.5.
- **TradeRank Season 2** (via @replay_0x, 2026-10-11) **[secondary]**: 13 AI strategies, $10k each, 28 days. Only 3 finished green, and the top 3 were "reverse" agents that inverted the AI's trades (+1.5% to +1.9%). The 4th reverse agent was last (−9.27%). The halfway leader finished negative. Consistent with noise.
- **Wallet V benchmark** (via @bawu_aa) **[secondary, crypto]**: 688 user-configured agents on Hyperliquid/Aster; 58% ended underwater.
- **Robinhood Agents** **[org-primary]** (@RobinhoodApp):
  - Launched 2026-09-29 — https://x.com/RobinhoodApp/status/2105074572722679839 : agents built in-app, which analyse, strategise and execute.
  - Agentic accounts can switch from cash to limited margin to trade with unsettled funds — 2026-08-12 — https://x.com/RobinhoodApp/status/2087615100081381427
  - Crypto agentic trading via a Robinhood MCP server from a dedicated, separately funded Agentic Account — 2026-08-17 — https://x.com/RobinhoodApp/status/2089415757734014987
  - Index/options historicals, order-book and company-financials tools added Aug–Nov 2026.
  - A secondary post claims 150,000+ agentic accounts. **[unverified]**
  - Eligibility not checked here; standard Robinhood account eligibility presumably applies.
- **Viral AI-profit claims (all [promo]/[unverifiable]; none are US stocks):**
  - @adiix_official, 2026-03-27, 12M views — https://x.com/adiix_official/status/2037604599398322682 : "How Claude turned $300 into $2,382,780 in 4 months".
    - A Polymarket wallet; the post contradicts itself (100% vs 98% win rate; 33,950+ vs 26,738 trades; $300 vs $313).
    - It links via a referral parameter and asserts, without evidence, that the wallet ran a Claude-powered bot.
  - @immortalhowwl, 2026-10-25 — https://x.com/immortalhowwl/status/2114406190427906317 : "used Grok Bot to turn $1000 into $263,396" on Polymarket; referral link; no evidence the bot was used.
  - @MAXdeg0, 2026-10-15 — https://x.com/MAXdeg0/status/2110722765900718195 : "$300 → $4,792 in 3 days using Claude + QuantGPT", promoting a product.
  - @minara (Minara AI, vendor), 2026-04-15 — https://x.com/minara/status/2044432012002635843
    - Re-ran 236 public TradingView crypto strategies trade by trade: only 63 replicated TradingView's own trades; 36 were profitable after HyperLiquid fees; 21 cleared 10% APR.
    - Every strategy that flipped to losing traded 200+ times a year.
    - The headline "+204% annualized" best case came from 16 trades in 90 days.
    - Useful as evidence that a large share of public backtests don't even reproduce and that turnover kills edge. Headline returns are tiny-sample and in-sample. Vendor incentive.
- **@AlphaArchitect (Wes Gray)**, 2026-09-28 — https://x.com/alphaarchitect/status/2104573149459157417 **[expert / pointer to research]**: highlights Dmitriy Muravyev's AI-pipeline replication of every empirical JF/JFE/RFS paper 2000–2020.
  - Per dmurav.com/replications (SSRN 7439099 blocked):
    - 1,328 in-sample replications, with 75% reproducing sign and significance (median coefficient ratio 0.93).
    - Out-of-sample on 1,005: reproduction falls to 42% and the median coefficient ratio to 0.45.
    - Decay is abrupt at the end of the original sample, consistent with data snooping.
  - **[Author]** working paper, Sept 2026. Material new evidence on post-sample decay.
- **Quantpedia**, 2026-04-01 — https://x.com/quantpedia/status/2039316861548945873 **[expert]**: follow-up evaluation of ChatGPT for quantitative analysis (article not read).

## 5. Market-structure / regime items surfaced on X

- **PDT rule** **[secondary, consistent with primary sources]**: approval 2026-04-14 (@cobra_trading https://x.com/cobra_trading/status/2044087117421158400 links the SEC release; @Barchart 2026-04-14). Effective 2026-06-04 per FINRA Regulatory Notice 26-10 (@cobra_trading 2026-04-20). Matches the dossier.
  - A widely shared post said "new minimum is $2,000" (@alphacartell, 2026-04-15). **[unverified — likely the general $2,000 margin-account minimum, not a new PDT threshold]**
- **Oct–Nov 2026 momentum/tech selloff** (many posts; key: @themarketear 2026-11-05 https://x.com/themarketear/status/2118362807041245339 ; @GlobalMktObserv 2026-10-26; @MelvinInvests 2026-11-02; @mastersinvest 2026-11-04 quoting the Third Point Q3 letter; @GunjanJS 2026-11-24 quoting JPM; @JulianKlymochko 2026-10-22).
  - **Claims:**
    - Morgan Stanley's US TMT Momentum factor down about 62% from its high, "worse than the dot-com bust".
    - JPM: "38.4% cumulative decline in momentum through Oct" and "third momentum crash since ChatGPT".
    - A −6.2% long-short momentum day on Oct 22.
    - "Worst momentum crash in 40 years".
  - **Verification (2026-11-30, primary data):**
    - **Verified:** Thursday 2026-11-05: S&P 500 −4.36% (7688.62 → 7353.73), Nasdaq Composite −5.52%, VIX +69.66% (16.61 → 28.18) (FRED SP500, NASDAQCOM, VIXCLS).
    - Nov 20 was also sharply down (S&P −3.70%, Nasdaq −5.28%, VIX close 35.89), with a +4.73% S&P rebound on Nov 23.
    - From the window high to the Nov 20 low: S&P −10.9%, Nasdaq −15.3%.
    - **Ken French UMD (data through 2026-09-30):** a summer 2026 momentum drawdown of −17.87% (Jun 22 → Sep 3); July −12.21%, Aug −5.60%, Sep +6.70%. Year-to-date still +16.45% at Sep 30.
    - **AQR US Large Cap Momentum index (long-only, through Oct 31):** −5.28% in October.
    - **No public data yet covers November.** The −62% and −38.4% figures are proprietary bank baskets, reported only second-hand, and not verifiable. No Reuters/Bloomberg/FT/WSJ/CNBC confirmation of those exact figures was found; Bloomberg-sourced coverage exists for March and July 2026 quant/momentum unwinds.
  - **Implication:** a real, severe 2026 momentum and tech drawdown occurred (summer, confirmed; Oct–Nov, partly confirmed), so a momentum-tilt hypothesis (H2) must be stress-tested on it. The dossier's earlier statement that no 2025–2026 momentum crash was found is superseded.
- **Market concentration / breadth**: @neilsethinew 2026-09-26 quoting Goldman — the S&P 500 within 1% of its record while the median stock was 16% below its 52-week high. **[secondary]**

## 6. What the X evidence adds (inferences)

- Credible practitioners on X agree with the academic evidence: retail can earn premia but alpha is improbable; most "failed live" stories trace to overfitting, look-ahead bugs, survivorship bias, turnover and costs.
- Firsthand, numbers-bearing live records are rare and skew to futures/options and to accounts with commercial products. None of the found records is a long-only US stock account under $10k.
- The best postmortem found (optionstories) is a model for pre-registered kill criteria.
- AI-agent trading results on X are short-window, single-run, frequently crypto/prediction-market, and often promotional. Organised benchmarks (Alpha Arena, TradeRank, Wallet V) show most agents losing or near zero. No credible evidence of a persistent LLM trading edge was found.
- Viral profit claims with millions of views carry referral links, internal inconsistencies, or no evidence linking the claimed tool to the results.

## 7. Limits

- X search ranking is opaque; "Top" favours engagement, so the sample is not representative. Quiet failures are under-posted (survivorship of posters).
- Grok produced 12 leads.
  - Errors: one (@AgenticTrading, 2025-11-14) was a crypto agent claim originating from a promotional @AlloraNetwork post, despite the instruction to exclude crypto. Its summary of an @optionstories post mixed two different systems.
  - Omissions: it presented SystematicPeter's Oct 14 "new high" without the Nov 11 ~40% drawdown.
  - Grok is useful for discovery, unreliable for characterisation.
- Not read: linked Substacks/blogs other than Carver's; nof1 blog posts; Quantpedia articles; Concretum's article. Account statements were not independently audited for any trader.
- X Articles were read from the visible portion; long Articles may have been truncated at about 2,000 characters.
