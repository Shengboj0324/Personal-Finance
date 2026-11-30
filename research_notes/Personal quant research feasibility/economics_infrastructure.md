# Economics of a ~$1,000 Personal Investment Research Project and Two-Laptop Research Infrastructure

Research date: 2026-11-29. US default. Everything labeled **ILLUSTRATIVE ARITHMETIC** is a mechanical calculation on stated assumptions. None of it is a forecast or personalized investment advice. Prices are the ones I saw on the sources on the research date and can change. Where official pages could not be fetched (403s or missing prices), I say so.

---

## A1. Fixed costs of data, platforms, LLM APIs, cloud GPUs and broker market data, as % of $1,000

### Takeaway
At $1,000 of capital, almost any paid subscription is a large share of capital each year. One $30/month data plan is 36% of capital per year. A typical "serious hobbyist" stack ($50–$300/month) costs 60%–360% of capital per year. The only near-zero-cost paths are free tiers, end-of-day data on annual billing, and small LLM API usage.

### Cited Findings

**Market/fundamental data**
- Tiingo (official): Starter (individual) is $0/month with 500 unique symbols/month, 50 requests/hour, 1,000/day, 1 GB/month bandwidth, 30+ years of price history and 5 years of fundamentals. Power (individual) is $30/month or $300/year with 110,654 symbols, 10,000 requests/hour, 100,000/day, 40 GB/month, 30+ years of prices and 15+ years of fundamentals. Business (internal commercial) is $50/month or $499/year. "Internal use means you may only use the data for your own personal use." — [Tiingo pricing](https://www.tiingo.com/about/pricing)
- Massive (formerly Polygon.io; rebranded Oct 30, 2025, and api.polygon.io/api.massive.com run in parallel during the transition): the official page shows Stocks Advanced at $199/month (individual use, "20+ years of history", real-time, websockets) and Financials & Ratios at $29/month. Annual billing "saves 20%". No date appears on the page. — [Massive pricing](https://massive.com/pricing). A third-party guide checked July 24, 2026 lists individual stock tiers of Basic $0 (EOD, 5 calls/min), Starter $29, Developer $79 and Advanced $199. I did not verify the Starter and Developer tiers on the official page. — [QVeris guide](https://try.qveris.ai/polygon-pricing-optimized/); context also on [apis.io Massive FinOps profile](https://apis.io/finops/massive-com/polygon-finops/)
- EODHD: list prices are Free, $19.99/mo (EOD Historical All-World), $29.99/mo (EOD+Intraday All-World Extended), $59.99/mo (Fundamentals) and $99.99/mo (All-in-One). EOD All-World is $19.99/month or $199/year, with 100,000 API calls/day and 30+ years of EOD history. Commercial single-company use is $399/mo. Promotional pages show different prices (for example All-in-One at $89.99). — [EODHD pricing](https://eodhd.com/pricing); [apis.io EODHD plans](https://apis.io/plans/eodhd/eodhd-plans-pricing/); [EODHD commercial pricing](https://eodhd.com/commercial-pricing)
- Financial Modeling Prep: the official pricing page returned HTTP 403. A third-party review says there is a free plan (20 calls/day, past-year data) and paid plans that include $19.99/month and an All-In-One plan at $99.99/month. **Unverified.** — [lambdafin article](https://www.lambdafin.com/articles/financial-data-api-2026)
- Norgate Data (official packages page via search snippet): US Stocks Platinum is USD 630 for 12 months (USD 346.50 for 6 months), with history back to 1990. Diamond is USD 787.50 for 12 months (USD 433.13 for 6 months), with history back to 1950. The OTC add-on is USD 90 for 12 months. — [Norgate stock market packages](https://norgatedata.com/stockmarketpackages.php)
- Sharadar via Nasdaq Data Link: no official personal-use price was retrievable. Nasdaq's help center says to log in and open the dataset page and click "View Pricing", and that some feeds are institutional-only. Third-party figures for Sharadar equity prices (for example $39/month, or $299–$399/year) are secondhand and conflict. — [Nasdaq Data Link help](https://help.data.nasdaq.com/article/568-how-much-does-nasdaq-data-link-data-cost-how-do-i-find-pricing); [QuantRocket Sharadar pricing](https://quantrocket.com/pricing/data/sharadar)

**Research platforms**
- QuantConnect (official): Free $0; Researcher $84/month or $844/year; Team $168/month or $1,680/year (min 2, max 10 users; whether this is per user is not stated); Trading Firm $480/month; Institution $1,272/month. Researcher includes 2 backtest nodes, 1 research node and 2 live trading nodes. Free includes 1 backtest node, 1 research node and 0 live nodes. — [QuantConnect pricing](https://www.quantconnect.com/pricing.md). Third-party reviews quote older or lower figures ($60/$120). — [G2](https://www.g2.com/products/quantconnect/pricing)
- TradingView: official pages show $12.95/mo (Essential), $29.95/mo (Plus) and $59.95/mo (Premium), all billed annually as "special prices". Monthly-billed prices are higher (for example $14.95 for Essential in a 2024 guide). Sources disagree on the monthly Plus price. — [TradingView pricing](https://www.tradingview.com/pricing/); [CreditDonkey 2024](https://www.creditdonkey.com/is-tradingview-worth-it.html)
- Portfolio Visualizer (official): Free (personal/educational, up to 15 assets, limited history); Basic $30/month billed annually (150 assets, personal/educational); Pro $55/month billed annually (personal and commercial). — [Portfolio Visualizer pricing](https://www.portfoliovisualizer.com/pricing)
- Koyfin: Koyfin's own LLM pricing guide (updated July 2026) lists Plus at $39/month and Premium at $79/month on annual billing, plus Advisor Core at $209 and Advisor Pro at $299. Other third-party sites report different figures. — [Koyfin pricing guide](https://www.koyfin.com/pricing-llm-info/); [PricingSaaS](https://pricingsaas.com/companies/koyfin)

**Hosted LLM APIs (per million tokens, MTok)**
- Anthropic (official docs, retrieved 2026-11-29): Claude Opus 5.5 is $4 input / $20 output. Sonnet 5.5 is $2 / $10. Sonnet 5 is $2 / $10 (the planned increase to $3/$15 "will not occur"). Haiku 5.5 is $0.10 / $0.50 for prompts up to 100k tokens and $0.50 / $2.50 above that. Haiku 4.5 is $1 / $5. The Batch API is 50% off. Cache hits are 0.05x base for Opus/Sonnet 5.5 and 0.1x on most other models. Claude 4.7+ uses a tokenizer that produces about 30% more tokens for the same text. — [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- OpenAI (official docs, retrieved 2026-11-29; short context ≤272K): gpt-6.2-astra is $8.00 input / $0.40 cached / $40.00 output. gpt-6.2-sol and gpt-6.1-sol are $2.00 / $0.10 / $10.00. gpt-6-astra is $10 / $1 / $50. gpt-6.1-terra is $1.00 / $0.05 / $5.00. gpt-6-luna is $0.10 / $0.01 / $0.50. Batch is 50% below Standard. — [OpenAI API pricing](https://developers.openai.com/api/docs/pricing.md)

**Cloud GPU (on-demand, per GPU-hour)**
- Runpod (official, billed per second, no commitment): RTX 4090 is $0.34 (Community) / $0.89 (Secure). RTX 5090 is $0.69 / $1.39. L40S is $0.79 / $1.09. A100 PCIe 80GB is $1.19 / $2.09. A100 SXM 80GB is $1.39 / $2.19. H100 PCIe is $1.99 / $2.89. H100 SXM is $2.69 / $4.39. H200 is $3.59 / $5.29. B200 is $5.98 / $8.99. Network volume storage is $0.07/GB-mo under 1 TB and $0.05 over 1 TB. — [Runpod pricing](https://www.runpod.io/pricing). Other Runpod pages and snapshots show different numbers (for example H100 SXM at $2.99), so prices move. — [Runpod GPU pricing](https://www.runpod.io/gpu-pricing)
- Lambda (official; lambda.ai now redirects to lambda.com): 1x B200 is $7.99, H100 SXM $4.89, H100 PCIe $3.79, GH200 $2.59, A100 40GB $1.99, A10 $1.29, A6000 $1.09, Quadro RTX 6000 $0.69 per GPU-hour, before tax. — [Lambda pricing](https://lambda.com/pricing)

**IBKR market data**
- The official market-data page returned 403. IBKR's pricing table, as indexed, lists non-professional NYSE (Network A/CTA) and NASDAQ (Network C/UTP) top-of-book at USD 1.50/month each. — [IBKR (IE) market data](https://www.interactivebrokers.ie/en/index.php?f=37645); [IBKB subscription considerations](https://ibkb.interactivebrokers.com/fr/node/2840)
- IBKR says market data fees are waived when monthly commissions reach a service-specific threshold, applied first to the highest-priced service. I could not read the exact thresholds. — [IBKR research platform page](https://investors.interactivebrokers.com/en/trading/research_platform.php)
- A forum anecdote says a roughly $10/month non-pro bundle charge is billed first and refunded the next month if the account qualifies. **Anecdotal.** — [EliteTrader](https://www.elitetrader.com/et/threads/snapshot-fee.373288/)

### Inferences

**ILLUSTRATIVE ARITHMETIC: cost as % of $1,000 capital (annual cost ÷ $1,000)**

| Item (price source above) | $/month | $/year | % of $1,000 per year |
|---|---|---|---|
| Tiingo Starter / EODHD free / QuantConnect Free / PV Free | $0 | $0 | 0% |
| IBKR NYSE + NASDAQ non-pro L1 ($1.50 × 2) | $3.00 | $36 | 3.6% |
| TradingView Essential (annual billing) | $12.95 | $155.40 | 15.5% |
| EODHD EOD All-World (annual plan) | ~$16.58 | $199 | 19.9% |
| EODHD EOD All-World (monthly) | $19.99 | $239.88 | 24.0% |
| Massive Financials & Ratios | $29 | $348 | 34.8% |
| Tiingo Power (annual) | $25 | $300 | 30.0% |
| Tiingo Power (monthly) | $30 | $360 | 36.0% |
| Portfolio Visualizer Basic (billed annually) | $30 | $360 | 36.0% |
| Koyfin Plus (annual) | $39 | $468 | 46.8% |
| Norgate Platinum (12 mo) | $52.50 | $630 | 63.0% |
| Norgate Diamond (12 mo) | $65.63 | $787.50 | 78.8% |
| QuantConnect Researcher (annual) | $70.33 | $844 | 84.4% |
| QuantConnect Researcher (monthly) | $84 | $1,008 | 100.8% |
| EODHD All-in-One | $99.99 | $1,199.88 | 120.0% |
| Massive Stocks Advanced | $199 | $2,388 | 238.8% |

- **LLM API usage, ILLUSTRATIVE.** Assume 2M input + 0.5M output tokens per month. Sonnet 5.5 costs 2×$2 + 0.5×$10 = **$9/month ($108/yr, 10.8%)**. Opus 5.5 costs 2×$4 + 0.5×$20 = **$18/month ($216/yr, 21.6%)**. Haiku 5.5 (≤100k prompts) costs 2×$0.10 + 0.5×$0.50 = **$0.45/month (0.5%)**. Batch processing halves each of these. Actual token volume depends on the workload, and long-document workloads (for example many 10-K filings) can be 10–100× higher.
- **Cloud GPU, ILLUSTRATIVE.** At 20 GPU-hours per month: RTX 4090 Community costs $6.80 (8.2%/yr), 4090 Secure $17.80 (21.4%/yr), A100 SXM Community $27.80 (33.4%/yr), and H100 SXM Secure $87.80 (105.4%/yr). This excludes storage, egress and idle time.
- **Example stacks, ILLUSTRATIVE.** (a) "Free tier" stack: $0–$3/month, 0–3.6%/yr. (b) "Lean paid" stack, Tiingo Power + TradingView Essential + Sonnet API at $9: $51.95/month, $623.40/yr, **62.3%** of capital. (c) "Platform" stack, QuantConnect Researcher monthly + EODHD All-in-One + Opus API at $18: $201.99/month, $2,423.88/yr, **242%** of capital.

### Gaps
- FMP official pricing (403). Sharadar personal-use price (needs login). IBKR exact waiver thresholds and bundle prices (403). Massive Starter and Developer tiers not confirmed on the official page. TradingView US monthly-billed prices not confirmed officially.
- Applicable sales tax was not included.

---

## A2. Gross alpha needed to break even on costs

### Takeaway
Break-even excess return equals annual fixed cost divided by capital. At $1,000, each $1/month of subscription costs 1.2% per year of excess return. Even a "lean" stack needs gross excess returns that are implausible to sustain. With free tools, the hurdle falls to roughly trading costs plus taxes.

### Cited Findings
- Tiingo Power is $30/month ([Tiingo](https://www.tiingo.com/about/pricing)). QuantConnect Researcher is $84/month ([QuantConnect](https://www.quantconnect.com/pricing.md)). Massive Advanced is $199/month ([Massive](https://massive.com/pricing)).
- For scale: the S&P 500 geometric average return (with dividends) was 10.02% for 1928–2025 and 11.93% for 1976–2025. These are total returns, not excess returns. — [Damodaran histretSP (updated Jan 5, 2026)](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html)

### Inferences
- **ILLUSTRATIVE ARITHMETIC. Formula:** required gross alpha (%/yr) = 12 × monthly cost ÷ capital.
  - $10/mo → 12%/yr; $30/mo → **36%/yr**; $50/mo → 60%/yr; $84/mo → 100.8%/yr; $199/mo → 238.8%/yr.
  - Capital needed for a given cost to be 1%/yr of capital: $30/mo → $36,000. $84/mo → $100,800. $199/mo → $238,800.
  - Capital needed for that cost to equal a hypothetical 2% excess return: $30/mo → $18,000. $84/mo → $50,400.
- The break-even alpha needed on $1,000 for a $30/month tool (36%) is more than three times the long-run total return of the S&P 500 (~10% geometric). That is a structural, not a forecasting, observation.

### Gaps
- No source fetched on the empirical distribution of retail systematic-strategy alphas. A writer should not claim a "typical" alpha.

---

## A3. Dollar outcomes vs percentages, and the value of time

### Takeaway
On $1,000, a 2% / 5% / 10% excess return is $20 / $50 / $100 per year. Valued at any plausible wage, the time spent on research is worth one to two orders of magnitude more. The financial payoff of the capital is trivial next to the time cost, so the main justification has to be learning value.

### Cited Findings
- A low-cost total-market ETF at a 0.03% expense ratio costs $0.30/yr per $1,000. VTI, ITOT, SCHB and VOO are each listed at 0.03% in 2026 sources. VOO tracks only the S&P 500. VTI holds over 3,500 stocks and ITOT about 2,500. — [Motley Fool, Aug 11 2026](https://www.fool.com/coverage/etfs/2026/08/11/itot-vs-vti-how-these-low-cost-total-stock-market-etfs-stack-up-for-investors/); [Nasdaq.com VTI vs ITOT](https://www.nasdaq.com/articles/vti-vs-itot-which-total-stock-market-etf-better-choice-investors); [Dividend Vision comparison](https://www.dividendvision.com/compare/itot-vs-schb-vs-voo-vs-vti). These are secondary sources, so confirm on issuer pages.

### Inferences
- **ILLUSTRATIVE ARITHMETIC: excess return in dollars on $1,000.** 2% = $20/yr, 5% = $50/yr, 10% = $100/yr. On $10,000 these are $200, $500 and $1,000.
- **ILLUSTRATIVE ARITHMETIC: value of time.** At 5 hours/week × 52 weeks = 260 hours/yr: at $15/hr that is $3,900, at $25/hr $6,500, at $50/hr $13,000. A $100 excess return (10% on $1,000) over 260 hours is **$0.38/hour**. Even a 10% excess return on $1,000 is less than 3% of the time value at $15/hr.
- **ILLUSTRATIVE ARITHMETIC:** to make a 5% excess return equal $6,500/yr (260 hours at $25/hr), capital would need to be $130,000.

### Gaps
- No specific wage assumption for this user. The writer should present wage as a parameter.

---

## A4. Diversification limits, fractional shares, minimum orders, the passive benchmark and the cash reference

### Takeaway
With $1,000, a single total-market ETF already holds 2,500–3,500+ stocks for $0.30/yr. A hand-built 20-stock portfolio puts $50 in each position and relies on fractional shares. Cash is a meaningful reference: 3-month T-bills were about 4.1–4.2% in late November 2026, about $41–$42/yr on $1,000.

### Cited Findings
- FRED DTB3 (3-month T-bill, secondary market, discount basis): **4.16% on 2026-11-25**. Earlier readings were 4.18 (11-24), 4.18 (11-23), 4.13 (11-20) and 4.16 (11-19). Page updated Nov 27, 2026. — [FRED DTB3](https://fred.stlouisfed.org/series/DTB3)
- FRED DGS3MO (3-month constant maturity, investment basis): 4.21% on 2026-11-02. TB3MS monthly average was 4.05% (Oct 2026), 3.94% (Sep) and 3.72% (Aug). Snippet only, so verify. — [FRED DGS3MO](https://fred.stlouisfed.org/series/dgs3mo); [FRED TB3MS](https://fred.stlouisfed.org/series/tb3ms)
- 3-month T-bill long-run averages: 3.37% geometric for 1928–2025 and 2.23% for 2016–2025. — [Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html)
- ETF expense ratios of 0.03% (VTI/ITOT/SCHB/VOO) and holdings counts: see A3 sources.

### Inferences
- **ILLUSTRATIVE ARITHMETIC:** $1,000 × 4.16% ≈ $41.60/yr before tax. This is approximate because the discount basis understates the investment yield slightly. It is roughly equal to the "5% excess return" outcome in A3, risk-free.
- **ILLUSTRATIVE ARITHMETIC:** 20 equal positions on $1,000 means $50 each, and 50 positions means $20 each. Without fractional shares, any stock priced above $50 cannot be held at equal weight in a 20-name portfolio.
- A total-market ETF is the natural benchmark because it is cheap (0.03%) and broad. Any active approach has to beat it after costs and taxes.

### Gaps
- Broker-specific fractional-share rules (which securities, minimum dollar order such as $1 or $5, whether orders are batched or not real-time, whether there is API access) were not verified from broker pages. Commission levels ($0 at major US brokers; IBKR Pro per-share minimums) were not verified.
- Money market fund 7-day yields for late 2026 were not retrieved.

---

## A5. Long-run equity returns, drawdowns and probability of loss by horizon

### Takeaway
US equities have compounded about 10% per year nominally since 1928, but with frequent and deep losses. 26 of 98 calendar years were negative. The 2000–02 cumulative calendar-year loss was about -37%, and 2008 alone was -36.6%. Historically the frequency of nominal loss falls sharply with horizon, from about 27% at 1 year to about 6% at 10 years and 0% at 20 years in overlapping US windows. That is one country's history, not a guarantee.

### Cited Findings
- Damodaran (data through 2025, updated Jan 5, 2026): S&P 500 incl. dividends returned 11.86% arithmetic and 10.02% geometric for 1928–2025, and 13.17% / 11.93% for 1976–2025. 10-year T-bond returned 4.54% geometric (1928–2025). Annual returns: 2000 -9.03%, 2001 -11.85%, 2002 -21.97%, 2008 -36.55%, 2020 +18.02%, 2022 -18.04%, 2025 +17.78%. — [Damodaran histretSP](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html)
- UBS Global Investment Returns Yearbook 2026 (Dimson, Marsh, Staunton): equities beat bonds, bills and inflation in all countries with continuous histories since 1900. USD 1 in US equities in 1900 grew to USD 124,854 nominal by end-2025, against USD 284 for long bonds and USD 69 for bills. Developed-market equities returned 8.5%/yr since 1900 and emerging markets 6.9%. Most large peacetime drawdowns were triggered by economic rather than geopolitical factors. — [UBS GIRY 2026](https://www.ubs.com/global/en/investment-bank/insights-and-data/articles/global-investment-returns-yearbook-2026.html); [LBS news](https://www.london.edu/news/ubs-global-investment-returns-yearbook-2026-history-risk-and-return-in-turbulent-times); [UBS media release Mar 3 2026](https://www.ubs.com/global/en/media/display-page-ndp/en-20260303-global-investment-returns-yearbook-2026.html)

### Inferences
- **ILLUSTRATIVE ARITHMETIC (my computation from Damodaran's annual S&P 500 total returns, 1928–2025; nominal; overlapping calendar-year windows):**

| Horizon | Windows | Windows with a nominal loss | % | Worst cumulative |
|---|---|---|---|---|
| 1 yr | 98 | 26 | 26.5% | -43.8% (1931) |
| 3 yr | 96 | 15 | 15.6% | -61.6% (1930–32) |
| 5 yr | 94 | 11 | 11.7% | -49.3% (1928–32) |
| 10 yr | 89 | 5 | 5.6% | -15.5% (1929–38) |
| 15 yr | 84 | 1 | 1.2% | -3.0% (1929–43) |
| 20 yr | 79 | 0 | 0.0% | +59.8% (worst) |

  - 2000–02 cumulative: 0.9097 × 0.8815 × 0.7803 − 1 ≈ **-37.4%**. $1,000 would have fallen to about $626 on calendar-year marks. On $1,000 in 2008: -$365.50. In 2022: -$180.40.
  - Caveats: these figures are nominal (real losses are more frequent), use US data only (survivorship bias: the US was a winner), and use calendar years, which understate intra-year peak-to-trough drawdowns. 2020 was +18% for the calendar year despite a sharp Feb–Mar crash, and 2000–02 peak-to-trough was deeper than the calendar figure. Overlapping windows are not independent observations.

### Gaps
- Intra-year peak-to-trough drawdowns (for example 2007–09, Feb–Mar 2020, 2022) were not fetched from a primary source. The calendar-year figures above understate them.
- The DMS long-run equity premium number was not in the public snippets (the full Yearbook is paid).

---

## A6. Turnover, spreads, settlement, cash-account violations, the PDT rule, wash sales and short-term tax

### Takeaway
The regulatory picture changed in 2026. The SEC approved replacing FINRA's pattern day trader regime with an intraday margin standard (effective June 4, 2026; phase-in ends Oct 20, 2027), so the $25,000 PDT minimum is being phased out. Cash-account rules still apply: T+1 settlement, Reg T freeriding, and good-faith violations. Short-term gains are taxed as ordinary income, and wash sales defer or, via IRAs, destroy losses. High turnover on a small account mostly creates tax and complexity costs.

### Cited Findings
- **PDT rule:** the SEC approved SR-FINRA-2025-017 amending FINRA Rule 4210. It removes the "pattern day trader" definition, the related equity requirements and "day trading buying power", and replaces them with intraday margin standards. Effective date is June 4, 2026, and the phase-in period ends October 20, 2027. Regular maintenance margin requirements are unchanged. — [FINRA Regulatory Notice 26-10](https://www.finra.org/sites/default/files/2026-04/Regulatory-Notice-26-10.pdf); [WilmerHale, Apr 23 2026](https://wilmerhale.com/en/insights/client-alerts/20260423-sec-approves-amendments-to-finra-rule-4210-replacing-day-trading-margin-requirements-with-a-modernized-intraday-margin-standard); [Schwab](https://advisorservices.schwab.com/story/sec-approves-scrapping-25000-day-trader-minimum); [Federal Register Apr 17 2026](https://www.federalregister.gov/documents/2026/04/17/2026-07485/self-regulatory-organizations-financial-industry-regulatory-authority-inc-notice-of-filing-of). E*Trade summarizes the minimum equity as $25,000 under the old rule versus $2,000 (same as any margin account) under the new one. — [E*Trade day trading basics](https://us.etrade.com/knowledge/library/stocks/day-trading-basics)
- **T+1:** the standard settlement cycle moved from T+2 to T+1 for transactions on or after May 28, 2024. It covers stocks, bonds, munis and ETFs. Buyers may need to pay one business day earlier. — [SEC Investor Bulletin: New T+1 Settlement Cycle](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/new-t1-settlement-cycle-what-investors-need-know-investor-bulletin); [SEC press release 2024-62](https://www.sec.gov/news/press-release/2024-62)
- **Freeriding / good faith:** freeriding (buying and selling before paying) is not permitted under Regulation T and requires the broker to freeze the account for 90 days. — [SEC Trading in Cash Accounts](https://www.sec.gov/investor/alerts/cashaccounts.pdf); [Investor.gov updated bulletin](https://www.investor.gov/additional-resources/news-alerts/alerts-bulletins/updated-investor-bulletin-trading-cash-accounts). A good-faith violation is buying with unsettled funds and selling before settlement. — [Schwab](https://www.schwab.com/learn/story/avoid-these-violations-when-trading-cash). Restriction thresholds vary by broker: Fidelity restricts after 3 GFVs in 12 months, while Public restricts on the 4th. — [Fidelity](https://www.fidelity.com/trading/faqs-trading-restrictions); [Public](https://help.public.com/en/articles/2426107-cash-account-violations)
- **Wash sales:** a wash sale occurs when you sell at a loss and, within 30 days before or after, buy substantially identical securities (61-day window). This includes purchases by a spouse or controlled corporation, or inside an IRA. The disallowed loss is added to the replacement shares' basis. — [Investor.gov wash sales](https://www.investor.gov/introduction-investing/investing-basics/glossary/wash-sales); [SEC answers](https://www.sec.gov/answers/wash.htm). Under Rev. Rul. 2008-5, a loss triggered by an IRA repurchase is permanently disallowed with no basis increase. — [Kitces](https://www.kitces.com/blog/irs-shuts-down-wash-sale-evasion-technique/). Primary text: IRS Publication 550 (not fetched directly).
- **Capital gains tax:** holding more than 1 year gives long-term treatment, 1 year or less is short-term. Short-term gains are taxed as ordinary income at graduated rates. 2025 long-term thresholds: 0% up to $48,350 (single) / $96,700 (MFJ), 15% up to $533,400 (single) / $600,050 (MFJ), and 20% above. Net capital loss deduction is limited to $3,000/yr ($1,500 MFS), with carryforward. Page last reviewed 09-Nov-2026. — [IRS Topic 409](https://www.irs.gov/taxtopics/tc409)

### Inferences
- **ILLUSTRATIVE ARITHMETIC, spread/turnover cost:** cost/yr ≈ annual turnover × round-trip cost.
  - Liquid ETF with ~0.02% round trip at 200% turnover: about 0.04%/yr ($0.40 on $1,000).
  - Small-cap basket with ~0.5% round trip at 500% turnover: about 2.5%/yr ($25).
  - Spreads are paid in percentage terms regardless of order size. The round-trip figures are assumptions, not sourced quotes.
- **ILLUSTRATIVE ARITHMETIC, tax drag:** take a $50 gain. Realized short-term at an assumed 22% marginal ordinary rate, the tax is $11. Held over a year and falling in the 0% long-term bracket, the tax is $0. At 15% it is $7.50. High turnover converts potential long-term gains into short-term gains and adds wash-sale tracking burden. (The 22% bracket was not verified here.)
- The PDT change applies to margin accounts under Rule 4210. Cash-account constraints (Reg T, T+1, GFVs) are separate and remain. With the phase-in running to Oct 2027, broker implementation may differ as of Nov 2026.
- A daily or monthly rebalanced research strategy on $1,000 in a cash account rarely hits day-trading rules. GFVs are the realistic risk if proceeds are reused before settlement.

### Gaps
- Each broker's implementation status of the new intraday margin standard as of Nov 2026. Exact 2026 tax brackets (Topic 409 shows 2025 thresholds). Publication 550 text not fetched directly. State taxes not addressed.

---

## A7. Evidence needed before concluding the project could fund hardware ($3,000–$5,000)

### Takeaway
At plausible excess returns (2–10%/yr), funding $3,000–$5,000 of hardware from returns within a year would need $30,000–$250,000 of capital, not $1,000. Statistically, telling skill from luck takes many years of live, net-of-cost track record unless the Sharpe ratio is very high. On $1,000, the hardware would need returns of 300–500%.

### Cited Findings
- S&P 500 annual returns range from -43.8% to +52.6% (1928–2025), with a 10% geometric mean. — [Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html)
- Cost structures as in A1 and taxes as in A6.

### Inferences
- **ILLUSTRATIVE ARITHMETIC: capital needed so that one year of excess return equals the hardware cost (pre-tax, before subscriptions):**

| Target | at 2% | at 5% | at 10% |
|---|---|---|---|
| $3,000 | $150,000 | $60,000 | $30,000 |
| $5,000 | $250,000 | $100,000 | $50,000 |

  - Spread over 3 years (simple, no compounding): $3,000 at 10% needs about $10,000; $5,000 at 5% needs about $33,333.
  - From $1,000: $3,000 requires +300% and $5,000 requires +500% in the funding window.
  - After-tax: at an assumed 22% short-term rate, divide by 0.78. For example $3,000 at 10% needs about $38,500.
  - Subtract subscriptions: with a $623/yr stack, net excess must cover $623 + hardware.
- **ILLUSTRATIVE ARITHMETIC: track-record length (standard approximation t ≈ Sharpe × √years, treating annual Sharpe as known and returns as i.i.d.).** For t ≈ 2: SR 0.5 needs about 16 years, SR 1.0 about 4 years, SR 2.0 about 1 year. Multiple testing (many backtests tried) raises the bar further. This is a textbook approximation and I did not fetch a source for it.
- Suggested minimal evidence set, as a framework rather than a recommendation:
  - live (or paper, then live) results that are out-of-sample relative to development, net of all costs and taxes, benchmarked against a 0.03% total-market ETF and T-bills;
  - a pre-registered strategy definition;
  - a record of all variants tried;
  - a drawdown record covering at least one adverse regime.

### Gaps
- No source fetched on the minimum backtest length / deflated Sharpe literature (for example Bailey & López de Prado, Harvey-Liu-Zhu). The writer should cite these only if separately verified.

---

## A8. Comparing (1) passive benchmark, (2) cash, (3) active systematic with costs, (4) research-only with paper trading

### Takeaway
On $1,000, the passive and cash options cost almost nothing and produce small, transparent outcomes. The active option's expected net result is dominated by fixed costs unless they are close to zero. Paper trading has zero capital at risk and, if free tools are used, costs only time. Its value is learning, infrastructure and a verifiable forward record.

### Cited Findings
- ETF cost of 0.03% ([Motley Fool](https://www.fool.com/coverage/etfs/2026/08/11/itot-vs-vti-how-these-low-cost-total-stock-market-etfs-stack-up-for-investors/)). T-bills at 4.16% (DTB3, 2026-11-25; [FRED](https://fred.stlouisfed.org/series/DTB3)). Equity history ([Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html)). Fixed costs (A1 sources). QuantConnect Free includes 1 backtest node and 1 research node but 0 live nodes ([QuantConnect](https://www.quantconnect.com/pricing.md)). Tiingo Starter is free ([Tiingo](https://www.tiingo.com/about/pricing)).

### Inferences
**ILLUSTRATIVE comparison on $1,000 (one year, not a forecast):**

| Option | Annual fixed cost | Illustrative dollar range | Capital at risk | Main value |
|---|---|---|---|---|
| (1) Total-market ETF (0.03%) | $0.30 | Historical calendar-year range -44% to +53% → about -$440 to +$530. 2008 → -$366. Long-run geometric mean ~10% → ~$100 | Full | Market exposure benchmark |
| (2) T-bills / cash (~4.16%) | ~$0 | ≈ +$41.60 nominal pre-tax | ~None (nominal) | Risk-free reference |
| (3) Active systematic | $0 (free tools) to $2,400+ | Market outcome ± alpha, minus costs. With a $623 stack, needs +62.3% excess just to break even | Full + model risk | Possible alpha (unproven), learning |
| (4) Research-only + paper | $0–$108+ (free data; optional API) | $0 P&L | None | Learning, tooling, forward out-of-sample record. Capital stays in (1) or (2) |

- Options (4) and (1)/(2) can run together: paper-trade the strategy while the actual $1,000 sits in a benchmark or cash. That separates the learning value from capital risk.
- Paper trading does not capture slippage, partial fills or behavioral pressure. A small live allocation later can measure those.

### Gaps
- No source fetched on paper-vs-live performance gaps.

---

## B1. Known laptop 1 constraints, and what must be established for laptop 2

### Takeaway
Laptop 1 (M4 Max, 36 GB unified memory, ~38 GB free disk) has plenty of compute for daily/EOD research but is **storage-constrained**. A single 32B Q4 model (~20 GB) would use about half the free disk. Laptop 2's specs are unknown and need a checklist before any role assignment.

### Cited Findings
- Qwen2.5-32B-Instruct GGUF sizes: Q4_K_M 19.85 GB, Q5_K_M 23.26 GB, Q6_K 26.89 GB, Q8_0 34.82 GB, f16 65.54 GB. — [Hugging Face bartowski/Qwen2.5-32B-Instruct-GGUF](https://huggingface.co/bartowski/Qwen2.5-32B-Instruct-GGUF)

### Inferences
- Unified memory: a 32B Q4_K_M (~20 GB) plus KV cache fits in 36 GB, leaving roughly 10–16 GB for macOS, IDE and pandas. Q8_0 32B (~35 GB) is not practical. Running local inference alongside a large pandas job causes memory pressure and swap, and swap needs free SSD, which is scarce at 38 GB free.
- Software notes: PyTorch 2.2 and pandas 2.0.3 are old relative to late 2026. Three Python versions (3.9 Anaconda / 3.11 / 3.13) increase the risk of environment drift, which argues for per-project pinned environments. These are inferences, and I did not verify version end-of-life dates.
- **Laptop 2: what to establish.**
  - CPU/GPU model and architecture (Apple silicon vs x86/NVIDIA, CUDA availability, VRAM)
  - RAM
  - SSD size and free space
  - Battery cycle count and health
  - OS version and update support status
  - Thermal design (fan vs fanless)
  - Ports (for an external SSD or Ethernet)
  - Whether it can stay on AC and stay awake 24/7 (clamshell support)
  - Wired-network option
  - FileVault or BitLocker disk-encryption status
  - Who else uses it
  - Whether it would host brokerage access
  - Python/R/Docker versions
  - Backup destination availability
  - Power draw / noise if always-on

### Gaps
- Laptop 2 is unknown by definition. Apple's exact memory and wired-memory limits for GPU workloads on M4 Max were not fetched.

---

## B2. Storage sizes of typical datasets, backups, reproducibility and model provenance

### Takeaway
Daily US equity OHLCV for ~10k tickers over 30 years is a few GB at most in Parquet. Minute bars are tens of GB per year of the full universe. LLM weights run about 5–35 GB per model. With ~38 GB free, minute data and multiple local models need external storage. Reproducibility depends on pinned environments, versioned raw-data snapshots and recorded model hashes.

### Cited Findings
- 32B GGUF sizes as above. — [Hugging Face](https://huggingface.co/bartowski/Qwen2.5-32B-Instruct-GGUF)
- EDGAR companyfacts.zip contains all data from the XBRL Frames and Company Facts APIs and is republished nightly around 3:00 a.m. ET. Automated access must follow the SEC's fair-access policies. — [SEC EDGAR APIs](https://www.sec.gov/page/sec-api-documentation); [Accessing EDGAR Data](https://www.sec.gov/os/accessing-edgar-data)
- Massive Stocks Advanced advertises "20+ years of history". Tiingo offers 30+ years of price history. — [Massive](https://massive.com/pricing); [Tiingo](https://www.tiingo.com/about/pricing)

### Inferences
- **ILLUSTRATIVE ESTIMATE, daily bars:** 10,000 tickers × 30 yr × 252 days = 75.6M rows. At about 8 numeric columns × 8 bytes ≈ 64 B/row, that is about 4.8 GB uncompressed in memory. Parquet with typical columnar compression is roughly 1–2 GB on disk, and less in practice because many tickers lack 30 years of history. Including delisted tickers (needed against survivorship bias) adds rows.
- **ILLUSTRATIVE ESTIMATE, minute bars:** 390 regular-session bars × 252 days × 10,000 tickers ≈ 983M rows/yr, about 63 GB/yr uncompressed and very roughly 10–25 GB/yr in Parquet. Twenty years of full-universe minute bars could be hundreds of GB. Extended hours or tick data raises this substantially.
- **ILLUSTRATIVE ESTIMATE, LLM weights:** scaling from 32B Q4_K_M (19.85 GB ÷ ~32.8B params ≈ 0.6 GB per billion params), 7B Q4 ≈ 4–5 GB and 14B Q4 ≈ 8–9 GB.
- **companyfacts.zip size:** not verified (SEC returned 403 to a HEAD request without a compliant User-Agent). The size should be measured locally. It is commonly reported at the low-GB scale compressed and larger unzipped, but that figure is unverified.
- **3-2-1 backups:** 3 copies, 2 media types, 1 offsite. Example mapping: laptop SSD + external SSD/NAS + encrypted cloud. The irreplaceable assets are self-captured point-in-time snapshots (filings and data as first seen), code and experiment logs. Vendor data can be re-downloaded, though possibly not as it originally appeared.
- **Reproducibility (concepts):**
  - pin environments with lockfiles or containers, and record the Python/R and library versions per run;
  - store immutable, dated raw snapshots with checksums and transform them into derived datasets with versioned code (DVC-style data versioning: content hashes tracked in git, blobs stored elsewhere);
  - track experiments with an MLflow-style record of parameters, data version, code commit, metrics and artifacts;
  - record model provenance: source repo, exact file name, quantization, SHA256 hash, license, download date, and the prompt/template version used for any LLM output that feeds research.

### Gaps
- No primary source fetched for the 3-2-1 rule, MLflow or DVC docs. These are presented conceptually. companyfacts.zip and submissions.zip sizes are unmeasured. Vendor-specific minute-bar file sizes (for example Massive flat files) were not retrieved.

---

## B3. Scheduling, monitoring and recovery on macOS laptops (sleep, lid, battery, thermals, outages, security, contention)

### Takeaway
A launchd job scheduled with StartCalendarInterval is documented to run on wake if the Mac slept through it. Recent forum reports say behavior varies with lid state and DarkWake, and Apple makes no guarantee about the power state when a job starts. So jobs should be idempotent and catch up on missed runs rather than assume exact timing. Closed-lid operation needs AC power and (officially) an external display/keyboard. Always-on charging is mitigated by Optimized Battery Charging or a Charge Limit (macOS 26.4+). Brokerage credentials belong outside the research environment.

### Cited Findings
- Apple's archived docs say that if a StartCalendarInterval job is due while the computer is asleep, it runs when the computer wakes. — [Apple: Scheduling Timed Jobs](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPSystemStartup/Chapters/ScheduledJobs.html) (archive path of the indexed page)
- A Feb 2026 Apple Developer Forums thread reports lid-dependent behavior. With the lid open during sleep, the job runs via DarkWake (possibly suspended until full wake). With the lid closed, it doesn't run until the lid opens. The poster reports macOS 15/26 differ from macOS 12. A responder states launchd "doesn't guarantee anything about the power state" when it starts such a job. **Forum, not official docs.** — [Apple Developer Forums 815034](https://developer.apple.com/forums/thread/815034)
- Power Nap ("DarkWake") lets a sleeping Mac wake partially for background tasks. — [munki-discuss](https://groups.google.com/g/munki-discuss/c/Iye-cFzTGhI)
- cron on macOS has a "sleep trap": cron jobs missed while asleep are not re-run, and the article recommends launchd instead. Third-party source. — [DEV Community](https://dev.to/arjun_adhikari_4ac4ca1052/cron-not-working-on-mac-how-to-fix-the-macos-sleep-trap-with-launchd-3l4g)
- Closed-display (clamshell) mode: Apple's article HT201834 ("Use your Mac notebook computer in closed-display mode with an external display") requires a power source plus an external display and keyboard/mouse. Unplugging ends closed-display mode. I could not read Apple's page directly, and these points come from secondary summaries. — [Apple HT201834 (cited)](https://support.apple.com/HT201834); [OWC/MacSales guide](https://eshop.macsales.com/blog/64640-how-to-use-your-mac-laptop-in-closed-display-clamshell-mode/)
- Battery: Optimized Battery Charging learns the routine and can delay charging past 80% to "reduce the wear on your battery". Charge Limit (80–100%) requires macOS Tahoe 26.4+ on Apple silicon. Either way the Mac occasionally charges to 100% to keep estimates accurate. Forum users report the 80% hold may not engage when a Mac is always plugged in (anecdotal). — [Apple Support 102338](https://support.apple.com/102338); [Apple Discussions](https://discussions.apple.com/thread/256255148)

### Inferences
- Current user config (sleep disabled, Power Nap on): with sleep disabled on AC, scheduled jobs run on time while the lid is open. Closing the lid without an external display will likely sleep the machine regardless. Setting a Charge Limit of about 80% is the documented battery-wear mitigation for a machine that is always plugged in.
- **Recovery design (concepts):**
  - jobs keyed by "as-of date" that backfill any missing dates on next run;
  - write to a temp file, then rename atomically;
  - log a heartbeat file, and alert when it is stale (for example a daily email or push from a cheap external monitor);
  - retry with backoff on network failure;
  - respect vendor and SEC rate limits;
  - on power loss, a UPS is optional because a laptop battery acts as one.
- **Thermals and contention:** sustained local inference or training on an M-series laptop competes with interactive use for unified memory, the GPU and thermal headroom. Scheduling heavy jobs overnight or on the second machine avoids degrading daily use. Not sourced; general engineering inference.
- **Security separation (concepts):**
  - keep brokerage logins and API trading keys off the research box, or in a separate macOS user or keychain;
  - give research code read-only market-data keys only;
  - store secrets in Keychain or environment variables, never in git or notebooks;
  - enable FileVault;
  - use separate keys per machine with rotation;
  - never paste keys into LLM prompts.
  
  FileVault and Keychain behavior was not fetched from Apple docs.

### Gaps
- An official Apple doc on `pmset`/`caffeinate` and lid-closed behavior without an external display was not retrieved. The exact launchd behavior on macOS 27 is unknown (the forum covers up to macOS 26). No source on lithium-ion degradation rates under 24/7 operation.

---

## B4. Continuous data collection vs continuous research vs continuous market activity

### Takeaway
Only data capture benefits from being always-on, because point-in-time records can't be recreated later. Research on daily or monthly rebalanced strategies needs bursts of compute, not 24/7 uptime. Continuous market activity (intraday trading) is a different, higher-risk regime that the economics in Part A do not support at $1,000.

### Cited Findings
- EDGAR companyfacts.zip is republished nightly (~3:00 a.m. ET). Bulk files reflect the current state, so capturing them on a schedule creates your own point-in-time archive. — [SEC EDGAR APIs](https://www.sec.gov/page/sec-api-documentation)
- T+1 settlement and cash-account rules (A6) limit how often a small cash account can recycle capital. — [SEC T+1 bulletin](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/new-t1-settlement-cycle-what-investors-need-know-investor-bulletin)

### Inferences
- **Benefits from continuous or scheduled operation:**
  - daily EOD price pull after the close;
  - nightly EDGAR bulk or filing-index capture (for "as first reported" fundamentals);
  - snapshotting vendor universes and delisting lists;
  - news/filing timestamps.
  
  A missed day can often be backfilled for prices. For "as-known-then" states it often cannot, so this is where uptime and catch-up logic matter.
- **Does not need 24/7:**
  - backtests;
  - feature engineering;
  - model training;
  - monthly or daily rebalance signal generation, which needs a few minutes once a day or month;
  - LLM document analysis (batchable, and the Batch API is 50% cheaper).
- **Continuous market activity** (intraday) needs a reliable always-on host, real-time data (Massive Advanced $199/mo, about 239%/yr of $1,000), and monitoring. It is the most expensive and riskiest category.

### Gaps
- None material, beyond the unmeasured EDGAR file sizes.

---

## B5. Future infrastructure needs in terms of measured bottlenecks; local hardware vs cloud GPU vs hosted API

### Takeaway
Hardware decisions should follow measured bottlenecks: disk full, RAM or swap pressure, job wall-clock time, GPU-hours per month, uptime misses. At hobby-scale usage (tens of GPU-hours per month), the $3,000–$5,000 hardware budget buys years of cloud GPU time or hosted API usage. Local hardware wins mainly on very high utilization, privacy or latency, which should be shown by measurement.

### Cited Findings
- Runpod RTX 4090 $0.34 (Community) / $0.89 (Secure) per hour, A100 SXM $1.39 / $2.19, H100 SXM $2.69 / $4.39. Storage $0.07/GB-mo. — [Runpod](https://www.runpod.io/pricing)
- Lambda H100 SXM $4.89, A100 40GB $1.99, A10 $1.29 per hour. — [Lambda](https://lambda.com/pricing)
- Claude Sonnet 5.5 $2/$10 per MTok and Haiku 5.5 $0.10/$0.50, with Batch 50% off. — [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing). OpenAI gpt-6.1-terra $1/$5 and gpt-6-luna $0.10/$0.50. — [OpenAI pricing](https://developers.openai.com/api/docs/pricing.md)

### Inferences
- **Bottleneck metrics to log before any purchase:**
  - free disk over time;
  - peak RAM and swap per job;
  - wall-clock per backtest or sweep;
  - GPU utilization and hours per month;
  - tokens per month by model;
  - missed scheduled runs per month;
  - thermal throttling episodes;
  - hours of interactive slowdown.
- **ILLUSTRATIVE ARITHMETIC, $3,000 converted to rented hours (ignoring electricity, resale and storage):**
  - RTX 4090 Community: 8,824 h. RTX 4090 Secure: 3,371 h. A100 SXM Community: 2,158 h. H100 SXM Community: 1,115 h. H100 SXM Secure: 683 h.
  - At 20 GPU-hours/month on 4090 Secure ($17.80/mo), $3,000 lasts about 168 months (~14 years).
- **ILLUSTRATIVE ARITHMETIC, $3,000 converted to API usage:** at the A1 workload (2M in / 0.5M out per month), Sonnet 5.5 costs $9/mo, so $3,000 lasts about 333 months. Haiku 5.5 costs $0.45/mo.
- **ILLUSTRATIVE ARITHMETIC, storage-first bottleneck:** the immediate constraint on laptop 1 is ~38 GB free disk. External SSD storage (price not sourced) or cloud storage ($0.07/GB-mo × 500 GB = $35/mo on Runpod, which is expensive relative to $1,000 capital) addresses it far more cheaply than new compute.
- Local hardware becomes favorable when measured utilization is high and sustained (for example hundreds of GPU-hours per month), data must stay local, or workloads need low-latency always-on inference. The writer should present these as conditions, not a recommendation.

### Gaps
- No sourced external SSD/NAS prices, electricity costs, or local GPU workstation prices for late 2026. No benchmark of M4 Max tokens/sec vs cloud GPUs was fetched.
