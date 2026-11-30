# Small-Capital Quant Research Earns Knowledge, Not Hardware

*Research dossier. Research date: 2026-11-29; updated 2026-11-30 with a signed-in X review (Section 6), the verified 2026 momentum drawdown (Sections 2 and 5), and Robinhood Agents (Sections 5 and 7). Phase: research only. No implementation, purchases, accounts or trades were made or are proposed here. US jurisdiction is a working assumption. The person's age is unknown, so adult and minor paths are both covered. Nothing in this dossier is personalized investment advice or a buy/sell instruction. Every computed dollar or percentage outcome is illustrative arithmetic on stated assumptions, not a forecast.*

**A personal research process that is reproducible and grounded in evidence can be run with ~$1,000 of proposed capital and the existing M4 Max laptop. The evidence does not support the hypothesis that it will produce net profits large enough to pay for better computing infrastructure.** The process can credibly do three things:

- turn published findings into testable hypotheses;
- falsify weak ideas cheaply on free data;
- control losses through diversification, low turnover and cost discipline.

At this scale it cannot credibly show excess return that comes from the strategy itself, and four facts explain why:

- **Published anomalies net almost nothing after costs.** After trading costs and post-publication decay, the average published long-short equity anomaly nets about **4 basis points per month**, and well-built combinations about 20 ([Chen & Velikov, JFQA 2023](https://www.federalreserve.gov/econres/feds/zeroing-in-on-the-expected-returns-of-anomalies.htm)).
- **Professionals mostly lose to the index.** **79% of active US large-cap funds trailed the S&P 500 in 2025** ([SPIVA Year-End 2025](https://www.spglobal.com/spdji/en/spiva/article/spiva-us-year-end-2025/)).
- **Testing a modest edge takes decades.** Telling a Sharpe ratio of 0.3–0.5 apart from zero takes roughly **17–45 years** of data under textbook assumptions ([Lo 2002](https://doi.org/10.2469/faj.v58.n4.2453)).
- **The dollar arithmetic decides it:**
  - a 10% annual excess return on $1,000 is $100;
  - 3-month T-bills yielded about 4.16% on 2026-11-25, roughly $41.60 a year with no equity risk ([FRED DTB3](https://fred.stlouisfed.org/series/DTB3));
  - a single $30/month data plan costs 36% of capital per year;
  - paying for a $3,000 machine within a year needs **+300% on $1,000**, or roughly **$30,000–$150,000 of capital earning a 2–10% edge**.

Profitability is best treated as a falsifiable hypothesis on a horizon of a decade or more, tested on paper, with the decision about the capital itself kept separate. Any hardware purchase should be justified by measured research bottlenecks, not expected trading profits. Laptop 1's binding bottleneck today is **~38 GB of free disk**, not compute.

These conclusions depend on several unknowns: investment horizon, liquidity needs, loss tolerance, research time, residence and age. An adult US resident can eventually use brokerage paper-trading and live APIs. A minor can do all of the research but can invest only through custodial or teen accounts that an adult controls. This dossier treats those as eligibility limits to respect, not obstacles to work around.

### Bottom-line assessment by sub-question

| Question in the brief | Assessment | Basis and confidence |
|---|---|---|
| Can the process **identify investment opportunities**? | **Yes, as hypotheses.** Several families have long published records: profitability/quality, value, intermediate momentum, low-volatility tilts, long-only trend/cash overlays and filing-text change. | High confidence that the effects existed in sample. Low-to-moderate confidence that they survive costs for a long-only, large-cap portfolio. |
| Can it **improve risk-adjusted returns** versus a 0.03% index fund? | **Unproven.** No credible evidence was found that a personal process does this net of costs at $1,000. The most likely honest result of any test is "inconclusive". | Strong evidence on base rates (SPIVA, retail-trading studies). Strong evidence on statistical power limits. |
| Can it **control losses**? | **Partly.** Losses can be bounded by design: diversification, cash allocation, no leverage, low turnover. Every such control lowers expected return, and drawdowns at the level of the whole market remain. | Strong evidence on costs and turnover. Mixed evidence that timing overlays improve outcomes rather than only reduce exposure. |
| Can it **generate net profits** beyond a passive benchmark? | **Not supported.** Expected excess dollars are small, and noise swamps them. | Published decay and cost evidence, plus illustrative arithmetic. |
| Can profits **fund better computing**? | **Implausible from $1,000.** It would need +300% to +500% returns, or 30–250 times more capital at plausible edges. | Illustrative arithmetic only. The $3,000–$5,000 target is an assumption. |

### How to read the evidence labels

Bracketed tags mark the epistemic status of claims:

- **[Fact]**: verified against an official or primary page during the research session. **[Fact-local]** marks laptop 1 specifications read directly from the machine (read-only) during this session.
- **[Pub]**: a peer-reviewed published finding.
- **[Author]**: an author-reported result, meaning a working paper, preprint, vendor claim or self-reported track record without independent replication.
- **[Anecdote]**: a forum post, press or promotional claim that cannot be verified.
- **[Assumption]**: a premise this report adopts.
- **[Inference]**: a conclusion drawn by the research team or this report.

Verification flags carried over from the research notes:

- **[NV]**: the citation is real, but the specific figure was not re-checked against the full text in the session. Verify before quoting.
- **[snippet]**: seen only in search-result extracts.
- **[agg]**: a price aggregator or third-party figure.
- **[secondary]**: a secondary source reporting a primary fact.
- **[conflict]**: sources disagree.

**Wherever a claimed advantage has no credible supporting evidence, this dossier says so explicitly.**

---

## 1. Six activities, one budget: what $1,000 and a laptop can actually test

### The activities differ more in what they require than in what they promise

"Personal quant research" bundles six activities with very different feasibility profiles. The table separates them, because the economic case for each differs by orders of magnitude.

| Activity | What it means here | Feasible with ~$1,000 + laptop 1? | What it would additionally need | State of evidence |
|---|---|---|---|---|
| **Long-term investing** | Buying and holding broad, low-cost diversified funds for years | **Yes, mechanically.** A total-market ETF at 0.03% costs about $0.30/yr per $1,000 ([Motley Fool, Aug 2026](https://www.fool.com/coverage/etfs/2026/08/11/itot-vs-vti-how-these-low-cost-total-stock-market-etfs-stack-up-for-investors/)) [secondary] | A multi-year horizon, tolerance for drawdowns like 2000–02, and an eligible (adult or custodial) account | Strong long-run evidence, with a single-country survivorship caveat ([Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html); [UBS GIRY 2026](https://www.ubs.com/global/en/investment-bank/insights-and-data/articles/global-investment-returns-yearbook-2026.html)) |
| **Systematic portfolio management** | Rules for allocating and rebalancing among a few ETFs and cash | **Yes.** Research and paper simulation are fully feasible on free data | Little. Overlays need correctly matched benchmarks | Naive 1/N is hard to beat out of sample ([DeMiguel et al. 2009](https://doi.org/10.1093/rfs/hhm075)) [Pub][NV]. Timing overlays are contested (Section 2) |
| **Quantitative stock selection** | Ranking individual stocks on characteristics and holding 20–50+ names | **Research: partly.** Free prices carry survivorship bias. **Holding:** only with fractional shares, at $20–$50 per position | Survivorship-free prices (Norgate Platinum $630/yr, 63% of capital) or reliance on academic factor files; point-in-time fundamentals | Strong in sample. Net long-only large-cap premia are small (Section 2) |
| **Discretionary analysis** | Reading filings and judging individual businesses | **Yes.** SEC EDGAR is free ([SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)) [Fact]. Time-intensive | Time | **No credible evidence of an edge for individuals.** Base rates are negative ([SPIVA](https://www.spglobal.com/spdji/en/spiva/article/spiva-us-year-end-2025/); [Barras et al. 2010](https://doi.org/10.1111/j.1540-6261.2009.01527.x)) |
| **Short-horizon trading** | Holding periods from intraday to days, with high turnover | **Not economically feasible** | Real-time consolidated data at $99–$199/month (119–239% of capital per year), an always-on host, and adult margin eligibility | Strongly negative for retail: fewer than 1% of Taiwanese day traders predictably earn net abnormal returns ([Barber et al. 2014](https://doi.org/10.1016/j.finmar.2013.05.006)) [Pub][NV]; 97% of persistent Brazilian day traders lost money ([Chague et al.](https://econpapers.repec.org/paper/spawpaper/2019wpecon47.htm)) |
| **AI-assisted research** | LLMs for extraction, summarization and coding; ML models as signal features | **Yes, for productivity.** 7–32B 4-bit models fit in memory but strain disk | An inference runtime (not installed) or small API spend | Productivity gains are plausible. **Return-prediction evidence is weak or contaminated by look-ahead** (Section 3) |

### Minimizing losses and maximizing returns pull in opposite directions

The brief asks for both "control losses" and "maximize returns". The historical record shows why these goals compete rather than combine.

- **Cash has the lowest chance of nominal loss and the lowest return.** 3-month T-bills compounded about **3.37% per year from 1928 to 2025**.
- **Equities compounded far more but lost money often.** The S&P 500 with dividends compounded about **10.02%** over the same period, but lost money in **26 of 98 calendar years**. It fell **36.55% in 2008**, and about **37.4% cumulatively over 2000–02** ([Damodaran histretSP, updated Jan 5 2026](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html)) [Fact].
- **Horizon changes the probability of loss.** In overlapping calendar-year windows of US history, the share of windows with a nominal loss falls with horizon (computed from Damodaran's series, ILLUSTRATIVE; nominal, US-only, calendar-year marks that understate intra-year drawdowns):

| Horizon | Windows with a nominal loss | Worst cumulative result |
|---|---|---|
| 1 year | 26.5% | −43.8% |
| 10 years | 5.6% | — |
| 20 years | 0% | — |

That pattern reflects one historically successful country and is not a guarantee.

Every common loss-control tool buys lower drawdowns with lower expected return or added complexity:

- **Trend or cash overlays** switch out of equities.
- **Volatility targeting without leverage** can only scale exposure down.
- **Risk parity** reaches its historical return targets only with leverage, which this project's constraints rule out ([Asness, Frazzini & Pedersen 2012](https://doi.org/10.2469/faj.v68.n1.1)) [Pub][NV].

The coherent formal objective is therefore not "maximize return and minimize loss". It is **"maximize expected net return subject to a pre-stated limit on drawdown and probability of loss over a stated horizon."** That limit is a personal input this dossier does not have.

The trade-offs across all eight dimensions follow the same logic. In each case below, the first item usually costs the second:

- higher expected return costs higher volatility and drawdown;
- greater liquidity (holding cash) costs return;
- higher turnover (faster signals) costs spreads, short-term taxes and wash-sale complications;
- more complexity costs research time and operating expense, which at $1,000 dominate everything else (Section 9).

### Six distinctions that keep the profitability question honest

1. **Investment capital is not development expense.** The $1,000 is capital at risk. Data, compute, software and time are operating expenses. A process can preserve capital while losing money overall once expenses are counted. "Funding hardware from profits" requires net excess return to exceed both.
2. **Gross is not net.** Published anomaly returns are gross, long-short and value- or equal-weighted academic portfolios. Net means after spreads, fees, taxes and subscriptions ([Novy-Marx & Velikov 2016](https://doi.org/10.1093/rfs/hhv063)) [Pub][NV].
3. **Market exposure (beta) is not strategy-attributable return.** A long-only stock portfolio that earns 10% in a year the market earns 12% has negative excess return, even though it "made money". Attribution requires regressing on market, size, value, profitability, investment and momentum factors ([Fama & French 2015](https://doi.org/10.1016/j.jfineco.2014.10.010)) [Pub].
4. **Historical performance is not evidence about the future.** Anomaly returns are about 26% lower out of sample and about 58% lower after publication ([McLean & Pontiff 2016](https://doi.org/10.1111/jofi.12365)) [Pub][NV]. Most equity-premium predictors fail out of sample ([Goyal, Welch & Zafirov 2024](https://econpapers.repec.org/RePEc:oup:rfinst:v:37:y:2024:i:11:p:3490-3557.)) [Pub].
5. **Statistical predictability is not usable opportunity.** Machine-learning models explain only about 0.4% of monthly stock-return variance ([Gu, Kelly & Xiu 2020](https://nber.org/papers/w25398)) [Pub][NV]. Those gains concentrate in microcaps and distressed firms, where trading is costly ([Avramov, Cheng & Metzker 2023](https://papers.ssrn.com/abstract=3450322)) [Pub].
6. **A short-leg effect is not a long-only opportunity.** Many anomalies earn most of their spread from the short side, which a long-only account cannot capture ([Stambaugh, Yu & Yuan 2012](https://doi.org/10.1016/j.jfineco.2011.12.001)) [Pub][NV].

### Missing information that materially changes feasibility

| Missing input | Why it matters | Conclusions that depend on it |
|---|---|---|
| **Investment horizon** | Loss frequency falls sharply with horizon in historical data; statistical tests need decades | Whether any equity exposure is coherent; whether a forward paper record can ever be long enough |
| **Liquidity needs** | Capital that may be withdrawn within 1–3 years faces a ~16–27% historical chance of nominal loss in US equities (ILLUSTRATIVE) | Whether the capital can be at risk at all, separate from the research |
| **Loss tolerance** (maximum acceptable drawdown) | Sets the binding constraint in the objective | Which hypotheses are even admissible, e.g., 100% equity versus overlays |
| **Weekly research time** | At 5 hours/week the time is worth $3,900–$13,000/yr at $15–$50/hr, versus $20–$100/yr of excess return on $1,000 (ILLUSTRATIVE) | Whether the project's justification is educational or economic |
| **Jurisdiction / residence** | Broker eligibility, tax treatment and data licensing differ; US is a working assumption [Assumption] | All broker, tax and regulatory sections |
| **Age and account eligibility** | Individual accounts require age 18 at the brokers reviewed; minors need adult-controlled structures (Section 7) | Whether paper trading through a brokerage API, and any later live test, is possible |
| **Whether capital can stay invested** | Strategies that need frequent re-entry interact with settlement, good-faith violation and wash-sale rules | Turnover limits; benchmark choice |
| **Tax situation and account type** | Short-term gains are taxed as ordinary income; Roth IRA eligibility requires earned compensation ([IRS Pub 590-A](https://www.irs.gov/publications/p590a)) [Fact] | Net-of-tax arithmetic |
| **Whether a data/compute budget exists separately from the $1,000** | Determines whether operating costs come out of capital | The break-even arithmetic in Section 9 |
| **Laptop 2 specifications** | Unknown (Section 10) | Workload placement, always-on data capture |

Conclusions in this dossier carry implicit labels. They are **conditional on US residence** unless stated otherwise, and they are **path-dependent on age**: an adult path and a minor path are given wherever they diverge.

---

## 2. Slow, broad factor tilts survive; fast and short-leg strategies do not

### The replication literature says "real but small, and smaller after costs"

The academic record supports four conclusions at once, and they are compatible with each other.

**First, most published effects were statistically real in sample.** The two leading replication studies differ mainly in method:

- **Jensen, Kelly & Pedersen** use a Bayesian framework and find that about **82%** of factors replicate. The factors cluster into 13 themes and work across 93 countries ([NBER w28432](https://www.nber.org/papers/w28432)) [Pub].
- **Chen & Zimmermann** reproduce **319** predictors, with t-statistics close to the originals ([Open Source Asset Pricing](https://www.openassetpricing.com/); [CFR paper](https://cfr.ivo-welch.info/published/papers/chen2021open.pdf)) [Pub].

**Second, many effects shrink or vanish once microcaps are neutralized.** Hou, Xue & Zhang use NYSE breakpoints and value weights and find:

- **65% of 452 anomalies fail at |t| ≥ 1.96**, including **96% of the trading-frictions category**;
- **82% fail at |t| ≥ 2.78** ([HXZ 2020, RFS](https://econpapers.repec.org/RePEc:oup:rfinst:v:33:y:2020:i:5:p:2019-2133.); [NBER w23394](https://www.nber.org/papers/w23394)) [Pub].

The working-paper version reports 64% of 447, with 85% failing at t=3 [conflict: version differences].

**Third, effects decay after publication:**

- returns fall about 58% after publication ([McLean & Pontiff 2016](https://doi.org/10.1111/jofi.12365)) [Pub][NV];
- the accruals anomaly faded as hedge-fund capital arrived ([Green, Hand & Soliman 2011](https://doi.org/10.1287/mnsc.1110.1310)) [Pub][NV];
- post-earnings drift disappeared outside microcaps by about 2006 ([Martineau 2022](https://nowpublishers.com/article/Details/CFR-0122)) [Pub][snippet];
- the pre-FOMC drift vanished after 2015 ([Kurov, Wolfe & Gilbert 2021](https://ideas.repec.org/a/eee/finlet/v40y2021ics1544612320315956.html)) [Pub].

**Fourth, after costs and decay, the average anomaly's expected net return is about 4 bps per month.** The best are about 10 bps and combinations about 20 bps ([Chen & Velikov 2023](https://www.federalreserve.gov/econres/feds/zeroing-in-on-the-expected-returns-of-anomalies.htm)) [Pub]. The working-paper version said about 8 bps [conflict: version].

Two qualifications cut in opposite directions:

- **Against the pessimistic cost view:** using a large institution's live trade data, Frazzini, Israel & Moskowitz estimate trading costs well below academic estimates. They argue size, value and momentum survive costs at scale ([SSRN 3229719](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3229719)) [Author]. Institutional algorithmic execution is not retail execution, however.
- **Against applying replication optimism to personal work:** these studies concern published, mostly simple signals. A personal researcher's best variant, chosen from an unlogged search, is a different and much weaker object (Section 8).

The research team's synthesis is that "slow and uncomfortable" effects persisted while cheap-to-arbitrage, event-based effects decayed [Inference]:

- **Persisted:** value, momentum and profitability, which come with long, painful drawdowns.
- **Decayed:** effects that are cheap to arbitrage, event-based or found in liquid stocks, such as PEAD, pre-FOMC drift, index inclusion, pairs trading and accruals.

### Strategy-family map

| Family | Mechanism (proposed) | Evidence: original → replication/critique | Data needed | Holding period / turnover | Cost sensitivity | Capacity | Main failure modes | Relevance to ~$1,000 long-only |
|---|---|---|---|---|---|---|---|---|
| **Market beta (index ETF)** | Equity risk premium | 10.02% geometric 1928–2025 ([Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html)); equities beat bonds and bills in every country with continuous data since 1900 ([UBS GIRY 2026](https://www.ubs.com/global/en/investment-bank/insights-and-data/articles/global-investment-returns-yearbook-2026.html)) | Prices | Years; near-zero turnover | Minimal | Very large | Deep drawdowns; one-country survivorship | **Benchmark for everything else** |
| **Profitability / quality** | Risk or mispricing (debated) | Gross profitability works among large stocks ([Novy-Marx 2013](https://doi.org/10.1016/j.jfineco.2013.01.003)) [NV]; RMW in FF5 ([Fama & French 2015](https://doi.org/10.1016/j.jfineco.2014.10.010)); QMJ ([Asness et al. 2019](https://doi.org/10.1007/s11142-018-9470-2)) [NV] | Point-in-time fundamentals | Annual or quarterly; low | Low | Large | "Junk rallies"; definitions vary | **Among the best fits**, though no long-leg/short-leg split was found |
| **Value** | Risk, overreaction or limits to arbitrage | FF 1992 ([link](https://doi.org/10.1111/j.1540-6261.1992.tb04398.x)) [NV]; ~60% of profits from the long side, weak among the largest stocks ([Israel & Moskowitz 2013](https://econpapers.repec.org/RePEc:eee:jfinec:v:108:y:2013:i:2:p:275-301)); 2007–2020 drawdown; lower 1991–2019 premium not statistically distinguishable ([FF 2021](https://doi.org/10.1093/rapstu/raaa021)) [NV] | Fundamentals | Annual; low | Low | Large | Decade-long drawdowns; intangibles mismeasured ([Arnott et al. 2021](https://econpapers.repec.org/RePEc:taf:ufajxx:v:77:y:2021:i:1:p:44-67)) | **Moderate.** Weak in mega-caps |
| **Cross-sectional momentum (12-1)** | Underreaction or herding | ~1%/month 1965–89, persisted out of sample ([Jegadeesh & Titman 1993](https://doi.org/10.1111/j.1540-6261.1993.tb04702.x)) [NV]; found across markets ([AMP 2013](https://doi.org/10.1111/jofi.12021)) [NV]; ~half from the long side, size-independent ([Israel & Moskowitz](https://econpapers.repec.org/RePEc:eee:jfinec:v:108:y:2013:i:2:p:275-301)) | Prices | Monthly; ~35–40% monthly turnover [NV] | Moderate–high | Moderate | Crashes in rebounds after panics, driven mainly by the short leg ([Daniel & Moskowitz 2016](https://doi.org/10.1016/j.jfineco.2015.12.002)) [NV] | **Moderate.** Turnover is the constraint |
| **Low volatility / BAB** | Leverage constraints | BAB ([Frazzini & Pedersen 2014](https://doi.org/10.1016/j.jfineco.2013.10.005)) [NV]; critique: ~$1.05 per $1 of BAB sits in bottom-1% market-cap stocks ([Novy-Marx & Velikov 2022](https://econpapers.repec.org/RePEc:eee:jfinec:v:143:y:2022:i:1:p:80-106)) | Prices | Monthly–annual | Low–moderate | Large (long-only form) | Long-only captures only a risk-reducing tilt, not the levered premium | **Moderate, as a risk reducer** |
| **Size** | Risk or illiquidity | Weak since its early-1980s publication; concentrated in microcaps and January ([AQR, Fact, Fiction and the Size Effect](https://www.aqr.com/Insights/Research/Journal-Article/Fact-Fiction-and-the-Size-Effect)) [NV] | Prices | Annual | High (spreads) | Small | Microcap dependence | **Poor** |
| **Time-series momentum / trend** | Slow information diffusion | 58 futures markets ([Moskowitz, Ooi & Pedersen 2012](https://doi.org/10.1016/j.jfineco.2011.11.003)) [NV]; positive every decade back to 1880 ([Hurst et al.](https://www.aqr.com/Insights/Research/Journal-Article/A-Century-of-Evidence-on-Trend-Following-Investing)) [NV]; **critique:** asset-by-asset evidence "weak", profits close to a sample-mean rule ([Huang et al. 2020](https://econpapers.repec.org/RePEc:eee:jfinec:v:135:y:2020:i:3:p:774-794)) | Prices | A few switches per year | Low | Large | Whipsaw; taxes; long-only gives up the short side | **Moderate, as a hypothesis for controlling drawdowns** |
| **Short-term reversal** | Liquidity provision | Profits largely vanish after costs ([Novy-Marx & Velikov 2016](https://doi.org/10.1093/rfs/hhv063)) [NV] | Daily prices | Weekly–monthly; very high | Very high | Small | Costs | **Poor** |
| **Pairs / stat arb** | Relative mispricing | ~1%/month historically → 0.24%/month 2003–09 ([Do & Faff 2010](https://econpapers.repec.org/RePEc:taf:ufajxx:v:66:y:2010:i:4:p:83-95)); largely unprofitable after costs ([Do & Faff 2012](https://doi.org/10.1111/j.1475-6803.2012.01317.x)) [NV] | Daily or intraday prices; borrow | Days–weeks | Very high | Small | Requires shorting | **Excluded** (no shorting) |
| **Event-driven (PEAD, index adds)** | Underreaction; demand shocks | PEAD gone outside microcaps ([Martineau 2022](https://nowpublishers.com/article/Details/CFR-0122)) [snippet]; S&P inclusion effect ~7% → <1% ([Greenwood & Sammon](https://www.nber.org/papers/w30748)) [NV] | Event timestamps, estimates | Days–months | High | Small | Arbitraged away | **Poor** |
| **Macro / regime timing, sector rotation** | Time-varying premia | Most predictors fail out of sample ([Goyal, Welch & Zafirov 2024](https://econpapers.repec.org/RePEc:oup:rfinst:v:37:y:2024:i:11:p:3490-3557.)); industry momentum is the best basis for sector rotation ([Moskowitz & Grinblatt 1999](https://doi.org/10.1111/0022-1082.00146)) [NV] | Macro vintages, sector ETFs | Monthly | Low (ETFs) | Large | Weak signals; tracking error | **Weak** |
| **Portfolio construction** | Diversification; reducing estimation error | 1/N beats 14 optimizers out of sample ([DGU 2009](https://doi.org/10.1093/rfs/hhm075)) [NV]; volatility-managed alphas ([Moreira & Muir 2017](https://doi.org/10.1111/jofi.12513)) are not robust in real time: 53 wins vs 50 across 103 portfolios ([Cederburg et al. 2020](https://econpapers.repec.org/RePEc:eee:jfinec:v:138:y:2020:i:1:p:95-117)) | Returns | Monthly–quarterly | Low | Large | Overfitted optimizers | **High, as a risk tool** |
| **Technical rules** | Behavioral patterns | Significant in the DJIA 1897–1986 sample ([BLL 1992](https://doi.org/10.1111/j.1540-6261.1992.tb04681.x)) [NV]; fail after a data-snooping correction across ~8,000 rules ([STW 1999](https://doi.org/10.1111/0022-1082.00163)) | Prices | Days–weeks | High | Varies | Data snooping | **Poor** |
| **Text (filings, news)** | Investor inattention | "Lazy Prices": firms that don't change their filing language outperform, up to **188 bps/month long-short** in 1995–2014, accruing over 18 months ([NBER w25084](https://www.nber.org/papers/w25084)) [Pub]; finance-specific dictionaries ([Loughran & McDonald 2011](https://doi.org/10.1111/j.1540-6261.2010.01625.x)) | Free EDGAR text | Monthly–quarterly | Low | Moderate | **No replication after publication found**; headline figure is long-short | **Moderate, and feasible on free data** |
| **ML hybrids** | Nonlinear interactions | GKX gains concentrate in hard-to-arbitrage stocks ([Avramov et al.](https://papers.ssrn.com/abstract=3450322)) | Panel characteristics | Monthly | Moderate–high | Moderate | Leakage; microcap concentration | **Research value; weak as an edge** |
| **HFT / market making** | Latency; rebates | Conceptual only | Direct feeds, co-location | Milliseconds | Extreme | n/a | Infrastructure | **Inaccessible** |

### What the map means for a small, long-only account

The research team's ranking by fit puts these first, in order: market beta, then profitability/quality, intermediate momentum, value, a low-volatility tilt, a trend/cash overlay, and filing-text signals. It ranks size, PEAD, pairs trading, short-term reversal, technical rules, macro timing and microstructure as poor fits [Inference].

Small capital has one real advantage: **at $1,000, market impact and capacity are irrelevant.** That advantage is mostly unusable. The places where capacity matters (microcaps, illiquid names) are exactly where spreads run to tens of basis points ([SEC staff, Small Cap Liquidity](https://www.sec.gov/files/marketstructure/research/small_cap_liquidity.pdf)) and where free data carry the worst survivorship and delisting bias (Section 4).

The 2024–2026 regime adds a specific hazard. The top 10 stocks reached a record ~40.7% of the S&P 500 in 2025 ([Walnut Invest stats](https://walnutinvest.com/stats/market-concentration-statistics)) [agg]. One adviser argued that momentum's Q1 2026 lead was largely mega-cap technology beta in disguise ([Ferrante Capital](https://ferrantecapitaladvisers.com/insights/factor-performance-q1-2026-value-momentum-quality/)) [secondary]. Factor conclusions from this period are therefore sensitive to weighting scheme and to whether mega-caps are excluded [Inference].

**2026 also delivered a severe momentum drawdown** (added 2026-11-30 after the X review in Section 6):

- **[Fact]** The Ken French US momentum factor (UMD) fell **−17.9%** peak to trough from 2026-06-22 to 2026-09-03. July returned −12.2% and August −5.6%, and the factor was still +16.5% year-to-date at 2026-09-30 ([French data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)).
- **[Fact]** AQR's long-only US Large Cap Momentum index lost −5.3% in October 2026 ([AQR datasets](https://www.aqr.com/Insights/Datasets)).
- **[Fact]** On 2026-11-05 the S&P 500 fell −4.36%, the Nasdaq Composite −5.52%, and VIX rose +69.7% ([FRED SP500](https://fred.stlouisfed.org/series/SP500), [VIXCLS](https://fred.stlouisfed.org/series/VIXCLS)).
- **[secondary]** Claims on X of a ~62% drawdown in Morgan Stanley's TMT momentum basket and a 38.4% JPMorgan momentum decline through October come from proprietary bank baskets. They are **not verifiable**, and no public factor data yet cover November.

Any momentum hypothesis must be stress-tested on this episode [Inference].

**No credible study found in the research measures net-of-fee alpha of US factor or smart-beta ETFs against their target factors, or net long-only anomaly returns for retail-sized accounts with fractional shares.** Any claim that a tilt "beats the market after costs" for this account is untested. The research team's estimate of a likely net long-only excess return of **0–2% per year, if any**, is an inference to test, not a sourced figure.

---

## 3. Simple baselines still beat most AI forecasting claims

### Methods compared on task, evidence and laptop fit

| Method family | Task / target | Inputs and data | Compute on laptop 1 | Interpretability | Uncertainty handling | Evidence versus a simpler baseline |
|---|---|---|---|---|---|---|
| OLS / ridge / lasso / elastic net / PLS | Next-month excess return (time series or cross section) | Valuation ratios; point-in-time characteristics | Seconds | High | Standard errors; bootstrap | Equity-premium prediction mostly fails against the historical mean ([Welch & Goyal 2008](https://doi.org/10.1093/rfs/hhm014)) [NV]; small positive OOS R² with economic restrictions ([Campbell & Thompson 2008](https://doi.org/10.1093/rfs/hhm055)) [NV] or forecast combination ([Rapach et al. 2010](https://doi.org/10.1093/rfs/hhp063)) [NV]. **Regularized linear models are the right cross-sectional baseline** [Inference] |
| ARIMA | Return or price level | Own lags | Trivial | High | Gaussian intervals | Rarely beats a random walk for returns [Inference] |
| **GARCH / HAR-RV** | **Volatility** | Daily or intraday returns | Trivial | High | Distributional | **Strong.** Volatility is persistent; GARCH(1,1) is hard to beat for FX ([Hansen & Lunde 2005](https://doi.org/10.1002/jae.800)) [NV]; HAR is a standard benchmark that is very hard to beat ([Corsi 2009](https://doi.org/10.1093/jjfinec/nbp001)) [NV]; forecasts look weak only against noisy squared returns ([Andersen & Bollerslev 1998](https://doi.org/10.2307/2527343)) [NV] |
| Gradient-boosted trees (LightGBM/XGBoost) | Cross-sectional rank | Characteristic panels | Minutes on CPU (LightGBM **not installed**) | Medium | Rarely calibrated | Beat linear models in GKX-style panels ([GKX 2020](https://nber.org/papers/w25398)), but **gains concentrate in microcaps and distressed stocks** ([Avramov et al.](https://papers.ssrn.com/abstract=3450322)). Trees beat deep nets on medium tabular data ([Grinsztajn et al. 2022](https://arxiv.org/abs/2207.08815)) [NV] |
| Learning-to-rank | Rank / top decile | Same as GBMs | Laptop | Medium | Little | Gains for momentum are author-reported ([Poh et al.](https://arxiv.org/abs/2012.07149)) [Author][NV]; **no independent US net-of-cost replication found** |
| HMM / Markov switching / clustering | Regime detection | Returns, volatility, macro | Trivial | Medium | State probabilities | Weak OOS value; modest gains when a risk-free asset is available ([Ang & Bekaert 2002](https://doi.org/10.1093/rfs/15.4.1137)) [NV]; smoothed probabilities leak future data |
| Shrinkage / Black-Litterman / HRP | Portfolio weights; covariance | Returns | Trivial | High | Explicit priors | **Covariance shrinkage reliably helps** ([Ledoit & Wolf 2004](https://doi.org/10.1016/S0047-259X(03)00096-4)) [NV]; estimated means lose to 1/N ([DGU](https://doi.org/10.1093/rfs/hhm075)); evidence for HRP versus 1/N is mixed ([López de Prado 2016](https://doi.org/10.3905/jpm.2016.42.4.059)) [Author][NV] |
| Conformal prediction | Interval wrapper | Residuals | Trivial | High | Coverage under exchangeability | Adaptive variants are needed under drift ([Gibbs & Candès 2021](https://arxiv.org/abs/2106.00170)) [NV] |
| LSTM / transformers | Next-day sign or return | Price sequences | GPU helpful | Low | Usually none | LSTM excess returns disappeared after 2010 ([Fischer & Krauss 2018](https://doi.org/10.1016/j.ejor.2017.11.054)) [NV]; a one-layer linear model beat transformers on standard benchmarks ([Zeng et al. 2023](https://arxiv.org/abs/2205.13504)) [NV] |
| Time-series foundation models (Chronos, TimesFM, Moirai, Kronos) | Zero-shot forecasts | Univariate history | Small models run locally | Low | Quantiles | **Weak on returns.** Zero-shot OOS R² of −1.37% (Chronos-large) and −2.80% (TimesFM-500M); they trail CatBoost and LightGBM ([Rahimikia, Ni & Wang](https://arxiv.org/abs/2511.18578)) [Author]. Gains over a random walk were "small and sparse" ([Noguer i Alonso & Franklin 2026](https://arxiv.org/pdf/2606.27100)) [Author]. Possibly useful for risk: Chronos-2 matched GJR-GARCH on VaR in one regional study ([ecocyb 2026](https://ecocyb.ase.ro/nr2026_2/14_SiangLiJheng_TahulTak.pdf)) [secondary] |
| FinBERT / dictionaries | Sentiment labels | Filings, news | Laptop (~110M params) | Medium | Poorly calibrated | FinBERT beats Loughran-McDonald at labeling ([Huang, Wang & Yang 2023](https://doi.org/10.1111/1911-3846.12832)) [Pub][NV]; **modest value for returns** |
| General LLMs | Sentiment; earnings direction | Headlines, statements | Hosted or quantized local | Low | Unreliable self-reports | **Contaminated by look-ahead and memorization; the headline paper was withdrawn** (below) |
| RAG / filing QA / XBRL extraction | Numeric facts and answers | 10-K/10-Q, XBRL | Hosted, or local 7–32B | Medium if cited | Citations; refusals | GPT-4-Turbo with retrieval answered incorrectly or refused **81%** of 150 FinanceBench questions ([Islam et al. 2023](https://arxiv.org/abs/2311.11944v1)) [Author]; best FinQA model ~61% versus ~91% for human experts ([Chen et al. 2021](https://arxiv.org/abs/2109.00122)) [NV]. **Deterministic XBRL APIs are better for numbers** |
| RL / LLM trading agents | Trading decisions / P&L | Prices, news, fundamentals | Moderate | Low | Rare | Most agents failed to beat equal-weight buy-and-hold on contamination-controlled Mar–Jul 2025 data, and did worse as the universe grew from 5 to 30 stocks ([StockBench](https://arxiv.org/abs/2510.02209v1)) [Author]; published LLM strategies deteriorate over long windows ([FINSABER](https://arxiv.org/abs/2505.07078)) [Author][NV] |

### The disputed frontier: complexity, memorization and a withdrawn paper

Three disputes matter for anyone tempted to start with sophisticated models.

**The "virtue of complexity" is contested and unresolved as of November 2026.**

- **The claim:** Kelly, Malamud & Zhou argue that models with more parameters than observations improve market timing ([JF 2024](https://econpapers.repec.org/RePEc:bla:jfinan:v:79:y:2024:i:1:p:459-503)) [Pub].
- **The critique:** Nagel shows the method reduces to a volatility-timed momentum strategy. Its success reflects a pattern that happened to work, not learned structure ([NBER w34104, Aug 2025](https://www.nber.org/papers/w34104)) [Author].
- **The response:** Kelly & Malamud reply that the critiques have little bearing on their theory ([SSRN 5346842](https://papers.ssrn.com/abstract=5346842)) [Author].

**LLM backtests on data from before the model's training cutoff are not credible evidence of skill.**

- **Memorization is demonstrated.** GPT-4o recalls some exact S&P 500 closing values before its cutoff. Instructions to respect dates fail, and masking fails because the model reconstructs the hidden entities ([Lopez-Lira, Tang & Zhu](https://arxiv.org/abs/2504.14765v2)) [Author].
- **Recall probes confirm it.** Probes using only firm, ticker and date show that memorization substantially inflates apparent predictive power ([Gao et al., arXiv 2512.23847](https://arxiv.org/abs/2512.23847)) [Author].
- **The bias holds outside finance.** Look-ahead bias appears in earnings-call and election tasks, and prompting fixes are limited ([Sarkar & Vafa, ICML 2025](https://icml.cc/virtual/2025/48685)) [Pub].
- **Decoding fixes help on memorized dates.** One proposed fix reportedly cuts backtest returns on memorized dates by up to 67.1% while leaving 2025 results largely unchanged ([arXiv 2605.24564](https://arxiv.org/abs/2605.24564)) [Author][snippet].
- **Most research ignores it.** Only **26.8%** of studies at a major financial-AI conference acknowledge look-ahead bias ([arXiv 2602.14233](https://arxiv.org/html/2602.14233)) [Author][snippet].
- **The flagship result fits the pattern.** The flagship LLM news-sentiment result reports predictability concentrated in small stocks and after negative news, and declining as LLM adoption rises. Its figures changed materially across versions ([Lopez-Lira & Tang](https://arxiv.org/abs/2304.07619)) [Author][conflict].
- **The fix is point-in-time models.** Models trained year by year (ChronoBERT/ChronoGPT) are the methodological fix. Their authors find look-ahead bias "modest" in one news-return test, but note it depends on the model and application ([He et al.](https://arxiv.org/abs/2502.21206v3)) [Author].

**The most-cited "LLM beats analysts at financial statement analysis" paper was withdrawn.** A co-author found inconsistencies in the data and analyses ([arXiv 2407.17866v3](https://arxiv.org/abs/2407.17866v3)). Its ~60% accuracy figure should not be relied on.

### Where AI adds measurable value, and where it adds only complexity

The evidence-weighted hierarchy runs from most to least value per unit of complexity:

1. Data hygiene.
2. Shrinkage-based portfolio construction and volatility-based risk sizing.
3. Regularized-linear and GBM ranking, evaluated on a tradable universe.
4. LLMs as filing research assistants, verified against XBRL.
5. Point-in-time language-model sentiment as one feature among many.
6. TSFMs and LLM agents, only as strictly post-cutoff experiments.

**No study found measures the net benefit of ML or AI methods for a small retail account relative to passive baselines.**

The LLM-specific failure modes are concrete and each has a control:

| Failure mode | Control |
|---|---|
| Hallucinated figures, and refusal traded off against hallucination | Prefer refusal; demand verbatim citations ([FinanceBench](https://arxiv.org/abs/2311.11944v1)) |
| Multi-step arithmetic errors | Do all arithmetic in code, never in the model ([FinQA](https://arxiv.org/abs/2109.00122)) |
| Memorization and look-ahead | Evaluate only after the model's cutoff, or use point-in-time models |
| Distraction from the model's general knowledge of a firm, which hurt sentiment classification for large firms in sample ([Glasserman & Lin](https://arxiv.org/abs/2309.17322)) [Author] | Anonymized inputs as a check, knowing anonymization is imperfect |
| Fluent narratives that sound causal | Treat an explanation of why a stock moved as a hypothesis, never as evidence it could have been predicted [Inference] |

### What runs on the laptops

| Category | What fits | Constraints and setup |
|---|---|---|
| **Runs comfortably on laptop 1** [Inference] | Linear/regularized models; GARCH/HAR via statsmodels; HMMs; shrinkage optimizers; GBMs on monthly panels (LightGBM would need installing); FinBERT inference and fine-tuning on MPS; small TSFMs | PyTorch 2.2's MPS backend is dated and some operations fall back to CPU [Inference] |
| **Fits in memory, but needs a runtime and disk** | 7–14B models at 4-bit (~4–9 GB). A 32B model at Q4_K_M is ~19.8 GB ([bartowski Qwen3-32B GGUF](https://huggingface.co/bartowski/Qwen_Qwen3-32B-GGUF)) [Fact] | Neither llama.cpp nor MLX is installed. A 32B model fits under the community-reported default GPU working-set cap of ~75% of RAM (~27 GB) ([llmconfigurator](https://llmconfigurator.com/en/guides/troubleshooting/increase-metal-vram-limit-apple-silicon); [Apple Metal docs](https://developer.apple.com/tutorials/data/documentation/metal/mtldevice/recommendedmaxworkingsetsize.md)) [secondary], with limited room for long context |
| **Does not fit** | 70B-class models | — |
| **Better hosted** | Frontier-model QA over long filings | Hosted APIs |

On disk, **one 32B model would use about half of laptop 1's free space**. Verified open-weight releases in the relevant size class include Google's Gemma 4 family (26B MoE and 31B dense, Apache 2.0, released 2026-04-02) ([Google](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/)) [Fact]. Many 2026 "Qwen 3.x" size claims come from low-quality blogs and are **unverified**.

Laptop 2 cannot be assessed (Section 10). **Nothing in the evidence links model size or compute to investment performance.** The methods with the strongest out-of-sample support (ridge, GBMs, HAR, shrinkage) are small.

---

## 4. Free data can falsify ideas but cannot certify stock-level backtests

### Sources, costs and point-in-time properties

| Source | What it provides | Cost (as found) | Point-in-time / survivorship properties | Key limits |
|---|---|---|---|---|
| **SEC EDGAR APIs and bulk files** | Submissions, XBRL company facts/concepts/frames, nightly `companyfacts.zip` around 3 a.m. ET | Free, no key; 10 requests/second; declared User-Agent required ([SEC APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces); [Accessing EDGAR](https://www.sec.gov/os/accessing-edgar-data)) [Fact] | Exact acceptance and dissemination times. **Frames return the last-filed (possibly restated) value.** XBRL coverage starts in 2009 | Standard taxonomies only; no custom or segment tags |
| **FRED / ALFRED** | Macro series with vintages | Free key (background, unverified) | True real-time vintages via `realtime_start` and `vintagedates` ([FRED docs](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html)) [Fact] | Confusing interactions between parameters reported ([issue](https://github.com/leaderanalytics/Vyntix.Fred.FredClient/issues/4)) [Anecdote] |
| **Open Source Asset Pricing** | 319 replicated characteristics; Python/R packages; Oct 2025 release with data through Dec 2024 ([Fed FEDS](https://www.federalreserve.gov/econres/feds/open-source-cross-sectional-asset-pricing.htm)) | Free | Built on CRSP/Compustat. An Oct 2024 patch fixed a look-ahead bug ([release notes](https://docs.google.com/document/d/18b77C1ZfdTVvhOES0Pf45jx6lyeJNJ4l/export?format=pdf)) | License for combining with self-sourced prices not checked |
| **JKP global factors** | 153 factors in 93 countries ([NBER w28432](https://nber.org/system/files/working_papers/w28432/w28432.pdf); [code](https://github.com/bkelly-lab/ReplicationCrisis)) | Free | Academic construction, gross of costs | No dated 2025–26 update found |
| **Ken French, AQR, q-factor libraries** | Factor returns ([French library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)) | Free (background, unverified) | Gross, not investable | — |
| **Alpaca market data** | Historical consolidated (SIP) bars older than 15 minutes; IEX-only real-time | Free; $99/mo for real-time SIP ([Alpaca docs](https://docs.alpaca.markets/docs/about-market-data-api)) [Fact] | IEX is ~2–3% of trades | History start date not verified |
| **Tiingo** | 30+ years of EOD prices; fundamentals | Free tier: 500 symbols/month, 1,000 requests/day. Power: $30/mo or $300/yr ([Tiingo](https://www.tiingo.com/about/pricing)) [Fact] | Not survivorship-guaranteed | "Internal use only" |
| **yfinance (Yahoo, unofficial)** | Global OHLCV | Free | None guaranteed | Yahoo's terms bar automated, high-volume collection ([Yahoo ToS](https://legal.yahoo.com/us/en/frontier/terms/otos/index.html)) [Fact]; persistent 429/rate-limit errors in 2025 ([issue #2422](https://github.com/ranaroussi/yfinance/issues/2422)) |
| **Stooq** | Daily OHLCV | Free | — | Since ~March 2026 requires a CAPTCHA-issued key, which breaks pandas-datareader ([issue #1012](https://github.com/pydata/pandas-datareader/issues/1012)) |
| **Massive (formerly Polygon.io)** | US stocks, financials | Basic $0; Starter $29 [agg]; Developer $79 [agg]; Advanced $199; Financials $29 ([Massive](https://massive.com/pricing)) | — | "Individual use only" |
| **Norgate** | **Survivorship-free US equities including delisted stocks; index constituent history** | Platinum $630/12 mo (from 1990); Diamond $787.50 (from 1950) ([Norgate](https://norgatedata.com/stockmarketpackages.php)) | Delisted stocks only in Platinum and Diamond ([content tables](https://norgatedata.com/data-content-tables.php)) | Aggregator prices conflict [conflict] |
| **Sharadar (Nasdaq Data Link)** | Prices, fundamentals, insiders, 13F | SEP ~$39/mo or $299–399/yr [agg, undated]; bundle behind login ([Nasdaq help](https://help.data.nasdaq.com/article/568-how-much-does-nasdaq-data-link-data-cost-how-do-i-find-pricing)) | Commonly described as as-reported point-in-time (unverified) | Licensed for select uses |
| **Others** | EODHD from $19.99/mo ([EODHD](https://eodhd.com/pricing)) [agg]; Alpha Vantage free tier 25 requests/day ([AV](https://www.alphavantage.co/premium/)); Databento $199/mo or pay-per-GB ([Databento](https://databento.com/blog/upcoming-changes-to-pricing-plans-in-january-2025)); FMP official pricing returned 403, prices conflict [conflict] | — | — | — |

### The biases free data cannot remove

The two largest threats are **look-ahead** and **survivorship**, and both bias results upward.

- **Survivorship alone can manufacture apparent performance persistence** ([Brown et al. 1992](https://doi.org/10.1093/rfs/5.4.553)) [Pub].
- **Missing delisting returns for stocks delisted on bad performance are large** ([Shumway 1997](https://ideas.repec.org/a/bla/jfinan/v52y1997i1p327-40.html)) [Pub]. Free price sources generally omit delisted securities.
- **EDGAR helps with timing.** Filings submitted after 5:30 p.m. ET are disseminated the next business day ([SEC](https://www.sec.gov/os/accessing-edgar-data)) [Fact], so the "known" date must be dissemination, not period end. But XBRL frames return the last-filed value, so a naive historical query silently includes restatements.
- **A defensible free pipeline** takes first-filed values from `companyfacts` and lags them to the next trading day [Inference; field names are background knowledge, unverified].
- **Even curated academic data move.** CRSP itself has been retroactively revised ([Rewriting CRSP History, JFQA 2026](https://jfqa.org/wp-content/uploads/2026/02/26501_Rewriting_CRSP_History.pdf)) [Pub; title and listing only].
- **Adjusted-close series are not reproducible snapshots.** Yahoo-style series are recomputed backward whenever dividends or splits occur [Inference].

### What a zero-subscription setup can and cannot establish

**A zero-subscription setup can credibly establish:**

- tests of macro signals with true vintages;
- fundamentals analysis based on filings, with exact availability timestamps from 2009;
- replication of factor premia from academic portfolios;
- allocation and timing tests on ETFs and indices, where survivorship and point-in-time problems are small;
- filing-text research such as Lazy Prices.

**It cannot establish:**

- a survivorship-free stock-level cross-section;
- vendor-grade point-in-time fundamentals before 2009;
- earnings-estimate or revision research (I/B/E/S-type data appear enterprise-priced, with no individual tier found);
- reliable intraday consolidated quotes;
- social-media signals at scale, since the X API moved to pay-per-use in 2026 ([X docs](https://docs.x.com/x-api/getting-started/pricing)) [Fact].

Stock-level backtests on free prices should be framed as **upper bounds biased toward survivors**, unless restricted to large caps with low delisting rates [Inference].

The cheapest credible paid upgrade is Norgate Platinum at **~$52.50/month annualized, 63% of $1,000 per year**. That is economically indefensible at this capital level unless it is treated as an education expense.

---

## 5. Forty months of market-structure and research change, dated

The register lists dated developments from mid-2024 to 2026-11-29, with event, publication and effective dates where they differ.

- **"Prod."** marks implications for research productivity: data, tooling, cost and workflow.
- **"Hyp."** marks implications for an investment hypothesis. These are framed as hypotheses to test, not opportunities.

| Event date | Publication / effective / compliance date | Development | Status | Prod. implication | Hyp. implication | Source |
|---|---|---|---|---|---|---|
| Adopted 2023-02-15 | **Compliance 2024-05-28** | T+1 settlement | Live | Model T+2 before and T+1 after the date in cash-timing simulations | Structural break for fails-to-deliver studies | [SEC 2024-62](https://www.sec.gov/news/press-release/2024-62) |
| ~2024-05-13 | — | TD Ameritrade API sunset; Schwab Trader API requires fresh registration | Done | Legacy code dead | — | [QuantVPS](https://www.quantvps.com/blog/schwab-api-thinkorswim-guide) [secondary] |
| Announced 2024-05-31 | Off **2024-08-31** | IEX Cloud shutdown | Done | Argues for a vendor-abstraction layer and local cache | — | [WatersTechnology](https://waterstechnology.com/data-management/7951882/iex-cloud-closure-forces-fintech-clients-to-seek-data-alternatives) [secondary] |
| 2024-08-05 | — | Blue Ocean ATS cancelled trades and halted overnight | Reopened | Overnight prints can be cancelled, so treat them as fragile data | — | [Bloomberg](https://www.bloomberg.com/news/articles/2024-08-06/biggest-overnight-stock-venue-suspends-trading-after-volatility) [secondary] |
| Adopted 2024-09-18 | Federal Register 2024-10-08; **round lots 2025-11-03**; **odd-lot SIP 2026-04-27 / 05-04**; tick size and access fee delayed to **Nov 2027** (order 2026-06-11) | Reg NMS amendments | Partly live; tick/fee subject to staff review | Spread and depth features change meaning at these dates, so add regime flags. Massive changed quote sizes to shares ([Massive](https://massive.com/blog/change-stocks-quotes-round-lots-to-shares)) | Tighter quoted spreads for stocks above $250 after 2025-11-03 (to test) | [SEC 2024-137](https://sec.gov/newsroom/press-releases/2024-137); [Nasdaq UTP2025-18](https://www.nasdaqtrader.com/TraderNews.aspx?id=UTP2025-18); [UTP2026-2](https://nasdaqtrader.com/TraderNews.aspx?id=UTP2026-2); [order 34-105656](https://www.sec.gov/files/rules/exorders/2026/34-105656.pdf) (PDF unparsed; date via [MoFo](https://www.mofo.com/resources/insights/260612-sec-proposes-landmark-rollback-of-core-regulation)) |
| ~2024-11-13 onward | — | yfinance/Yahoo rate limiting, continuing through 2025 | Ongoing | Unsuitable as a primary research source | — | [yfinance #2422](https://github.com/ranaroussi/yfinance/issues/2422) |
| 2024-03-18 | — | First SEC "AI-washing" settlements (Delphia $225k; Global Predictions $175k) | Precedent | "AI-driven" vendor claims carry no evidential weight | — | [SEC 2024-36](https://www.sec.gov/newsroom/press-releases/2024-36) |
| January 2024 | — | CFTC, SEC, NASAA and FINRA alerts on AI trading-bot fraud | Standing | Lists red flags for screening content | — | [CFTC](https://www.cftc.gov/LearnandProtect/AdvisoriesAndArticles/AITradingBots.html); [Investor.gov](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-alerts/artificial-intelligence-ai-and-investment-fraud-investor-alert) |
| 2025-02-10; 2025-09-30 | — | CAT personal-data exemption; CAT cost-reduction order | Done | Minimal (CAT data are not available to individuals) | — | [SEC 2025-38](https://www.sec.gov/newsroom/press-releases/2025-38); [SEC 2025-127](https://www.sec.gov/newsroom/press-releases/2025-127-sec-issues-order-reduce-operating-costs-consolidated-audit-trail) |
| 2025-06-12 | — | SEC withdrew 14 proposals, including the Order Competition Rule, Reg Best Execution and the predictive-analytics conflicts rule | Done | — | Zero-commission, PFOF-based retail routing continues | [Proskauer](https://www.proskauer.com/alert/sec-withdraws-fourteen-rule-proposals) [secondary] |
| ~2025-07-18 | — | GENIUS Act (payment stablecoins) | Law; signing date not directly confirmed | Regulatory context only | — | [Bitwise 424B3](https://www.sec.gov/Archives/edgar/data/0002039525/000121390026104143/ea0306697-424b3_bitwisexrp.htm) |
| Aug 2025 / Jul–Nov 2025 | — | Nagel critique of the virtue of complexity; Kelly-Malamud response | Unresolved | Treat high-dimensional timing models as unproven | — | [NBER w34104](https://www.nber.org/papers/w34104); [SSRN 5346842](https://papers.ssrn.com/abstract=5346842) |
| **2025-09-15** | Enrollment closed 2025-12-19 | EDGAR Next (Login.gov for **filers**) | Live | No change for readers of the APIs | — | [SEC](https://www.sec.gov/submit-filings/filer-support-resources/how-do-i-guides/enroll-edgar-next) |
| 2025-09-17 | — | Generic listing standards for commodity-based trust shares (crypto ETPs) | Live | Crypto exposure research possible through listed, EDGAR-documented series | Possible crypto-beta contamination of small-cap and momentum factors (to test) | [SEC 2025-121](https://www.sec.gov/newsroom/press-releases/2025-121-sec-approves-generic-listing-standards-commodity-based-trust-shares) |
| **2025-09-29** | — | 24X National Exchange launched, without overnight trading | Live | — | — | [Federal Register 2025-19015](https://www.govinfo.gov/content/pkg/FR-2025-09-30/html/2025-19015.htm) |
| ~2025-10-18 to **2025-11-03** | — | Alpha Arena Season 1 (6 LLMs × $10k, crypto perpetuals) | Ended | Feasibility demonstration only | Not evidence of skill | [GNcrypto](https://www.gncrypto.news/news/qwen-wins-alpha-arena-season-1-with-22-percent-returns/) [secondary] |
| Beta ~2025-10-21; official ~Feb 2026 | — | X API moves to pay-per-use | Live | Social-data collection is metered | — | [X docs](https://docs.x.com/x-api/getting-started/pricing) |
| **2025-10-30** | Press release 2025-11-03 | Polygon.io rebrands as Massive; legacy domain kept | Live | Plan a base-URL change; sunset date unknown | — | [EIN Presswire](https://www.einpresswire.com/article/863823068/polygon-io-is-now-massive); other sources give "early 2026" [conflict] |
| October 2025 | — | OSAP release (data through Dec 2024) | Live | ~200+ free replicated predictors | — | [OSAP notes](https://docs.google.com/document/d/18b77C1ZfdTVvhOES0Pf45jx6lyeJNJ4l/export?format=pdf) |
| Nov 2025 (v2 Nov 2026) | — | TSFMs re-examined across 94 countries | Preprint | Use TSFMs as risk baselines, not return predictors | — | [arXiv 2511.18578](https://arxiv.org/abs/2511.18578) |
| 2025-11-20 to 2025-12-03 | — | Alpha Arena Season 1.5 (US equities): ~6 of 32 entries positive; the Season 1 winner did not repeat | Ended | — | Fee and leverage drag dominate | [Moby](https://moby.win/learn/ai-trading-competitions/) [secondary][snippet] |
| Dec 2025; Jan 2026 | — | Look-ahead detection test; Look-Ahead-Bench | Preprints | Run date-only recall probes on any LLM signal | Pre-cutoff LLM backtests presumed contaminated | [arXiv 2512.23847](https://arxiv.org/abs/2512.23847); [arXiv 2601.13770](https://arxiv.org/pdf/2601.13770) |
| **2026-03-03** | — | SPIVA Year-End 2025: 79% of large-cap funds underperformed | Published | Base-rate prior | — | [SPIVA](https://www.spglobal.com/spdji/en/spiva/article/spiva-us-year-end-2025/) |
| 2026-03-03 | — | UBS Global Investment Returns Yearbook 2026 | Published | Long-run reference | — | [UBS](https://www.ubs.com/global/en/investment-bank/insights-and-data/articles/global-investment-returns-yearbook-2026.html) |
| ~March 2026 | — | Stooq requires a CAPTCHA key | Live | Removes the common keyless fallback | — | [pandas-datareader #1012](https://github.com/pydata/pandas-datareader/issues/1012) |
| **2026-03-17** | — | SEC interpretation (Release 33-11412) sorts crypto assets into five categories, four not deemed securities | Interpretation, not law | Context only | — | [SEC 2026-30](https://www.sec.gov/newsroom/press-releases/2026-30-sec-clarifies-application-federal-securities-laws-crypto-assets) |
| 2026-04-02 | — | Gemma 4 open-weight models | Released | Local models in the 26–31B class for a 36 GB Mac | Training cutoffs need checking for look-ahead | [Google](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/) |
| — | **2026-04-04** | SEC Section 31 fee set to $20.60 per million (was $0 through Apr 3) | Live | Include in cost models (sell side) | — | [SEC Fee Advisory 2026-2](https://www.sec.gov/rules-regulations/fee-rate-advisories/2026-2) |
| ~2026-04-10 | Target go-live **2026-12-06** | Nasdaq 23x5 rule; five exchanges conditionally approved | Pending; SIP-dependent | Define daily bars at the 16:00 ET official close; keep overnight prints as a separate series | Price discovery may shift into the overnight session (to test) | [WilmerHale](https://www.wilmerhale.com/en/insights/client-alerts/20260929-23x5-trading-comes-to-us-exchanges-what-firms-should-know-before-launch); [Databento](https://databento.com/blog/us-equities-overnight-trading) [secondary] |
| SEC approval 2026-04-14 | Notice 26-10 published 2026-04-20; **effective 2026-06-04**; phase-in ends **2027-10-20** | FINRA replaces the pattern-day-trader rule and $25k minimum with intraday margin standards | Effective; brokers phasing in | Check each broker's implementation status | More retail intraday activity (to test, with controls) | [FINRA RN 26-10](https://www.finra.org/rules-guidance/notices/26-10) |
| **2026-05-05** | Comment deadline ~2026-07-06 | Optional semiannual reporting (Form 10-S) proposed | **No final rule found** | Would need a reporting-frequency flag per firm-period | Earnings-surprise signals for firms that elect (untestable yet) | [SEC 33-11414](https://www.sec.gov/files/rules/proposed/2026/33-11414.pdf) |
| 2026-05-27 | — | Robinhood "agentic trading" through MCP servers (beta, equities, segregated account) | Beta | — | — | [Robinhood](https://robinhood.com/newsroom/robinhood-is-now-open-to-agents/) |
| 2026-06-11 | 60-day comment period | Rescission of Rule 611 (trade-through) proposed | Status unconfirmed | — | — | [MoFo](https://www.mofo.com/resources/insights/260612-sec-proposes-landmark-rollback-of-core-regulation) [secondary] |
| June 2026 | — | TSFMs versus random walk on five US equities | Preprint | TSFMs are not a reliable alpha source | — | [arXiv 2606.27100](https://arxiv.org/pdf/2606.27100) |
| July 2026 | — | SPX 0DTE options reach a record 66.2% of volume | Data | — | Intraday volatility patterns may change (literature mixed) | [Cboe](https://www.cboe.com/insights/posts/market-metrics-that-matter-derivatives-july-2026-volume-highlights) |
| 2026-06-22 to 2026-09-03 | — | US momentum factor (UMD) drawdown −17.9%; Jul −12.2%, Aug −5.6% | Data (French, through 2026-09-30) | — | Momentum and composite tilts need stress-testing on 2026 | [French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) |
| 2026-09-06 | — | Muravyev, "Does Empirical Finance Replicate?": AI pipeline re-runs 1,328 JF/JFE/RFS results. 75% replicate in sample (median coefficient ratio 0.93); out of sample, 42% replicate (ratio 0.45). Decay is abrupt at sample end | Working paper [Author] | AI-assisted replication becomes feasible | Expect roughly half of a published effect after publication | [dmurav.com](https://dmurav.com/replications/); flagged on X by [Wes Gray](https://x.com/alphaarchitect/status/2104573149459157417) |
| 2026-09-15 | — | CLARITY Act cloture failed 49–50 | Stalled | Context only | — | [DLA Piper](https://www.dlapiper.com/en/insights/publications/2026/09/senate-fails-to-advance-the-clarity-act) [secondary] |
| 2026-09-17 | — | SEC "Innovation Exemption" for tokenized NMS stock (5-year conditional) | Live | Treat tokenized price series as separate venues; do not merge them into consolidated prices | Tokenized–listed price gaps (untested) | [SEC 2026-90](https://www.sec.gov/newsroom/press-releases/2026-90-sec-issues-innovation-exemption-facilitate-trading-tokenized-nms-stock-request-comment) |
| 2026-09-29 | — | **Robinhood Agents** launched generally: users build in-app agents that analyse and execute. Since Aug 2026 a separate Agentic Account can switch to limited margin (trading with unsettled funds), and crypto is available via a Robinhood MCP server | Live (org announcement on X) | Lowers the barrier to automated execution, **not** to edge | More retail automated flow (untested) | [@RobinhoodApp](https://x.com/RobinhoodApp/status/2105074572722679839); [margin](https://x.com/RobinhoodApp/status/2087615100081381427) |
| Oct–Nov 2026 | — | Tech/momentum selloff. Verified: 2026-11-05 S&P 500 −4.36%, Nasdaq −5.52%, VIX +69.7%; 2026-11-20 S&P −3.70%. Bank momentum-basket figures (−62% MS TMT; −38.4% JPM) are unverified | Data / [secondary] | Regime flag | Momentum crash risk is live, not historical | [FRED](https://fred.stlouisfed.org/series/SP500); X posts in Section 6 |
| — | **2026-10-01 to 2026-12-31** | FINRA Trading Activity Fee paused (SR-FINRA-2026-021); a 2027–28 fee freeze was filed (status unconfirmed) | In effect on the research date | Fee schedules in cost models change at these dates | — | [FINRA](https://www.finra.org/rules-guidance/rule-filings/sr-finra-2026-021) |
| 2025 filings | — | 72% of S&P 500 firms disclose material AI risk (58% in 2024, 12% in 2023) | Data | Text features need within-year normalization | Boilerplate dilutes the signal | [Conference Board](https://conference-board.org/press/AI-risks-disclosure-2025) |

The research team's reading is that the regulatory direction is deregulatory [Inference]: proposals withdrawn, Rule 611 proposed for rescission, CAT costs cut, tokenization exempted, semiannual reporting proposed. A plausible effect is **more fragmented data and less uniform disclosure, which raises data-engineering cost for small researchers.**

Regime-flag dates worth hard-coding into any future pipeline:

| Date | Change |
|---|---|
| 2024-05-28 | T+1 settlement |
| 2025-11-03 | Tiered round lots |
| 2026-04-27 / 2026-05-04 | Odd-lot SIP quotes |
| 2026-06-04 | PDT rule replaced |
| 2026-06-22 → 2026-09-03; 2026-11-05 | Momentum drawdown; one-day index shock |
| 2026-12-06 | Overnight trading target (confirm after the fact) |

Several items are **unconfirmed**:

- the go-live of odd-lot SIP dissemination;
- the NYSE Arca 22-hour session;
- the overnight launch itself;
- the outcomes for Rule 611 and semiannual reporting;
- the primary text of the Nov 2027 order.

---

## 6. Practitioner accounts converge on overfitting; profit claims rarely survive scrutiny

### Who said what, and how much weight it bears

| Source | Claim (paraphrased) | Classification | What it supports | Caveats |
|---|---|---|---|---|
| **Quantopian, "All that glitters is not gold"** (2016) | Across **888** algorithms, backtest Sharpe predicted out-of-sample performance with **R² < 0.025**. More backtests meant larger in-sample/OOS gaps. Development behavior predicted OOS results better (hold-out R² ≈ 0.17) ([Quantpedia summary](https://quantpedia.com/quantopians-academic-paper-about-in-vs-out-of-sample-performance-of-trading-alg/)) | Academic/empirical, platform-internal data | **The best evidence on retail-style developers**: process discipline matters more than headline metrics | Read via summaries |
| **Bailey, Borwein, López de Prado, Zhu** | High backtest Sharpe is easy to reach after trying modest numbers of configurations ([SSRN 2507040](https://papers.ssrn.com/abstract=2507040)) | Academic | Logging trials and deflating results | — |
| **López de Prado, "10 Reasons ML Funds Fail"** | Run-backtest-repeat is the core pitfall; one walk-forward path can be overfitted ([SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3104816); [summary](https://quantpedia.com/why-machine-learning-funds-fail/)) | Practitioner essay | Methodology | Full text not read |
| **Robert Carver** (ex-AHL, self-employed) | Contract rounding costs ~0.1 Sharpe at $100K and ~0.3 at $50K. A new optimization method improved net Sharpe only marginally (1.287 vs 1.275 in backtest). When first put live in Oct 2021 it underperformed his expectations and was revised ([qoppac 2021](https://qoppac.blogspot.com/2021/)) | **Firsthand**, unusually transparent | Small-account constraints are structural; live results disappoint even experts | Futures, not equities; live-vs-backtest chart unreadable |
| **Kris Longmore** (Robot Wealth) | Weeks of tuning an FX breakout system; a sizing bug made positions ~10x intended; gains for four months, losses for four; the premise that currencies trend proved false. His summary: "Backtesting is not research." ([Edge Alchemy, 2025-12-28](https://edgealchemy.robotwealth.com/p/portrait-of-the-trader-as-a-young)) | **Firsthand** postmortem; author sells trading education | Test the premise, not the equity curve; short-run P&L is not feedback on skill | Mild commercial incentive, but self-critical |
| **Cliff Asness, "The Less-Efficient Market Hypothesis"** (2024-09-03) | Markets have become less efficient, plausibly through social media and gamification, so systematic drawdowns get longer and deeper ([Bloomberg](https://www.bloomberg.com/news/articles/2024-09-03/cliff-asness-is-old-man-whinging-as-markets-get-less-efficient)) | Practitioner opinion with a commercial interest in value strategies | A hypothesis about regime | He concedes it is hard to test |
| **Ernie Chan** (2009) | Over-sophisticated models overfit ([interview](https://tradingmarkets.com/?p=639749)) | Opinion; dated | Consistent with the above | — |
| **r/algotrading, "I made and lost over $500k"** (Mar 2025) | Snippet says live results matched the backtest for a period; causes of the loss unknown ([mirror, 404](https://redlib.astrial.org/r/algotrading/comments/1jj15c5/i_made_and_lost_over_500k_algotrading/mjk2jn2)) | **Anonymous [snippet]** | Nothing; **do not characterize further** | Mirror failed |
| **DEV Community postmortems** | 491% backtest broke even live; zero-slippage assumptions; $33–$500 accounts ([DEV](https://dev.to/maymay5692/why-your-backtest-lies-i-got-491-returns-in-testing-then-broke-even-in-production-62a)) | Firsthand, tiny capital, unverified | Cost and slippage blind spots | Tiny accounts say little about edge |
| **Hacker News threads** | Survivorship in who blogs about wins ([HN mirror](https://home5.southeastasia.cloudapp.azure.com/item?id=4748624)) | Anonymous, mirror snippets | Survivorship logic | — |
| **"70–80% of retail algo traders deplete capital in 12 months"** | Attributed to IBKR data with no primary source ([Pineify](https://pineify.app/algorithmic-trading/is-algorithmic-trading-profitable)) | **Promotional; untraceable** | **Nothing; do not use** | — |
| **Alpha Arena** (Nof1) | Season 1: Qwen 3 Max won at about +22.3%, GPT-5 about −62.66% ([GNcrypto](https://www.gncrypto.news/news/qwen-wins-alpha-arena-season-1-with-22-percent-returns/); [Forklog](https://forklog.com/en/four-out-of-six-ai-models-suffer-losses-in-trading-tournament/)). The earlier conflict is resolved: **+4.89% was DeepSeek, the only other profitable model**, and GPT-5 ended with about $4,126 of $10,000 ([@bawu_aa on X](https://x.com/bawu_aa/status/2086739403519791539)) [secondary]. The founder's Season 1 wrap-up says models were given only numerical time series, which LLMs handle poorly, and a constrained action space ([@jay_azhang, 2025-11-03](https://x.com/jay_azhang/status/1985481491078328621)). Season 1.5 (US equities) ended 2025-12-03 with Grok 4.20 up ~12% on average ([@jay_azhang, 2025-12-05](https://x.com/jay_azhang/status/1996984618751611006)); ~6 of 32 entries were profitable. As of Aug 2026 no Season 2 leaderboard was published | Organizer primary (X) plus secondary | LLM agents can execute autonomously | **Not evidence of skill**: short single runs, and the winner changed between seasons |
| **Regulators** (CFTC, SEC, FINRA, NASAA) | AI bots are a fraud vector; influencer promotion and guaranteed returns are red flags ([CFTC](https://www.cftc.gov/LearnandProtect/AdvisoriesAndArticles/AITradingBots.html)); a ~$100M influencer pump-and-dump was charged in 2022 ([SEC 2022-221](https://www.sec.gov/news/press-release/2022-221)) | Regulatory primary | Screening of promotional content | Outcome of the 2022 criminal case not retrieved |
| **Finfluencer research** | ~28% skilled, 16% unskilled, **56% antiskilled**; skilled ones have fewer followers ([Kakhbod et al.](https://www.sfi.ch/en/publications/n-23-30-finfluencers)). Echo chambers predict lower returns ([Cookson, Engelberg & Mullins, RFS 2023](https://ideas.repec.org/a/oup/rfinst/v36y2023i2p450-500..html)) | Academic | **Popularity is a weak negative credibility signal** | Shares vary by version [conflict]; contrarian returns are gross |
| **Retail-trading studies** | The most active quintile earned 11.4%/yr versus 17.9% for the market ([Barber & Odean 2000](https://doi.org/10.1111/0022-1082.00226)) [NV] | Academic | Base rate for active retail trading | Older data |

### X (Twitter) review, signed in, 2026-11-30

The X review was added after the first edition, from the owner's signed-in account, read and search only. Detailed notes with every link are in `research_notes/Personal quant research feasibility/x_research.md`.

**Method.** About 20 advanced searches plus full-thread reads, and Grok inside X used **only to find leads**. Every Grok-cited post was opened and checked. Grok mis-scoped or mischaracterized several of its 12 leads:

- It included a promotional crypto agent despite an explicit exclusion.
- It merged two different systems from one author.
- It omitted a later drawdown that changed the picture.

**What X adds to the evidence:**

| Source (date) | Claim (paraphrased) | Classification | Weight / caveats |
|---|---|---|---|
| **Rob Carver** thread ([2025-12-19](https://x.com/investingidiocy/status/2002058449929318783)) | Retail traders can earn broadly defined premia ("weak-form" success). Genuine alpha needs scarce information or superior processing, which he judges highly improbable for retail: odds possibly worse than 1 in 10,000 | Expert opinion (ex-AHL) | Matches this dossier's framing |
| **Carver, "true backtesting"** ([2026-11-27](https://x.com/investingidiocy/status/2126361867446521921); [blog](https://qoppac.blogspot.com/2026/11/introducing-true-backtesting.html)) | Even rolling out-of-sample backtests carry "tacit" fitting (ideas shaped by books, papers or LLM training data) and "implicit" fitting (killing ideas after seeing results). Fix: test rules symmetrically and keep every tested idea in the record | Expert proposal | Code private; not reproducible yet. Supports the trial log in Section 8 |
| **@macrocephalopod** ([2025-01-30](https://x.com/macrocephalopod/status/1885022263633994105)) | Most common walk-forward bug: training on 20-day forward returns without purging the last 20 days. It shows up as unrealistically good first weeks after each refit | Expert (pseudonymous) | Directly supports purging (Section 8) |
| **@Rossst_03** ([2026-10-29](https://x.com/Rossst_03/status/2117009953487786043)) | On pure-noise returns, a moving-average signal shifted one bar early backtests at **Sharpe 2.88**; the correctly lagged one at 0.00 | Firsthand simulation | Shows how big a single look-ahead bug can be |
| **@SetupAlpha** ([2026-11-27](https://x.com/SetupAlpha/status/2126375249612878063)) | The same S&P 500 mean-reversion backtest, 2000–2026, returns **8.8% CAGR on point-in-time constituents vs 11.5% on current ones** | Firsthand simulation | Practitioner estimate of survivorship bias. Data source not stated |
| **Concretum Research** ([2026-10-21](https://x.com/ConcretumR/status/2112937438314180986)) | A well-known trading book backtested momentum on today's index members. A free notebook builds a survivorship-free database using paid Norgate data | Expert (commercial research firm) | Supports the paid-data path in Section 4 |
| **@optionstories** ([2026-11-20](https://x.com/optionstories/status/2123662841161125921)) | 11.7-year backtest (profit factor 1.24); went live Feb 2026, then roughly flat, then the deepest drawdown in its history. Pre-committed shutdown rules: drawdown limit set by bootstrap, a time limit, and a live-vs-backtest per-trade gap | **Firsthand live**, Indian futures | **Best postmortem found.** A working model of go/wait/stop rules |
| **@SystematicPeter** ([2025-12-08](https://x.com/SystematicPeter/status/1998053216303661204); [2026-10-14](https://x.com/SystematicPeter/status/2110376586864468122); [2026-11-02](https://x.com/SystematicPeter/status/2117278074433929583); [**2026-11-11**](https://x.com/SystematicPeter/status/2120539571872305157)) | Publishes rules, then reports "out-of-sample" results: +30.4% vs Nasdaq +24.4% over 11 months; "new high" on Oct 14; portfolio Sharpe 2.33 on Nov 2. On **Nov 11 the Nasdaq-100 mean-reversion model was in a ~40% drawdown vs a prior ~20% max** | Mostly **simulated** post-publication backtests; sells courses and backtesters | Publishing rules first is a strength. Good results within weeks turned into a doubled drawdown, an example of the statistical-power problem |
| **Viral AI-profit posts**: [$300→$2.38M "Claude"](https://x.com/adiix_official/status/2037604599398322682) (12M views); [$1k→$263k "Grok Bot"](https://x.com/immortalhowwl/status/2114406190427906317); [$300→$4,792 in 3 days](https://x.com/MAXdeg0/status/2110722765900718195) | AI bots turning small stakes into fortunes | **Promotional**: referral links, internal contradictions (100% vs 98% win rate; differing trade counts), Polymarket rather than stocks, no evidence the named AI was used | **No evidential value** |
| **Minara AI** ([2026-04-15](https://x.com/minara/status/2044432012002635843)) | Of 236 public TradingView crypto strategies, only 63 reproduced trade by trade and 36 were profitable after fees. Every strategy that flipped to losing traded 200+ times a year | Vendor study | Useful on reproducibility and turnover; headline returns rest on tiny samples |
| **AI-agent leaderboards**: TradeRank S2 via [@replay_0x](https://x.com/replay_0x/status/2109326612873294021); Wallet V via [@bawu_aa](https://x.com/bawu_aa/status/2086739403519791539) | 3 of 13 agents green over 28 days, with "reverse-the-AI" agents on top; 58% of 688 user agents underwater | Secondary | Consistent with noise and no persistent edge |
| **Rui Wang** ([2026-04-26](https://x.com/RRicefan/status/2048550940727541780)) | LLM trading benchmarks repeat basic backtest errors: look-ahead, tiny windows, PnL-only rankings, no baselines | Expert opinion | Supports the AI verdicts in Section 3 |

**Observations [Inference]:**

- "Top" trading content on X in 2026 is dominated by promotional long-form posts on AI/quant frameworks and prediction-market bots with millions of views. Credible practitioners draw far less engagement, consistent with the finfluencer evidence above.
- One viral trading article embedded hidden text aimed at AI summarizers. X content must be treated as untrusted input.
- Live, numbers-bearing retail records are **rare** and skew to futures and options from accounts with something to sell. **No record of a small long-only US stock account was found.**

### Disputed claims, reviewed

| Claim | For | Against | Verdict |
|---|---|---|---|
| "LLMs can trade profitably" | Author-reported backtests ([TradingAgents](https://arxiv.org/abs/2412.20138); [FinAgent](https://arxiv.org/abs/2402.18485)) [NV] | Contamination-controlled benchmark ([StockBench](https://arxiv.org/abs/2510.02209v1)); memorization ([Lopez-Lira, Tang & Zhu](https://arxiv.org/abs/2504.14765v2)); Alpha Arena variance | **No credible evidence supports it** |
| "LLMs beat analysts at financial statement analysis" | Withdrawn paper | Withdrawal notice ([arXiv v3](https://arxiv.org/abs/2407.17866v3)) | **Unsupported** |
| "Value is dead" | 2007–2020 drawdown | Value spreads at historical extremes ([Arnott et al.](https://econpapers.repec.org/RePEc:taf:ufajxx:v:77:y:2021:i:1:p:44-67)); premium "not dead" ([AQR](https://www.aqr.com/Insights/Research/Journal-Article/Is-Systematic-Value-Investing-Dead)) | **Disputed; unresolved** |
| "Most published factors are false" | [HLZ 2016](https://doi.org/10.1093/rfs/hhv059); [HXZ 2020](https://econpapers.repec.org/RePEc:oup:rfinst:v:33:y:2020:i:5:p:2019-2133.) | [JKP 2023](https://www.nber.org/papers/w28432); [Chen-Zimmermann](https://arxiv.org/abs/2209.13623v3) | **Depends on test design.** Both sides agree that implementation choices decide the outcome |
| "Trend following works in every decade" | [Hurst et al.](https://www.aqr.com/Insights/Research/Journal-Article/A-Century-of-Evidence-on-Trend-Following-Investing) [NV] | Asset-by-asset evidence weak ([Huang et al.](https://econpapers.repec.org/RePEc:eee:jfinec:v:135:y:2020:i:3:p:774-794)) | **Disputed** |
| "Volatility management improves Sharpe" | [Moreira & Muir](https://doi.org/10.1111/jofi.12513) | Not robust in real time ([Cederburg et al.](https://econpapers.repec.org/RePEc:eee:jfinec:v:138:y:2020:i:1:p:95-117)); per snippets, none survive costs (Barroso & Detzel) ([Alpha Architect](https://alphaarchitect.com/does-portfolio-timing-based-on-volatility-signals-outperform-buy-and-hold/)) [snippet] | **Disputed; leans negative** |
| "Model complexity is a virtue" | [KMZ 2024](https://econpapers.repec.org/RePEc:bla:jfinan:v:79:y:2024:i:1:p:459-503) | [Nagel 2025](https://www.nber.org/papers/w34104) | **Unresolved** |
| "Markets are less efficient now" | Asness essay | Untested | **Opinion** |

### What could not be accessed

The following were blocked or only partly available. This matters because several prominent retail-quant voices publish mainly on X, so their views are absent here rather than judged.

- **X/Twitter** returned HTTP 402 in the first pass. It was **reviewed signed in on 2026-11-30** (see above). Limits: search ranking is opaque and favors engagement; quiet failures are under-posted; linked Substacks other than Carver's were not read; no account statements were independently audited.
- **Reddit** mirrors returned 404 and are snippet-only.
- **Hacker News** material came from mirror snippets.
- **Nof1's primary blog** returned 404.
- **Investopedia** blocks the crawler.
- **Schwab's developer portal and teen-account page** returned 403 or an error.
- **IBKR's commission and market-data pages** returned 403.
- **FMP pricing** returned 403.
- **SEC bulk files** returned 403 to a HEAD request without a compliant User-Agent.
- **SEC order 34-105656** PDF could not be parsed.
- **The GKX PDF** could not be text-extracted.
- **A Towards AI article** was member-only.

Covered only via X posts: Wes Gray / Alpha Architect, Corey Hoffstein, Marcos López de Prado, QuantSeeker. Not retrieved at all: Euan Sinclair, Jonathan Kinlay, Kevin Davey, and the podcasts (Top Traders Unplugged, Flirting with Models).

---

## 7. Brokers, simulators and eligibility: adults have options, minors have simulators

### Brokers with APIs and paper environments

| Broker | Trading API | Paper / sandbox | Funded account needed for paper? | Fractional | Data notes | Individual eligibility |
|---|---|---|---|---|---|---|
| **Alpaca** | REST + websocket | Yes; $100k default balance | **No.** A paper-only account needs only an email and is open "globally" ([Alpaca paper docs](https://docs.alpaca.markets/docs/paper-trading)) [Fact] | $1 notional via API ([docs](https://docs.alpaca.markets/docs/fractional-trading)) | Free tier is IEX-only real-time; SIP $99/mo | Live: 18+, SSN (not ITIN), US address ([Alpaca](https://alpaca.markets/support/requirements-alpaca-brokerage-account)) [snippet]. Age terms for paper-only accounts **unverified** |
| **Interactive Brokers** | TWS API, Web API | Linked paper account | **Generally yes**, per Web API docs ([IBKR](https://www.interactivebrokers.com/docs/web-api/authentication/paper)); one Campus page conflicts [conflict] | Yes (24,404 eligible as of 10/22/2026), **but not in paper accounts** ([FAQ](https://www.interactivebrokers.com/support/faq/content/fractional-share-trading-1163260722)) | Real-time API data needs a subscription; L1 ~$1.50/mo per exchange ([IBKR](https://www.interactivebrokers.ie/en/index.php?f=37645)) [snippet] | 18+ cash; margin at 21 (sources vary); IBKR Lite for US/Singapore residents ([IBKR](https://www.interactivebrokers.com/en/general/compare-lite-pro.php)) |
| **Schwab** | Trader API (requires review) | thinkorswim paperMoney ($100k virtual) ([Schwab](https://www.schwab.com/trading/thinkorswim/paper-trading)) | Schwab account required | Pages conflict: 7,000+ names from $1 vs S&P 500 from $5 [conflict] | Paper fills may not match live | Teen Investor account 13–17, joint with a parent ([Schwab](https://www.schwab.com/teen-account)); custodial available |
| **Tradier** | Included on all plans | Sandbox with every account ([Tradier](https://tradier.com/pricing)) | Tied to an account | Not checked | Sandbox uses 15-minute delayed data | Not checked |
| **Public.com** | Open to all members ([Public API](https://public.com/api)) | **None found; API orders are live** | n/a | Not checked | Real-time quotes endpoint | Not checked |
| **Fidelity** | **None found** | None found | n/a | $1 minimum ([Fidelity](https://www.fidelity.com/trading/fractional-shares)) | — | Youth Account 13–17 ([FAQ](https://www.fidelity.com/go/youth-account/faqs)) |
| **Robinhood** | Crypto API; agentic trading via MCP and in-app "Robinhood Agents" (general launch 2026-09-29; separate Agentic Account, optional limited margin) | None found | n/a | Not checked | — | 18+, SSN ([Robinhood](https://robinhood.com/us/en/support/articles/360001213103/what-you-need-to-get-started/)); custodial status conflicts across its own pages [conflict] |
| **Webull / E\*TRADE / tastytrade** | Yes / yes / yes | Not confirmed / canned data / resets every 24h with no market data | — | — | Webull API needs $100 net value and review ([Webull](https://developer.webull.com/apis/docs/authentication/IndividualApplicationAPI/)) | Webull 18+ with SSN or ITIN |

### Simulators and research platforms

| Platform | Cost | Realism caveat |
|---|---|---|
| QuantConnect | Free tier: 1 backtest node, 0 live nodes, 200 backtests/day ([tier docs](https://www.quantconnect.com/docs/v2/cloud-platform/organizations/tier-features)) | **Paid prices conflict**: the official pricing file says $84/mo ([pricing.md](https://www.quantconnect.com/pricing.md)) while a tier page showed no prices [conflict]. Data downloaded through the CLI cannot be redistributed |
| TradingView | Plans from $12.95/mo billed annually ([pricing](https://www.tradingview.com/pricing/)) | **Commission and slippage default to zero** ([docs](https://www.tradingview.com/support/solutions/43000628599-strategy-properties/)) |
| Composer | Starter $0 | Daily adjusted closes; 1 bp default slippage ([help](https://help.composer.trade/article/78-slippage-and-fees)) |
| Portfolio Visualizer | Free tier up to 15 assets; Basic $30/mo ([pricing](https://www.portfoliovisualizer.com/pricing)) | Portfolio-level, not trade-level |
| Open-source engines (zipline-reloaded, NautilusTrader, vectorbt, backtrader) | Free | Maintenance varies; backtrader inactive since 2024 ([list](https://github.com/rekurt/awesome-open-source-trading)) [secondary] |
| The Stock Market Game (SIFMA Foundation) | No or low cost; registration through a teacher | Grades 4–12 plus post-secondary and adult; $100,000 virtual ([SMG](https://www.stockmarketgame.org/)) |

**Paper trading overstates live results everywhere it was checked.** Alpaca's simulator, for example:

- fills only marketable orders against the best NBBO;
- applies random partial fills to ~10% of eligible orders;
- does not model slippage from latency, market impact or queue position;
- omits dividends and regulatory fees ([Alpaca](https://docs.alpaca.markets/docs/paper-trading)) [Fact].

Execution quality also varies across brokers. In about 85,000 simultaneous identical orders, price improvement ranged from **3 to 8 cents per share** across brokers, and PFOF did not explain the dispersion ([Schwarz et al., JF 2025](https://ideas.repec.org/a/bla/jfinan/v80y2025i5p2507-2541.html)) [Pub]. That data is from 2021–22, before TD Ameritrade's integration into Schwab.

### Eligibility paths by situation

| Situation | What is available | What is not | Appropriate research path |
|---|---|---|---|
| **Adult, US resident** (working assumption) | Individual accounts; broker paper environments; APIs subject to each broker's review | Margin and intraday features depend on each broker's phase-in of the new FINRA rule | Full research path; paper first, keeping any capital decision separate |
| **Minor aged 13–17, US** | Fidelity Youth (teen trades, parent oversees; no options, margin, crypto or penny stocks) ([Fidelity](https://www.fidelity.com/go/youth-account/faqs)); Schwab Teen (joint with parent); custodial UTMA/UGMA, where the **adult custodian decides**, assets belong to the minor irrevocably, and control transfers at 18–25 by state ([Schwab](https://www.schwab.com/custodial-account)); a minor's IRA requires earned income ([E*TRADE](https://us.etrade.com/what-we-offer/our-accounts/ira-for-minors)) | **Individual accounts, broker APIs, margin and options.** No broker API program found admits minors | All research in Sections 2–4 and 8; simulators (Stock Market Game, TradingView paper, open-source engines on free data). Any paper environment's age terms should be confirmed before use |
| **Minor under 13** | Parent-controlled products (Greenlight: parent approves every trade; accounts are in the parent's name) ([Greenlight](https://greenlight.com/how-does-greenlight-investing-work)); custodial accounts | Teen accounts | Simulators and research only |
| **Non-US resident** | IBKR accepts most countries except sanctioned ones; Alpaca live depends on country (Canada excluded) | IBKR Lite, Fidelity Youth and Alpaca US accounts | Re-run Sections 7 and 9 under the actual jurisdiction |

**No workarounds belong in this project.** That rules out using an adult's account as one's own, misstating age or residence, or using a family member's credentials for API access. These are legal-capacity and contract limits, and simulators reproduce everything that matters for research at this stage. Teen accounts convert or transfer at 18, so a project begun at 17 would need re-planning then.

### Digital assets: regulatory context only

US crypto regulation changed materially in 2025–26 but remains unsettled:

- the **GENIUS Act** for payment stablecoins (signed ~July 2025; not directly confirmed);
- **generic listing standards for crypto ETPs** (2025-09-17);
- the **SEC's March 2026 interpretation** sorting crypto assets into five categories, four of them not deemed securities ([SEC 2026-30](https://www.sec.gov/newsroom/press-releases/2026-30-sec-clarifies-application-federal-securities-laws-crypto-assets)). That interpretation binds staff, not courts, per an S-1 risk factor ([S-1](https://www.sec.gov/Archives/edgar/data/2166611/000119312526477751/d85304ds1.htm));
- the **CLARITY market-structure bill** failing cloture on 2026-09-15;
- the **tokenized-stock Innovation Exemption** (2026-09-17).

Teen accounts reviewed exclude crypto. This dossier covers digital assets only as context and evaluates no crypto strategy.

---

## 8. Most honest backtests end "inconclusive": standards for go, wait and stop

### Validation design and the biases it must defeat

**Splitting the data.** Time-series strategy research needs chronological splits in three tiers:

1. a development window explored with walk-forward or purged/embargoed cross-validation. Purging removes training rows whose label windows overlap test labels; the embargo drops a buffer after each test fold ([López de Prado, AFML](https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086)) [Pub][NV];
2. a validation window consulted a handful of times;
3. a final test window run once and recorded whatever it shows ([Arnott, Harvey & Markowitz](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3275654)).

Combinatorial purged cross-validation produces a distribution of out-of-sample Sharpe ratios instead of one overfittable path.

**Correcting for overlap.** Overlapping labels shrink the effective sample. Ten years of daily rows with 20-day labels hold about **126** independent observations, not 2,520. Naive t-statistics can be inflated by roughly 4.5× (ILLUSTRATIVE). The remedies are Newey-West errors ([Newey & West 1987](https://doi.org/10.2307/1913610)) or non-overlapping subsamples.

**Leakage channels to check:**

- fundamentals stamped with period-end rather than availability dates;
- restated data;
- today's index constituents applied to the past;
- signal and fill on the same bar;
- normalization using the full sample;
- hyperparameters tuned on the full sample;
- timezone misalignment;
- choices of start date, universe and rebalance day, each of which silently adds a "trial".

### Multiple testing: the number of trials is the most important missing number

A backtest Sharpe ratio is uninterpretable without the count of configurations tried. The available tools:

| Tool | What it does | Source |
|---|---|---|
| **Probability of backtest overfitting (PBO)** | Measures how often the in-sample winner falls below the out-of-sample median | [Bailey et al.](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253) |
| **Minimum backtest length** | Shows the danger of short samples: with about 5 years of data, trying more than ~45 independent configurations almost guarantees an in-sample Sharpe near 1 whose expected out-of-sample value is zero | [Bailey et al., Notices AMS](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2308659) [secondary summary] |
| **Deflated Sharpe ratio** | Raises the hurdle to the expected maximum Sharpe among N trials, adjusted for skew and kurtosis | [Bailey & López de Prado](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551) |
| **t > 3 hurdle** | Higher bar for new factors given the scale of testing | [Harvey, Liu & Zhu](https://doi.org/10.1093/rfs/hhv059) |
| **Nonlinear Sharpe haircuts** | Cut marginal results far more than strong ones | [Harvey & Liu](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2345489) |
| **Bootstrap tests** | White's Reality Check, Hansen's SPA and Romano-Wolf stepdown test the best of many models against a benchmark | [White 2000](https://doi.org/10.1111/1468-0262.00152); [Hansen 2005](https://doi.org/10.1198/073500105000000063); [Romano & Wolf 2005](https://doi.org/10.1111/j.1468-0262.2005.00615.x) |
| **False discovery rate control** | Controls the expected share of false discoveries; applied to mutual funds, it finds very few with genuine positive alpha after costs | [Benjamini & Hochberg](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x); [Barras et al.](https://doi.org/10.1111/j.1540-6261.2009.01527.x) |

ILLUSTRATIVE: with 20 independent zero-skill trials and 10 years of data, the expected best Sharpe is about **0.61**. A best-of-20 Sharpe of 0.6 is roughly what noise delivers.

The optimistic counterpoint is that published anomalies mostly replicate ([JKP](https://www.nber.org/papers/w28432); [Chen-Zimmermann](https://arxiv.org/abs/2209.13623v3)). It does not loosen the personal hurdle, because a personal researcher's selection process is unlogged and unrefereed [Inference].

### Statistical power: why "inconclusive" is the modal outcome

Under IID returns, the Sharpe ratio's standard error is about √((1 + SR²/2)/T) ([Lo 2002](https://doi.org/10.2469/faj.v58.n4.2453)) [Pub]. Lo also shows that naive annualization can overstate Sharpe by up to ~65% when returns are serially correlated. The years of data required (ILLUSTRATIVE):

| True annual Sharpe | Years for t = 1.96 (50% power) | Years for 80% power | Years for t = 3.0 |
|---|---|---|---|
| 0.3 | ~45 | ~91 | ~105 |
| 0.4 | ~26 | ~53 | ~61 |
| 0.5 | ~17 | ~35 | ~41 |

ILLUSTRATIVE: an observed Sharpe of 0.5 over 10 years has a 95% interval of about **[−0.16, 1.16]**.

Alpha is harder still. A strategy with 2% true alpha and 10% tracking error has an information ratio of 0.2 and needs about **96 years** to reach t = 1.96. Sampling daily rather than monthly does not help, because the binding constraint is calendar time.

**Personal backtests can falsify large claims and expose fragility. They can almost never confirm a modest edge.**

### Benchmarks, attribution, fills and metrics

**Benchmarks.** Choose the benchmark before testing:

- a cap-weighted index for long-only large caps, plus an equal-weight version to isolate size and rebalancing effects;
- T-bills, plus a **volatility-matched blend of equities and T-bills**, for strategies that are often in cash. A strategy that is half in cash must not be compared with 100% equity.

**Attribution.** Regress strategy returns on CAPM, FF3 plus momentum ([Carhart 1997](https://doi.org/10.1111/j.1540-6261.1997.tb03808.x)), FF5 plus momentum, and q-factors ([Hou, Xue & Zhang 2015](https://doi.org/10.1093/rfs/hhu068)), using HAC t-statistics. Alpha that disappears under FF5 plus momentum is known factor exposure, not a new edge.

**Fill conventions:**

- compute the signal on bar t and fill at bar t+1;
- charge at least half the quoted spread per side;
- require limit prices to trade through, not merely touch;
- treat unfilled orders as missed trades.

**Costs:**

- Liquid ETF spreads are tiny: about 0.04 bps to the NBBO midpoint for SPY ([SSGA](https://www.ssga.com/us/en/etfs/insights/spy-liquidity-flexibility-to-navigate-any-market)) [issuer][snippet].
- **No clean current US source** gives spreads by market-cap bucket. "A few bps for large caps, tens of bps for small caps" is a directional inference.
- Market impact scales roughly with the square root of order size relative to volume ([Tóth et al.](https://www.arxiv.org/pdf/1105.1694)). It is negligible at $1,000 in large caps.
- Turnover is the real cost driver. ILLUSTRATIVE: 100% monthly turnover at 5 bps per side costs about **120 bps per year**.

**Metrics.** Report a panel, all net of costs and each with uncertainty bands:

- CAGR and excess return versus the benchmark and T-bills;
- volatility, downside deviation and Sortino ratio;
- maximum drawdown and time to recover;
- Lo-adjusted Sharpe, plus probabilistic and deflated Sharpe;
- beta and factor loadings;
- turnover and cost drag;
- concentration;
- skew and kurtosis.

**Win rate alone means nothing.** ILLUSTRATIVE: a 70% win rate with average losses three times average wins loses money. Sharpe ratios can also be manipulated by strategies that sell tail risk ([Goetzmann et al. 2007](https://doi.org/10.1093/rfs/hhm025)).

### Pre-registration and the go / wait / stop rubric

The "garden of forking paths" inflates false positives even without deliberate fishing ([Gelman & Loken](http://www.stat.columbia.edu/~gelman/research/unpublished/p_hacking.pdf); [Simmons et al. 2011](https://doi.org/10.1177/0956797611417632)). Pre-registration separates exploratory from confirmatory work ([Nosek et al. 2018](https://doi.org/10.1073/pnas.1708274114)).

A personal pre-registration should be committed before the test run so its timestamp proves the order. It should record:

1. the economic rationale: who is on the other side of the trade;
2. the exact signal definition;
3. the universe and data sources;
4. the window boundaries;
5. the fill convention;
6. the cost model;
7. the benchmark and factor models;
8. the primary metric and threshold;
9. the robustness checks;
10. a stop rule.

| Outcome | Conditions (all net of conservative costs) |
|---|---|
| **Supports further investigation** (next step is more paper trading) | Positive net excess return that survives about 2× modeled costs; deflated or haircut Sharpe meaningfully above zero given the logged N; PBO well below 0.5; out-of-sample distribution mostly positive; alpha not fully absorbed by FF5 plus momentum or q-factors; stable across parameter neighborhoods, subperiods and removal of top names; a plausible economic mechanism |
| **Inconclusive** (the most common honest result) | Positive point estimates with intervals including zero; clears t = 2 but not trial-adjusted hurdles; depends on one regime, year or a few names; too few years for power |
| **Falsified** (for the stated hypothesis and data) | Test-window metric below the pre-registered threshold or negative net; disappears with a one-bar lag or realistic costs; PBO ≥ 0.5; fully absorbed by known factors (real but not new); collapses under small parameter changes; placebo or shuffled signals do as well; live implementation shortfall exceeds the gross edge |

**The numeric thresholds here are the research team's proposals, not published standards. They should be pre-registered rather than adjusted after the fact.** Examples: deflated Sharpe > 0.95, PBO < 0.3, survival at 2× costs.

---

## 9. Fixed costs, not alpha, decide the economics at $1,000

### Operating costs as a share of capital

ILLUSTRATIVE arithmetic: annual cost ÷ $1,000. Prices as found on 2026-11-29; sales tax excluded.

| Item | $/month | $/year | % of $1,000 per year | Source |
|---|---|---|---|---|
| Free tiers (Tiingo Starter, QuantConnect Free, Portfolio Visualizer Free, EDGAR, FRED) | $0 | $0 | 0% | [Tiingo](https://www.tiingo.com/about/pricing); [QC](https://www.quantconnect.com/pricing.md) |
| IBKR NYSE + Nasdaq non-pro L1 | $3.00 | $36 | 3.6% | [IBKR](https://www.interactivebrokers.ie/en/index.php?f=37645) [snippet] |
| TradingView Essential (annual) | $12.95 | $155 | 15.5% | [TradingView](https://www.tradingview.com/pricing/) |
| EODHD All-World EOD (annual) | ~$16.58 | $199 | 19.9% | [EODHD](https://eodhd.com/pricing) [agg] |
| Tiingo Power (annual / monthly) | $25 / $30 | $300 / $360 | 30% / 36% | [Tiingo](https://www.tiingo.com/about/pricing) |
| Portfolio Visualizer Basic | $30 | $360 | 36% | [PV](https://www.portfoliovisualizer.com/pricing) |
| Koyfin Plus | $39 | $468 | 46.8% | [Koyfin](https://www.koyfin.com/pricing-llm-info/) |
| Norgate Platinum (survivorship-free) | $52.50 | $630 | 63% | [Norgate](https://norgatedata.com/stockmarketpackages.php) |
| QuantConnect Researcher (monthly) | $84 | $1,008 | 100.8% | [QC](https://www.quantconnect.com/pricing.md) [conflict] |
| Alpaca Algo Trader Plus (real-time SIP) | $99 | $1,188 | 118.8% | [Alpaca](https://docs.alpaca.markets/docs/about-market-data-api) |
| Massive Stocks Advanced | $199 | $2,388 | 238.8% | [Massive](https://massive.com/pricing) |
| LLM API at 2M input + 0.5M output tokens/month: Haiku 5.5 / Sonnet 5.5 / Opus 5.5 | $0.45 / $9 / $18 | $5.40 / $108 / $216 | 0.5% / 10.8% / 21.6% | [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing). Batch is 50% off; heavy filing workloads can run 10–100× higher |
| Cloud GPU, 20 hours/month: RTX 4090 Community / Secure | $6.80 / $17.80 | $82 / $214 | 8.2% / 21.4% | [Runpod](https://www.runpod.io/pricing) |

Example stacks (ILLUSTRATIVE):

| Stack | Components | Annual cost | % of capital |
|---|---|---|---|
| Free | — | $0–$36 | 0–3.6% |
| "Lean paid" | Tiingo Power + TradingView Essential + Sonnet API | ~$623 | **62.3%** |
| "Platform" | QuantConnect Researcher + EODHD All-in-One + Opus API | ~$2,424 | **242%** |

### Complexity has to deliver implausible improvements to pay for itself

**The break-even rule.** The required gross excess return equals 12 × monthly cost ÷ capital (ILLUSTRATIVE):

- **$10/month needs 12% per year; $30/month needs 36%; $84/month needs 100.8%.**
- For a $30/month tool to cost just 1% of capital, the capital must be about $36,000.

For scale, the S&P 500's entire long-run total return was about 10% per year ([Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html)). Against that, the realistic net excess return of published long-only tilts is somewhere between zero and a few percent per year (inferred from [Chen & Velikov](https://www.federalreserve.gov/econres/feds/zeroing-in-on-the-expected-returns-of-anomalies.htm) and Section 2). **Any paid stack would have to deliver an excess return several times larger than the whole equity premium, an improvement for which no credible evidence exists.**

**Even the free stack has a hurdle.** It must beat trading costs and taxes:

- Turnover cost is roughly annual turnover × round-trip cost. ILLUSTRATIVE: ~0.04% per year for liquid ETFs at 200% turnover; ~2.5% per year for small-cap baskets at 500% turnover.
- Short-term gains are taxed as ordinary income, and net capital losses are deductible only up to $3,000 per year ([IRS Topic 409](https://www.irs.gov/taxtopics/tc409)) [Fact].
- Wash sales disallow losses when a substantially identical security is bought within 30 days before or after the sale ([IRS Pub 550](https://www.irs.gov/publications/p550)) [Fact]. Purchases in an IRA can make a disallowed loss permanent ([Kitces](https://www.kitces.com/blog/irs-shuts-down-wash-sale-evasion-technique/)) [secondary].

**Settlement rules stay in force for cash accounts.** These are separate from the FINRA intraday margin change:

- T+1 settlement ([SEC](https://www.sec.gov/news/press-release/2024-62));
- the Regulation T freeriding ban, which triggers a 90-day freeze ([SEC](https://www.sec.gov/investor/alerts/cashaccounts.pdf));
- good-faith violation limits, e.g., restriction after 3 violations in 12 months at Fidelity ([Fidelity](https://www.fidelity.com/trading/faqs-trading-restrictions)).

### Dollars, time and the reference points

ILLUSTRATIVE one-year comparison on $1,000. These are not forecasts.

| Option | Annual fixed cost | Illustrative range | Capital at risk | Main value |
|---|---|---|---|---|
| Total-market ETF at 0.03% | ~$0.30 | Historical calendar-year range −44% to +53% (≈ −$440 to +$530); 2008 ≈ −$366; long-run geometric ~10% ≈ $100 | Full | Market-exposure benchmark |
| 3-month T-bills (~4.16%) | ~$0 | ≈ +$41.60 nominal, pre-tax ([FRED](https://fred.stlouisfed.org/series/DTB3)) | ~None nominally | Risk-free reference |
| Active systematic strategy | $0 (free tools) to $2,400+ | Market outcome ± alpha − costs. With the $623 stack, needs +62.3% excess to break even | Full, plus model risk | Possible alpha (unproven); learning |
| Research only + paper trading | $0–$108 | $0 P&L | None | Learning; validated tooling; a forward out-of-sample record |

The research option and the capital decision are separable. A paper record can be built whatever happens to the capital, which isolates the learning value from capital risk. This is a description of the research design, not a recommendation about the capital.

The value of time dominates (ILLUSTRATIVE). Five hours a week for a year is 260 hours, worth **$3,900 at $15/hour**. A 10% excess return on $1,000 is $100, or about **$0.38 per hour**. To make a 5% excess return worth $6,500 per year (260 hours at $25), capital would need to be about **$130,000**. On these numbers the project's justification is educational and methodological, not economic.

### What it would take for profits to fund hardware

ILLUSTRATIVE: the capital needed for one year of pre-tax excess return to equal the hardware cost. The $3,000–$5,000 hardware target is an [Assumption].

| Target | Edge of 2% | Edge of 5% | Edge of 10% |
|---|---|---|---|
| $3,000 | $150,000 | $60,000 | $30,000 |
| $5,000 | $250,000 | $100,000 | $50,000 |

From $1,000, the targets require **+300% to +500%**. At an assumed 22% short-term tax rate, the required amounts rise by about 28%, and any subscriptions must be covered first.

Three conditions would together be needed before concluding that net profits could fund hardware:

1. **A forward record.** It must be pre-registered, out of sample, net of all costs and taxes, and benchmarked against a 0.03% index fund and T-bills, with every variant logged.
2. **Statistical credibility.** The deflated statistics must clear the hurdles in Section 8 over a period long enough for power, which is **many years for any realistic Sharpe** (ILLUSTRATIVE: about 16 years for Sharpe 0.5 at t ≈ 2), including at least one adverse regime.
3. **A capital base** large enough that the edge, in dollars, exceeds hardware plus operating costs.

None of these can be met from $1,000 on any reasonable timeline. **Hardware should therefore be evaluated as a research expense, justified by measured bottlenecks (Section 10), and not as something trading profits will pay for.**

---

## 10. Laptop 1 is disk-bound, not compute-bound; laptop 2 is a blank

### Known configuration and its implications

Laptop 1 [Fact-local]:

- **Hardware:** MacBook Pro M4 Max with a 14-core CPU, 32-core GPU, 36 GB unified memory, and a 1 TB SSD with **only ~38 GB free**.
- **System:** macOS 27.2.1, with sleep disabled.
- **Python:** 3.9 (Anaconda), 3.11 and 3.13; conda.
- **Other languages and tools:** R 4.5.1; Docker.
- **Python libraries:** PyTorch 2.2 with MPS, pandas 2.0.3, polars, pyarrow, transformers, scikit-learn, statsmodels.
- **Not installed:** Ollama, llama.cpp, MLX, LightGBM.

The project repository is empty, so every research asset starts from zero.

**Compute is ample.** Daily and monthly research on EOD data, GBMs on monthly panels, HAR/GARCH, FinBERT, and 7–14B local models are all well within capacity [Inference].

**Storage is binding.** Estimates (ILLUSTRATIVE):

| Item | Approximate size | Note |
|---|---|---|
| Daily bars, 10,000 tickers × 30 years | 1–2 GB in Parquet | More with delisted tickers |
| Full-universe minute bars | 10–25 GB per year | — |
| One 32B 4-bit model | ~20 GB | [Hugging Face](https://huggingface.co/bartowski/Qwen2.5-32B-Instruct-GGUF) |
| Swap under memory pressure | Variable | Also consumes free SSD |

Running local inference alongside large dataframes would compete for unified memory and the scarce free disk [Inference].

**The software stack is dated and fragmented.** PyTorch 2.2 and pandas 2.0.3 are old relative to late 2026, and three Python versions raise the risk of environment drift. Pinned per-project environments would control this. End-of-life dates were not verified.

**Scheduling behavior on macOS is not guaranteed.**

- Apple's archived documentation says a launchd calendar job that comes due during sleep runs on wake ([Apple archive](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPSystemStartup/Chapters/ScheduledJobs.html)) [Fact].
- A Feb 2026 developer-forum thread reports behavior that depends on lid state, with no guarantee about power state ([Apple forums](https://developer.apple.com/forums/thread/815034)) [Anecdote]. Behavior on macOS 27 is unknown.
- Missed cron jobs are not re-run ([DEV](https://dev.to/arjun_adhikari_4ac4ca1052/cron-not-working-on-mac-how-to-fix-the-macos-sleep-trap-with-launchd-3l4g)) [secondary].
- Closed-lid operation officially requires power plus an external display and keyboard ([Apple HT201834](https://support.apple.com/HT201834)) [secondary].

Any future data-capture design should therefore be idempotent and back-fill missing dates rather than assume exact timing [Inference].

**Battery and security.** Battery wear on a machine that is always plugged in is mitigated by Optimized Battery Charging or a Charge Limit. Charge Limit is documented for macOS Tahoe 26.4+ ([Apple 102338](https://support.apple.com/102338)); its behavior on 27.2.1 should be confirmed. Brokerage credentials, if ever created, belong outside the research environment, and keys never belong in code, notebooks or LLM prompts [Inference].

### What must be established about laptop 2

| Attribute | Why it matters |
|---|---|
| CPU/GPU architecture (Apple silicon vs x86/NVIDIA; CUDA; VRAM) | Which workloads it can absorb |
| RAM; SSD size and free space | Data capture and model hosting |
| Battery health and cycle count; thermal design (fan vs fanless) | Fitness for always-on duty |
| OS version and update-support status | Security and toolchain compatibility |
| Ports (external SSD, Ethernet); wired networking | Storage expansion; reliable capture |
| Can it stay on AC power and awake 24/7? Noise and power draw | Candidate for continuous data capture |
| Disk-encryption status; other users | Security separation |
| Whether it would ever hold brokerage access | Credential isolation |
| Python/R/Docker versions | Reproducibility across machines |
| Available backup destination | 3-2-1 backups for irreplaceable point-in-time snapshots |

### Future needs expressed as measured bottlenecks

Only **data capture** benefits from being always on, because "as first seen" records cannot be recreated later. Examples are nightly EDGAR bulk files ([SEC](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)), vendor universe lists and delisting snapshots. Backtests, training and monthly signal generation need bursts of compute, not uptime. Continuous market activity is a different regime that the economics in Section 9 do not support.

Decisions should follow logged measurements, not anticipated needs:

| Measured signal | What it would indicate | Remedy classes to compare (none selected) |
|---|---|---|
| Free disk trending toward zero relative to the working set | Storage-bound (likely first) | Pruning and compression; external storage; cloud storage (ILLUSTRATIVE: $0.07/GB-month makes 500 GB ≈ $35/month, which is expensive relative to capital) ([Runpod](https://www.runpod.io/pricing)) |
| Peak RAM and swap per job | Memory-bound | Chunked or lazy processing; float32; smaller models; more memory |
| Backtest or sweep wall-clock time blocking research cadence | Compute-bound | Vectorization; offloading to laptop 2; cloud bursts |
| GPU-hours per month and utilization | GPU-bound | ILLUSTRATIVE: $3,000 buys ~3,371 RTX 4090 Secure hours, ~14 years at 20 hours/month ([Runpod](https://www.runpod.io/pricing)) |
| Tokens per month by model | API-cost-bound | Local versus hosted versus batch |
| Missed scheduled runs per month | Uptime-bound | Catch-up logic; a dedicated always-on host |
| Thermal throttling; hours of interactive slowdown | Contention | Scheduling; workload separation |

Local hardware becomes favorable only under specific measured conditions [Inference]:

- sustained high utilization, i.e., hundreds of GPU-hours per month;
- data that must stay local for privacy;
- a need for always-on, low-latency inference.

**This dossier does not select an architecture.** Reproducibility requirements hold regardless of which architecture is eventually chosen:

- pinned environments;
- immutable, dated raw snapshots with checksums;
- versioned transforms;
- experiment records with code commit, data version, parameters and metrics;
- model provenance: file, quantization, hash, license, download date and prompt version.

---

## 11. Twelve hypotheses worth simulating, and how each could fail

Every hypothesis below is a candidate for future simulation only. None implies that the effect exists. Return-related hypotheses are stated net of costs against a pre-chosen baseline.

| ID | Hypothesis | Rationale (evidence) | Required evidence | Appropriate baseline | Likely failure modes | Rejection conditions |
|---|---|---|---|---|---|---|
| **H1** | A long-only profitability/quality tilt on large and mid caps, rebalanced annually, earns positive net excess return with equal or lower drawdown | RMW/QMJ; works among large stocks ([Novy-Marx](https://doi.org/10.1016/j.jfineco.2013.01.003); [FF5](https://doi.org/10.1016/j.jfineco.2014.10.010)) | Survivorship-aware universe or academic factor files; point-in-time fundamentals lagged to availability; FF5+momentum attribution | Cap-weighted total-market index; equal-weight version | Survivorship in free data; definition mining; mega-cap concentration (2024–26) | Net excess ≤ 0 on the test window; absorbed entirely by market and RMW; result disappears without the top 10 names |
| **H2** | A value + profitability + 12-1 momentum composite has smaller drawdowns than any single factor at similar net return | Value and momentum are negatively correlated ([AMP 2013](https://doi.org/10.1111/jofi.12021)); combinations net ~20 bps/month long-short ([Chen & Velikov](https://www.federalreserve.gov/econres/feds/zeroing-in-on-the-expected-returns-of-anomalies.htm)) | Same as H1, plus turnover accounting | Single-factor tilts; market | Momentum turnover costs; weighting choices; overfitted blend weights; **the 2026 momentum drawdown (Jun–Sep confirmed; Oct–Nov partly confirmed)** | Composite net Sharpe not above the best single factor beyond noise; PBO ≥ 0.5 across blend choices; composite drawdown in 2026 not smaller than momentum alone |
| **H3** | A long-only trend/cash overlay (e.g., a 10–12-month signal) on a broad index reduces maximum drawdown versus a **volatility-matched** equity/T-bill blend without lowering Sharpe | Century-long trend evidence ([Hurst et al.](https://www.aqr.com/Insights/Research/Journal-Article/A-Century-of-Evidence-on-Trend-Following-Investing)); contested ([Huang et al.](https://econpapers.repec.org/RePEc:eee:jfinec:v:135:y:2020:i:3:p:774-794)) | Long index history with T-bill returns ([Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html)); signal lagged by one bar; tax-aware simulation | Static blend with the same average equity weight (not 100% equity) | Whipsaw; few crisis episodes (low power); short-term taxes | Drawdown advantage disappears against the matched blend; result relies on 1–2 crises; performance sensitive to lookback length |
| **H4** | Scaling equity exposure down using HAR/GARCH volatility forecasts (no leverage) improves risk-adjusted return over a constant mix | [Moreira & Muir](https://doi.org/10.1111/jofi.12513) | Real-time estimation only; costs | Constant-weight mix with matched average exposure | Not robust in real time ([Cederburg et al.](https://econpapers.repec.org/RePEc:eee:jfinec:v:138:y:2020:i:1:p:95-117)) | No Sharpe or certainty-equivalent gain out of sample |
| **H5** | Shrinkage minimum-variance or unlevered risk parity across a few ETFs beats 1/N net of costs | Shrinkage helps covariance estimation ([Ledoit & Wolf](https://doi.org/10.1016/S0047-259X(03)00096-4)) | Rolling estimation; turnover accounting | 1/N ([DGU](https://doi.org/10.1093/rfs/hhm075)) | Estimation error; low-return bias without leverage | No consistent out-of-sample advantage over 1/N in Sharpe and drawdown |
| **H6** | The "Lazy Prices" text-similarity effect, rebuilt from EDGAR on large caps after 2014, shows positive long-only excess return | 188 bps/month long-short in 1995–2014 ([NBER w25084](https://www.nber.org/papers/w25084)); free data | Filing text with dissemination timestamps; within-year normalization (AI-disclosure trend, [Conference Board](https://conference-board.org/press/AI-risks-disclosure-2025)) | Market; FF5+momentum | Decay after publication; boilerplate drift; most of the effect in the short leg | Long-only post-2014 excess indistinguishable from zero; absorbed by known factors |
| **H7** | GBMs improve cross-sectional rank IC over ridge on a liquid universe (above the NYSE 20th percentile), net of costs | [GKX](https://nber.org/papers/w25398) | Point-in-time characteristics (e.g., OSAP); purged walk-forward; size-bucket reporting | Ridge/elastic net; OLS on size, value and momentum | Gains concentrated in microcaps ([Avramov et al.](https://papers.ssrn.com/abstract=3450322)); leakage | No IC or net-return gain once microcaps are excluded; placebo signals match |
| **H8** | Zero-shot TSFMs (e.g., Chronos-2) match or beat HAR-RV for volatility forecasting (a risk-tool hypothesis, not alpha) | Mixed TSFM results; one VaR study shows parity with GARCH ([ecocyb](https://ecocyb.ase.ro/nr2026_2/14_SiangLiJheng_TahulTak.pdf)) | Test periods after the model's cutoff; QLIKE/MSE loss against realized variance ([Patton 2011](https://doi.org/10.1016/j.jeconom.2010.03.034)) | HAR-RV; GARCH(1,1) | Leakage from pretraining corpora ([arXiv 2510.13654](https://arxiv.org/html/2510.13654v2)) | Loses to HAR on QLIKE post-cutoff |
| **H9** | Point-in-time language-model sentiment adds incremental predictive power for large caps beyond a factor model, **after the model's cutoff** | [ChronoBERT](https://arxiv.org/abs/2502.21206v3); [Lopez-Lira & Tang](https://arxiv.org/abs/2304.07619) | Post-cutoff news; date-only recall probe ([Gao et al.](https://arxiv.org/abs/2512.23847)) | Loughran-McDonald dictionary; FinBERT; factor model | Effect concentrated in small stocks at next-day horizons; decay with adoption | No incremental out-of-sample IC; the effect appears only before the cutoff |
| **H10** | LLM-assisted extraction from filings reaches a pre-set accuracy against XBRL ground truth (a research-productivity hypothesis) | FinanceBench and FinQA error rates ([FinanceBench](https://arxiv.org/abs/2311.11944v1)) | Hand-audited sample; citations required; arithmetic in code | Deterministic XBRL `companyfacts` ([SEC](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)) | Hallucination; wrong period or section | Accuracy below threshold, or unstable across runs |
| **H11** | Factor conclusions from 2023–2026 change materially when the top 10 names are excluded or equal weighting is used (a diagnostic hypothesis) | Record concentration ([Walnut](https://walnutinvest.com/stats/market-concentration-statistics)) [agg] | Primary factor series (French/AQR), not secondary figures | Same factor, other weighting | Data from secondary sources | No material difference, in which case the regime caveat can be dropped |
| **H12** | Forward paper-trading implementation shortfall stays within the backtest cost model (an operational hypothesis) | Paper simulators are optimistic ([Alpaca docs](https://docs.alpaca.markets/docs/paper-trading)); fills vary by broker ([Schwarz et al.](https://ideas.repec.org/a/bla/jfinan/v80y2025i5p2507-2541.html)) | A forward log comparing decision and simulated fill prices; later, eligibility-dependent live measurement | The backtest cost model | Paper fills understate costs | Shortfall exceeds the modeled cost, or the gross edge |

---

## 12. A dependency-ordered research sequence front-loads cheap falsification

Ordering principle:

- resolve inputs that change feasibility first;
- build tooling that can reproduce known answers before testing new ideas;
- run the cheapest, least-biased tests (ETF/allocation tests on free data) before costly or contamination-prone ones (stock-level, LLM);
- defer every spending decision until a measured need exists.

| Stage | Depends on | Research work | Information value | Feasibility now | Uncertainty reduced | Exit / decision gate |
|---|---|---|---|---|---|---|
| **0. Establish missing inputs** | — | Record horizon, liquidity needs, loss tolerance, weekly time budget, residence, age/eligibility, tax situation, laptop 2 specifications | **Highest.** Changes which paths exist | Immediate, no cost | Eligibility; admissible hypotheses | Written objective with a drawdown limit and horizon |
| **1. Reproducibility and logging design** | 0 | Specify environment pinning, storage budget, research-log fields, pre-registration template, trial counting | High. Quantopian evidence says process predicts outcomes ([Quantpedia](https://quantpedia.com/quantopians-academic-paper-about-in-vs-out-of-sample-performance-of-trading-alg/)) | High; disk constraint must be measured first | Overfitting risk; storage risk | Template committed; disk baseline logged |
| **2. Benchmark, cost and tax model** | 0–1 | Define index and T-bill references, volatility-matched blends, spread/fee/tax assumptions dated to the 2026 fee changes | High | High (free data) | The size of the hurdle | Documented cost model |
| **3. Calibration against known answers** | 1–2 | Reproduce published factor returns from French/OSAP/JKP data; check the pipeline against known results | **High.** A pipeline that cannot reproduce known answers cannot be trusted on new ones | High | Pipeline error; look-ahead bugs | Replication within tolerance |
| **4. Allocation hypotheses (H3, H5, H4)** | 3 | ETF/index-level tests with low survivorship exposure | Medium–high | High | Whether loss-control overlays add value beyond reducing exposure | Rubric outcome per hypothesis |
| **5. Factor-tilt hypotheses (H1, H2, H11)** | 3 | Academic factor files first; stock-level large caps second, with the survivorship caveat stated | Medium | Medium (free data are biased) | Long-only net premium; concentration sensitivity | Rubric outcome; decide whether paid survivorship-free data would resolve a *specific* remaining bias |
| **6. Risk-tool hypotheses (H8)** | 3 | HAR/GARCH versus TSFM on volatility | Medium | High | Value of modern models for risk | QLIKE comparison |
| **7. Text and AI hypotheses (H10, then H6, H9)** | 1–3 | Extraction audit first; then filing-text and post-cutoff sentiment tests | Medium | Medium (local runtime not installed; disk) | AI productivity versus return claims | Accuracy threshold; post-cutoff results |
| **8. ML ranking (H7)** | 3, 5 | GBM versus ridge on a liquid universe | Low–medium | Medium (LightGBM absent) | Whether nonlinearity helps outside microcaps | Size-bucketed IC |
| **9. Forward paper record (H12)** | Survivors of 4–8 | Months to years of pre-registered forward simulation | High for survivors | Adults: broker paper or simulators; minors: simulators | Live-like costs; operational errors | Shortfall within the cost model |
| **10. Spending gates** | Measured bottlenecks; outcomes of 5 and 9 | Data subscription only if it resolves a named bias in a surviving hypothesis; hardware only against a logged bottleneck; any capital decision outside this research phase, subject to eligibility | — | — | — | Written justification against Section 9 arithmetic |

---

## 13. Questions that would change the conclusions

| Unresolved question | Why it matters | How it could be resolved |
|---|---|---|
| What is the person's age and residence? | Determines brokerage, API and paper-environment access; the US assumption drives tax and broker sections | Direct statement |
| What horizon, liquidity need and maximum tolerable drawdown apply? | Sets the formal objective and which hypotheses are admissible | Direct statement |
| How many hours per week will research take, and is the goal economic or educational? | Time value swamps capital returns at $1,000 | Direct statement |
| Is there a data/compute budget separate from the $1,000? | Determines whether operating costs come out of capital | Direct statement |
| What are laptop 2's specifications and constraints? | Workload placement; always-on capture | Section 10 checklist |
| Do long-only factor tilts (via ETFs or fractional baskets) deliver net-of-fee excess returns against their target factors? | No rigorous recent study was found | Literature search plus a primary-data replication (H1/H2) |
| How did value, momentum and quality perform in 2021–2026 in primary data? | Secondary figures conflict | Ken French / AQR series |
| Does Lazy Prices survive publication and work long-only on large caps? | No post-publication replication was found | H6 |
| Which exact age and terms rules govern Alpaca's paper-only accounts and other simulators? | Determines minor-path feasibility | Read the full terms |
| What are current, exact prices for QuantConnect, FMP, Sharadar and IBKR market data? | Several conflict or were blocked | Live official pages |
| Did the odd-lot SIP launch, the overnight sessions (target 2026-12-06), the Rule 611 rescission and semiannual reporting take effect? | Regime flags in data pipelines | Primary SEC and exchange notices after the fact |
| Does launchd/scheduling behave reliably on macOS 27 with the current power settings? | Data-capture reliability | Measured heartbeat logs |
| What are the training cutoffs of any local models considered? | Look-ahead validity of any LLM signal | Model cards, plus recall probes |
| How large is `companyfacts.zip` unzipped, and what working set will the research actually need? | The disk constraint is binding | Measurement |
| Is there a published, cost-adjusted, multi-year live record of any autonomous LLM trading agent? | None was found | Continued monitoring |

---

## Conclusion

The research changes what "success" should mean for this project. The binding constraints are **statistical power and fixed cost**, not intelligence, data volume or compute. A $1,000 account cannot generate enough dollars to matter, and no personal backtest can confirm a modest edge in fewer than decades.

That leaves the project with one real comparative advantage: discipline is cheap and it measurably matters. In the largest dataset of retail-style algorithm developers, how people tested predicted live outcomes better than any headline metric did. A process that logs every trial, pre-registers its tests, reproduces known published results before claiming new ones, and keeps paper research separate from capital is therefore the most valuable output of the next phase. It is the one form of "edge" the evidence actually supports for an individual.

The practical implications run against the original framing in three ways:

- **Hardware should be justified as a research expense against a logged bottleneck, not promised from trading profits.** On today's evidence that bottleneck is disk space, and it costs far less than a new machine.
- **Profitability should be treated as a hypothesis on a horizon of a decade or more**, whose most likely near-term verdict is "inconclusive". That verdict is a correct result, not a failure.
- **The most informative early deliverables are a validated pipeline and a log of falsified ideas.** Every hypothesis rejected cheaply on free data is money and time not spent on subscriptions or hardware that the economics could never repay.
