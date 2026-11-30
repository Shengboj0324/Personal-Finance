# Current Developments Register: Personal Quant Stock Research (mid-2024 to 2026-11-29)

Research date for every entry: **2026-11-29**. The default scope is US; non-US items are noted where they matter.
Each entry gives: **Event date** | **Publication date** | **Effective/compliance date** (where it differs) | **Source** | **Implication**. Implications are tagged **[P]** when they bear on research productivity (data, tooling, cost, workflow) and **[H]** when they could affect an investment hypothesis (market microstructure, factor behaviour, regime). Market narratives are recorded as hypotheses to test, not as opportunities. Nothing here is a buy or sell recommendation.

Verification legend: **(Primary)** means an SEC, FINRA, Federal Register, exchange, or official provider page. **(Secondary)** means a law firm, trade press, or vendor blog. **(Unverified)** means I could not confirm it in this session.

---

## Market structure & regulation

### Takeaway
2024–2026 brought a large amount of US equity market-structure change. The key items are T+1 (live since May 2024), a tiered round-lot definition (live Nov 2025), odd-lot quote dissemination on the SIPs (Apr/May 2026), the end of the $25k PDT rule (effective June 4, 2026, with phase-in to Oct 2027), and 23x5 exchange trading (Nasdaq/24X targeting Dec 6, 2026). The half-penny tick and access-fee cuts have been delayed twice and now have a compliance date of Nov 2027; the SEC is reviewing them and has proposed rescinding the trade-through rule (Rule 611). Optional semiannual reporting is still only a proposal.

### Cited Findings

**T+1 settlement**
- Event (adoption) 2023-02-15 | Effective 2023-05-05 | Compliance **2024-05-28**. The SEC shortened standard settlement from T+2 to T+1 by a 3-2 vote. On 2024-05-21 Chair Gensler issued a statement warning of a possible short-term uptick in settlement fails. — [SEC press release 2024-62](https://www.sec.gov/news/press-release/2024-62) (Primary); [Investor.gov bulletin](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/new-t1-settlement-cycle-what-investors-need-know-investor-bulletin) (Primary); [A&O Shearman](https://www.aoshearman.com/en/insights/t1-settlement-coming-may-28-2024) (Secondary)
  - [P] Backtests that model cash or settlement timing, such as free-riding or the timing of reinvested proceeds, should use T+1 from 2024-05-28 and T+2 before that.
  - [H] Settlement-cycle change is a candidate structural break for any event study on fails-to-deliver or short-interest dynamics around the date.

**Reg NMS amendments: tick size (Rule 612), access fees (Rule 610(c)), round lots, odd-lot information**
- Event (adoption) **2024-09-18** | Fed. Reg. publication 2024-10-08. The rules set a $0.005 tick for certain NMS stocks, cut the access-fee cap from 30 mils to 10 mils for stocks priced at $1.00 or more, tie the round lot to share price, and add a "best odd-lot order" to SIP data. — [SEC press release 2024-137](https://sec.gov/newsroom/press-releases/2024-137) (Primary); [SEC fact sheet](https://www.sec.gov/files/34-101070-fact-sheet.pdf) (Primary); [Federal Register 2024-21867](https://www.federalregister.gov/documents/2024/10/08/2024-21867/regulation-nms-minimum-pricing-increments-access-fees-and-transparency-of-better-priced-orders) (Primary)
- **Round lot definition: compliance 2025-11-03.** The tiers are 100 shares up to $250, 40 shares for $250.01–$1,000, 10 shares for $1,000.01–$10,000, and 1 share above $10,000. — [Nasdaq Trader UTP notice](https://www.nasdaqtrader.com/TraderNews.aspx?id=UTP2025-18) (Primary); [Deloitte summary](https://www2.deloitte.com/content/dam/Deloitte/us/Documents/Advisory/us-advisory-sec-reg-nms-updates-october-2024.pdf) (Secondary). Morrison & Foerster (2026-06-12) says the tiered round lot was adopted "in November 2025" and "has already begun to alter" Rule 611's practical scope. — [MoFo](https://www.mofo.com/resources/insights/260612-sec-proposes-landmark-rollback-of-core-regulation) (Secondary)
- **Odd-lot information: rule compliance 2026-05-04.** The CTA and UTP SIPs scheduled mandatory odd-lot quote dissemination to start on **2026-04-27**. — [Nasdaq Trader UTP2026-2](https://nasdaqtrader.com/TraderNews.aspx?id=UTP2026-2) (Primary); [Cboe notice](https://www.cboe.com/notices/content/?id=59495) (Primary). I did not find a post-launch confirmation.
- **Tick size and access fee: delayed twice.** On 2025-10-31 the SEC issued an exemptive order moving compliance from Nov 2025 to the first business day of Nov 2026 (FR publication 2025-11-17). This followed the D.C. Circuit's denial of a petition for review on 2025-10-14. — [Federal Register 2025-19926](https://www.govinfo.gov/content/pkg/FR-2025-11-17/html/2025-19926.htm) (Primary). On **2026-06-11** a second order (Rel. 34-105656, FR 2026-06-15) moved compliance for Rules 600(b)(89)(i)(F), 610(c) and 612 to the **first business day of November 2027**. The stated reason was "orderly implementation... in light of other regulatory initiatives," and Chair Atkins directed staff to review Rules 610(c) and 612 by year-end. — [SEC order 34-105656](https://www.sec.gov/files/rules/exorders/2026/34-105656.pdf) (Primary, but I could not parse the PDF text); [TradeInformer](https://tradeinformer.com/regulations/sec-extends-nms-relief-rule-611-repeal-2027) (Secondary); [MoFo](https://www.mofo.com/resources/insights/260612-sec-proposes-landmark-rollback-of-core-regulation) (Secondary)
- **Rule 611 (trade-through) and Rule 610(e) rescission proposed 2026-06-11.** The proposal has a 60-day comment period; its status as of 2026-11-29 is unconfirmed. — [MoFo](https://www.mofo.com/resources/insights/260612-sec-proposes-landmark-rollback-of-core-regulation) (Secondary)
  - [P] Quote-based features such as spreads, depth, and NBBO size change their meaning across 2025-11-03 for stocks above $250, because round lots got smaller. Odd-lot SIP data from Apr/May 2026 changes the content of "top of book." Feature pipelines need regime flags at these dates. One vendor, Massive, changed its stock quote sizes from round lots to shares. — [Massive blog](https://massive.com/blog/change-stocks-quotes-round-lots-to-shares) (Primary, provider)
  - [H] Hypotheses to test: tighter quoted spreads and changes in displayed depth for high-priced stocks after 2025-11-03. Any half-penny-tick effect cannot be observed before Nov 2027 at the earliest, and may never be if the rule is changed after the staff review.

**FINRA pattern day trader (PDT) rule replacement**
- FINRA filed SR-FINRA-2025-017 on 2025-12-29. The SEC gave accelerated approval on **2026-04-14** (Rel. 34-105226). FINRA Regulatory Notice 26-10 was published **2026-04-20**. **Effective 2026-06-04.** Firms may phase in implementation over 18 months, ending **2027-10-20**. New intraday margin standards in Rule 4210(d)(2) replace the day-trading margin requirements in full, including the day-trade count test and the $25,000 minimum equity. — [FINRA Regulatory Notice 26-10](https://www.finra.org/rules-guidance/notices/26-10) (Primary); [E*TRADE explainer](https://us.etrade.com/knowledge/library/margin/pattern-day-trading-rule-change) (Secondary)
  - [P] Small-account intraday strategy testing is no longer blocked by the $25k minimum, but each broker may still enforce the old rule until its own phase-in date, up to 2027-10-20. Check your broker's status rather than assuming.
  - [H] Hypothesis: more retail intraday activity in small and illiquid names after mid-2026. Any test needs a control, because several brokers adopted the change at different dates.

**23/5 and overnight equity trading**
- **24X National Exchange**: SEC approval in 2024 (Rel. 34-101431). The first stage launched **2025-09-29** with only pre-market, core, and post-market sessions; overnight trading had not started. — [Federal Register 2025-19015](https://www.govinfo.gov/content/pkg/FR-2025-09-30/html/2025-19015.htm) (Primary); [SEC approval order 34-101431](https://www.sec.gov/files/rules/other/2024/34-101431.pdf) (Primary); [Mondo Visione / press release](https://m.mondovisione.com/news/24x-national-exchange-opens-for-trading-as-first-sec-approved-235-stock-exchang-20251015) (Secondary)
- **Nasdaq 23/5**: the core rule was reportedly approved **2026-04-10**. The overnight session runs 9:00 p.m.–4:00 a.m. ET, Sunday 9 p.m. through Friday 8 p.m., with a one-hour pause. The target go-live is **2026-12-06**, contingent on the SIPs. The SIP plan amendment to extend hours was submitted on 2025-12-19. WilmerHale (2026-09-29) lists five exchanges, including Nasdaq and 24X, with conditional approval for 23x5. — [Databento](https://databento.com/blog/us-equities-overnight-trading) (Secondary); [WilmerHale](https://www.wilmerhale.com/en/insights/client-alerts/20260929-23x5-trading-comes-to-us-exchanges-what-firms-should-know-before-launch) (Secondary); [Nasdaq newsroom](https://www.nasdaq.com/newsroom/sec-24-hour-trading-roundtable-chuck-mack-on-resilient-overnight-market) (Primary, exchange); [Forbes 2026-11-11](https://www.forbes.com/sites/investor/2026/11/11/24-hour-trading-is-coming-to-us-stock-markets/) (Secondary)
- **NYSE Arca 22-hour weekday trading** (1:30 a.m.–11:30 p.m. ET): SEC accelerated approval in **February 2025**, launch targeted for 2026 and dependent on the SIPs. I could not confirm a live date. — [NYSE extended-hours page](https://www.nyse.com/trade/equities/extended-hours-trading) (Primary); [Bloomberg Law](https://news.bloomberglaw.com/capital-markets/nyse-to-extend-trading-to-22-hours-a-day-on-arca-exchange) (Secondary)
- **Blue Ocean ATS**: it cancelled trades and halted on **2024-08-05**, partially reopened 2024-08-12, and completed a capacity upgrade on 2024-08-19. It saw record activity after the DeepSeek news on 2025-01-26, and in October 2025 it partnered with NYSE Cloud Streaming for overnight data. — [Bloomberg 2024-08-06](https://www.bloomberg.com/news/articles/2024-08-06/biggest-overnight-stock-venue-suspends-trading-after-volatility) (Secondary); [Reuters via XM](https://xm.com/research/markets/allNews/reuters/us-overnight-trading-platform-blue-ocean-completes-fix-for-capacity-issues-53908645) (Secondary); [Blue Ocean newsletter Oct 2025](https://www.urbanacorp.com/ndgcnt/uploads/2025/11/October-2025-Blue-Ocean-Newsletter.pdf) (Secondary)
  - [P] The "close" used for daily bars may become ambiguous once exchange overnight sessions exist. Define bar boundaries explicitly as the 16:00 ET official close, and treat overnight prints as a separate series.
  - [H] Hypotheses: (i) part of overnight return and price discovery moves from the next open into the overnight session after 2026-12-06; (ii) the overnight return anomaly literature may need re-testing after the change. The August 2024 Blue Ocean trade cancellations show that overnight prints can be cancelled, so treat them as fragile data.

**Optional semiannual reporting**
- Proposed **2026-05-05** (Rel. 33-11414). A company could file a semiannual Form 10-S instead of three 10-Qs. Quarterly reporting stays the default, and the election would be made annually by checkbox. The comment deadline is reported as 2026-07-06, though sources vary. **As of 2026-11-29 I found no final rule.** — [SEC proposed rule 33-11414](https://www.sec.gov/files/rules/proposed/2026/33-11414.pdf) (Primary); [Atkins statement](https://www.sec.gov/newsroom/speeches-statements/atkins-statement-proposing-release-semiannual-reporting-050526) (Primary); [Deloitte Heads Up](https://dart.deloitte.com/USDART/home/publications/deloitte/heads-up/2026/sec-proposes-semi-annual-reporting) (Secondary); [PwC In Brief](https://viewpoint.pwc.com/content/dam/pwc-madison/ditaroot/us/en/pwc/in_briefs/2026/assets/usib202603.pdf.coredownload.pdf) (Secondary). One issuer, Oppenheimer, says it intends to keep reporting quarterly. — [Oppenheimer 10-Q, Q3 2026](https://www.sec.gov/Archives/edgar/data/0000791963/000162828026068450/opy-20260930.htm) (Primary)
  - [P] If the rule is adopted, fundamental datasets would contain a mix of quarterly and semiannual reporting frequencies. Point-in-time pipelines would need a reporting-frequency flag per firm-period, and TTM calculations would break for electing firms.
  - [H] Hypotheses: post-earnings-announcement drift and other earnings-surprise signals would weaken or change for electing firms, and the choice to elect is itself a possible signal through self-selection. These are untestable until a final rule and actual elections exist.

**Payment for order flow and order-execution rules**
- On **2025-06-12** the SEC formally withdrew 14 proposed rules, including the Order Competition Rule (aimed at retail PFOF practices), Regulation Best Execution, the predictive data analytics (PDA) conflicts rule from July 2023, and CAT data-security amendments. The SEC said it would issue new proposals if it pursues these areas. — [Proskauer](https://www.proskauer.com/alert/sec-withdraws-fourteen-rule-proposals) (Secondary); [Paul Hastings](https://www.paulhastings.com/insights/client-alerts/sec-withdraws-14-pending-rule-proposals) (Secondary); [Global Trading](https://www.globaltrading.net/?p=38776) (Secondary)
  - [P] There is no new compliance burden on brokers' AI tooling from the PDA rule. That matters little for a personal project, except that broker-provided "AI" features face less specific regulation.
  - [H] PFOF-based zero-commission retail routing continues. Hypotheses about retail order flow, such as marketable retail flow predicting returns, keep their current institutional setup.

**Consolidated Audit Trail (CAT)**
- On **2025-02-10** an exemptive order let broker-dealers stop reporting names, addresses, and years of birth of natural persons to CAT. CAT LLC later proposed ending all PII reporting and deleting existing PII. — [SEC press release 2025-38](https://www.sec.gov/newsroom/press-releases/2025-38) (Primary); [FINRA blog](https://finra.org/media-center/blog/eliminating-all-pii-from-cat) (Primary)
- The Eleventh Circuit vacated the 2023 CAT funding model order. On **2025-09-30** the SEC issued an order to reduce CAT operating costs, for example by ending interim lifecycle linkages absent a regulator request, with expected savings of $20–27M. — [SEC press release 2025-127](https://www.sec.gov/newsroom/press-releases/2025-127-sec-issues-order-reduce-operating-costs-consolidated-audit-trail) (Primary); [Atkins statement](https://www.sec.gov/newsroom/speeches-statements/atkins-093025-consolidated-audit-trail-new-day-cat) (Primary); [InvestmentNews](https://www.investmentnews.com/regulation-and-legislation/sec-moves-to-cut-costs-for-consolidated-audit-trail-after-court-setback/262325) (Secondary)
  - [P/H] Minimal direct effect. CAT data is not available to individuals. Lower broker costs could slightly reduce pressure on retail pricing, but that is speculative.

**Tokenized equities**
- On **2026-09-17** the SEC issued an "Innovation Exemption" (press release 2026-90). It consists of two five-year conditional exemptions for permissioned on-chain trading of "Tokenized NMS Stock," including through AMMs and liquidity pools. It excludes OTC securities, synthetics, rights, and warrants, and gives no Investment Company Act relief. Issuers have a 30-day opt-out. — [SEC press release 2026-90](https://www.sec.gov/newsroom/press-releases/2026-90-sec-issues-innovation-exemption-facilitate-trading-tokenized-nms-stock-request-comment) (Primary); [Sullivan & Cromwell](https://www.sullcrom.com/insights/memo/2026/September/SEC-Issues-Innovation-Exemption-for-Tokenized-Securities) (Secondary); [White & Case](https://www.whitecase.com/insight-alert/sec-creates-five-year-conditional-innovation-exemption-onchain-trading-tokenized-us) (Secondary)
- Earlier in 2026, Nasdaq and NYSE adopted rule changes to let certain tokenized securities trade within existing exchange frameworks. Nasdaq's 8-K says the SEC approved its tokenized-settlement proposal, but I could not determine the approval date. Nasdaq also criticized the Innovation Exemption, saying it impairs issuers' ability to understand trading in their own securities. — [Nasdaq 8-K exhibit](https://www.sec.gov/Archives/edgar/data/0001120193/000119312526171829/d148002dex991.htm) (Primary); [Skadden](https://www.skadden.com/insights/publications/2026/09/sec-innovation-exemption-establishes) (Secondary)
  - [P] There may be new off-exchange price series for tokenized NMS stocks. Treat them as separate venues with unknown data quality, and do not merge them into consolidated prices.
  - [H] Hypothesis: price dislocations between tokenized and listed versions, especially outside US hours. This is untested, and liquidity is unknown.

### Inferences
- For a personal research stack, the practical dates to hard-code as regime flags are **2024-05-28** (T+1), **2025-11-03** (round lots), **2026-04-27/05-04** (odd-lot SIP data), **2026-06-04** (PDT replacement effective), and **2026-12-06** (target for Nasdaq/24X overnight; confirm after the fact). The Rule 612/610(c) date (Nov 2027) is soft and may change again.
- The regulatory direction under the current SEC is deregulatory: rescinding Rule 611, withdrawing proposals, cutting CAT costs, granting exemptions for tokenization, and proposing optional semiannual reports. A plausible consequence is more fragmented data and less uniform disclosure, which raises data-engineering costs for small researchers.

### Gaps
- I could not parse the primary text of SEC order 34-105656, so the Nov 2027 date rests on secondary sources (TradeInformer, MoFo).
- I could not confirm the actual go-live of odd-lot SIP dissemination after 2026-04-27, of NYSE Arca's 22-hour session, or of the Nasdaq/24X overnight session. The 2026-12-06 date is a target.
- I could not confirm the comment-period outcome for the Rule 611 rescission or the semiannual reporting proposal.
- I did not establish the status of the 2024 Rule 605 amendments (order execution disclosure) or whether their compliance date was extended. I also did not verify the reported Dec 2025 SEC staff no-action relief for a DTC tokenization pilot.
- I found no reliable source on whether Blue Ocean's planned migration to MEMX technology was completed, or on its 2026 operating status.

---

## Market-data & API changes

### Takeaway
Free or cheap retail data access changed considerably. IEX Cloud closed (Aug 2024), Polygon became Massive (Oct 2025) with backward-compatible endpoints, yfinance has faced persistent Yahoo rate limiting since late 2024 and 2025, X moved its API to pay-per-use (beta Oct 2025, official Feb 2026), and EDGAR access for filers (not readers) moved to EDGAR Next with Login.gov in Sept 2025. TD Ameritrade's API is gone, and the Schwab Trader API replaced it with a fresh registration requirement.

### Cited Findings
- **IEX Cloud shutdown**: announced **2024-05-31**, all endpoints off on **2024-08-31**. The IEX exchange itself continues. Former IEX Cloud staff bought the assets days before shutdown. — [WatersTechnology](https://waterstechnology.com/data-management/7951882/iex-cloud-closure-forces-fintech-clients-to-seek-data-alternatives) (Secondary); [WatersTechnology asset sale](https://waterstechnology.com/trading-tech/7951983/facing-platform-shutdown-former-iex-cloud-head-buys-its-assets-in-11th-hour-bid) (Secondary); [Alpha Vantage analysis](https://www.alphavantage.co/iexcloud_shutdown_analysis_and_migration/) (Secondary, competitor)
  - [P] Any legacy code using IEX Cloud is dead. This is a reminder to keep a vendor-abstraction layer and a local cache.
- **Polygon.io becomes Massive**: effective **2025-10-30** 4 p.m. ET, with a press release on 2025-11-03. Existing APIs keep working, `api.polygon.io` stays supported "for an extended period," and `api.massive.com` runs in parallel. Invoices now name Massive.com, Inc. — [EIN Presswire release](https://www.einpresswire.com/article/863823068/polygon-io-is-now-massive) (Primary, company); [FISD](https://fisd.net/polygon-io-is-now-massive) (Secondary)
  - [P] Plan to migrate the base URL to `api.massive.com`. The legacy domain has no stated sunset date, so treat that as a risk to monitor.
- **yfinance / Yahoo rate limiting**: users reported 429s after about 950 tickers following a change around **2024-11-13**, and `YFRateLimitError` reports continued through April–May 2025 across versions 0.2.57–0.2.59. Version 0.2.62 changed rate-limit detection and moved the HTTP layer to `curl_cffi`. Yahoo publishes no rate-limit documentation. — [yfinance issue #2422](https://github.com/ranaroussi/yfinance/issues/2422) (Primary, project tracker); [yfinance discussion #2431](https://github.com/ranaroussi/yfinance/discussions/2431) (Primary, project tracker); [yfinance issue #2128](https://github.com/ranaroussi/yfinance/issues/2128) (Primary, project tracker)
  - [P] yfinance is unsuitable as a primary research data source: it is unofficial, undocumented, prone to breaking, and has no point-in-time or survivorship guarantees. Use it only for prototyping, with aggressive caching.
- **X (Twitter) API**: a pay-per-use closed beta started around **2025-10-21**, and pay-per-use launched officially around **2026-02** with prepaid credits and per-endpoint prices, capped at about 3M post reads per month before Enterprise. Free legacy users got a one-time $10 voucher. A vendor blog reports Basic was force-migrated after 2026-06-01 and Pro deprecated on 2026-08-14 (Unverified). — [X docs pricing](https://docs.x.com/x-api/getting-started/pricing) (Primary); [TechCrunch 2025-10-21](https://techcrunch.com/2025/10/21/x-is-testing-a-pay-per-use-pricing-model-for-its-api) (Secondary); [Gigazine 2026-02-09](https://gigazine.net/gsc_news/en/20260209-x-api-pay-per-use) (Secondary); [Blotato](https://www.blotato.com/blog/twitter-api-pricing) (Secondary, vendor, unverified dates)
  - [P] Social-sentiment data collection is now metered. A small project can budget per call, but historical full-archive collection remains expensive.
- **TD Ameritrade API sunset and Schwab Trader API**: TDA registration was disabled before the Schwab integration, and the old API reportedly stopped working around **2024-05-13**. Old TDA apps and tokens do not carry over. Schwab offers "Trader API – Individual" for personal use and "Commercial," each requiring access review. — [TDA API forums](https://apiforums.tdameritrade.com/guides) (Primary, legacy); [Wealth-Lab](https://wealth-lab.com/Discussion/TD-Ameritrade-API-disabled-for-new-users-9094) (Secondary); [QuantVPS guide](https://www.quantvps.com/blog/schwab-api-thinkorswim-guide) (Secondary)
- **Alpaca**: its changelog shows multi-leg (Level 3) options live in the Trading API, index options (SPX/XSP/VIX) in paper trading, hard-to-borrow locates, API-enabled IRAs, an MCP server, and an agent "Skills Library." Alpaca also published a changelog entry on CTS Reg NMS round-lot enhancements. Exact dates were not visible. — [Alpaca changelog](https://docs.alpaca.markets/changelog) (Primary)
- **SEC EDGAR Next**: compliance **2025-09-15**. Legacy CIK and passphrase login was retired, Login.gov is required per individual, enrollment closed **2025-12-19** at 10 p.m. ET, and filers that missed it must use Form ID review from 2025-12-22. This affects **filers**; public read access to EDGAR full-text search and APIs is not described as changed. — [SEC: Enroll in EDGAR Next](https://www.sec.gov/submit-filings/filer-support-resources/how-do-i-guides/enroll-edgar-next) (Primary); [SEC EDGAR Next FAQ](https://www.sec.gov/submit-filings/improving-edgar/edgar-next-improving-filer-access-account-management/edgar-next-frequently-asked-questions) (Primary); [Linklaters](https://www.linklaters.com/knowledge/publications/alerts-newsletters-and-guides/2025/august/13/edgar-next-enrollment-required-by-september-15-to-avoid-filing-interruptions) (Secondary)
  - [P] There is no change for reading data with EDGAR APIs or bulk XBRL. Continue to send a declared User-Agent and respect the SEC's fair-access limits.
- **Overnight data feeds**: Blue Ocean overnight data is integrated into NYSE Cloud Streaming (October 2025). — [Blue Ocean newsletter](https://www.urbanacorp.com/ndgcnt/uploads/2025/11/October-2025-Blue-Ocean-Newsletter.pdf) (Secondary)

### Inferences
- The sturdiest low-cost stack for a personal project is official, documented APIs: EDGAR for fundamentals and filings, plus a paid but cheap vendor (Massive, Databento, Alpaca data) for prices. Scrapers such as yfinance are fallbacks only.
- Every vendor change in this period (IEX Cloud, Polygon to Massive, TDA to Schwab, X tiers) argues for a thin adapter layer, a local Parquet cache, and recorded vendor and version metadata in each backtest's provenance.

### Gaps
- I did not research Nasdaq or NYSE market-data fee schedule changes for 2024–2026 (no specific filings found in this session).
- I found no confirmed official Robinhood public trading API or new IBKR web API launch in 2024–2026; the search produced only unofficial sources.
- I did not confirm Schwab Trader API changes in 2025–2026, such as rate limits or token lifetime.
- I could not verify the X Basic and Pro deprecation dates against official X announcements.
- I did not check for 2025–2026 yfinance status after version 0.2.62.

---

## Financial ML research & replication (papers, datasets, TSFMs, LLM trading competitions)

### Takeaway
The main methodological development is that **LLM look-ahead bias through memorization is now measurable**, and several 2025–2026 papers show it inflates apparent forecasting skill. Time-series foundation models (Chronos-2, TimesFM-2.5, Moirai-2.0) have been evaluated on returns with mixed-to-weak zero-shot results versus tuned gradient-boosting, though some do better on risk forecasting. Live LLM trading contests (Alpha Arena) were short, crypto-only, and statistically uninformative.

### Cited Findings
- **Lopez-Lira, Tang & Zhu, "The Memorization Problem"** (arXiv 2504.14765, first version April 2025): LLMs can recall pre-cutoff economic and financial data such as returns and earnings-call content, but "post-cutoff, we observe no recall." — [arXiv 2504.14765](https://arxiv.org/html/2504.14765v2) (Primary)
- **Gao, Jiang & Yan, "A Test of / Detecting Lookahead Bias in LLM Forecasts"** (arXiv 2512.23847, Dec 2025): a recall probe using only firm name, ticker, and date shows that memorization substantially amplifies the apparent predictive power of LLM forecasts, and that headline-based signals largely reflect recall. — [arXiv 2512.23847](https://arxiv.org/html/2512.23847v1) (Primary)
- **Look-Ahead-Bench** (arXiv 2601.13770, Jan 2026): a standardized benchmark for look-ahead bias in point-in-time LLMs for finance workflows. — [arXiv 2601.13770](https://arxiv.org/pdf/2601.13770) (Primary)
- **arXiv 2603.26797** (Mar 2026): uses membership-inference scores, building on a Min-K% "LAP" metric, to address memorization-driven bias in quant strategies. — [arXiv 2603.26797](https://arxiv.org/pdf/2603.26797.pdf) (Primary)
- **Somoza, Didisheim & Fraschini, "AI's predictable memory in financial analysis"** (Economics Letters, 2025): smaller models and finer-grained data show negligible recall bias. — [ESSEC faculty page](https://faculty.essec.edu/research/16148-ais-predictable-memory-in-financial-analysis) (Secondary)
- **"Re(Visiting) Time Series Foundation Models in Finance"** (arXiv 2511.18578, Nov 2025): covers 94 countries and 34 years. Off-the-shelf TSFMs perform weakly zero-shot on daily excess returns and underperform CatBoost and LightGBM ensembles. Portfolio results are mixed, ranging from a Chronos-large long-short at 20.17% annualized to a TimesFM-500M at −1.47%. — [arXiv 2511.18578](https://arxiv.org/html/2511.18578v1) (Primary)
- **Chronos-2** (Amazon, arXiv 2510.15821, Oct 2025): extends univariate forecasting to multivariate and covariate-aware forecasting. — [arXiv 2510.15821](https://arxiv.org/html/2510.15821v1) (Primary). A CEE equity VaR/ES study reports that zero-shot Chronos-2 reached a 90% Basel green-zone rate, matching GJR-GARCH, and 96.7% with conformal calibration. — [ecocyb.ase.ro 2026](https://ecocyb.ase.ro/nr2026_2/14_SiangLiJheng_TahulTak.pdf) (Secondary, regional journal)
- A head-to-head on five US large caps found that Moirai-2.0 and TimesFM-2.5 had the best average ranks, but Diebold-Mariano tests rejected equal accuracy in only 2 cases. — [RePEc arXiv 2606.27100](https://econpapers.repec.org/paper/arxpapers/2606.27100.htm) (Secondary listing; I did not open the paper)
- **TSFM benchmarking critique**: "Challenges and Requirements for Benchmarking Time Series Foundation Models" (arXiv 2510.13654) argues current benchmarks risk train/test leakage across pretraining corpora. — [arXiv 2510.13654](https://arxiv.org/html/2510.13654v2) (Primary)
- **Open Source Asset Pricing (Chen & Zimmermann)**: an **October 2025** release with data through Dec 2024 and new direct-download Python and R packages. Exceptions: the OptionMetrics implied-vol predictors are carried over from the Aug 2023 release, governance index predictors end in 2007, and PIN ends in 2012. — [OSAP release notes (Google Doc)](https://docs.google.com/document/d/18b77C1ZfdTVvhOES0Pf45jx6lyeJNJ4l/export?format=pdf) (Primary, author doc); [OpenSourceAP.DownloadR on CRAN](https://cran.r-project.org/web/packages/OpenSourceAP.DownloadR/citation.html) (Primary)
- **CRSP data revisions**: "Rewriting CRSP History" (JFQA, 2026) documents retroactive changes in CRSP data that affect replication. — [JFQA PDF](https://jfqa.org/wp-content/uploads/2026/02/26501_Rewriting_CRSP_History.pdf) (Primary; I read only the title and listing)
- **JKP Global Factor data**: still published at jkpfactors.com and accessible via `tidyfinance::download_data_jkp`. I found no dated 2025–2026 update notice. — [tidyfinance source](https://rdrr.io/cran/tidyfinance/src/R/download_data_jkp.R) (Secondary)
- **nof1 Alpha Arena Season 1** (about 2025-10-18 to **2025-11-03**): six LLMs each got $10k for autonomous trading of crypto perpetuals on Hyperliquid. Qwen3-Max finished about +22% and DeepSeek V3.1 was also positive. GPT-5 (reportedly −60% or worse), Gemini 2.5 Pro, Claude Sonnet 4.5, and Grok 4 lost money. A Season 1.5 was later won by a model revealed as Grok 4.20. nof1 said Season 2 would add web search and more data. — [GN Crypto](https://www.gncrypto.news/news/qwen-wins-alpha-arena-season-1-with-22-percent-returns/) (Secondary); [Decrypt](https://decrypt.co/345006/ai-crypto-trading-showdown-deepseek-grok-winning-gemini-implodes) (Secondary); [ForkLog](https://forklog.com/en/four-out-of-six-ai-models-suffer-losses-in-trading-tournament/) (Secondary); [ThinkAdvisor 2026-05-06](https://www.thinkadvisor.com/amp/2026/05/06/why-ai-bots-arent-ready-to-replace-your-fund-manager/) (Secondary)
  - What it **did** show: LLM agents can execute autonomously, and their behaviour (leverage, trading frequency) differs sharply by model.
  - What it **did not** show: skill. The test had one run per model, about two weeks, a single asset class, high leverage, and no repeated trials or significance testing. It is not evidence of an edge in US equities.
  - [P] Building an LLM-agent backtest is feasible, but the evaluation design must include multiple seeds and periods and avoid memorized periods.
  - [H] "LLMs can trade" remains an untested hypothesis for equities. Any positive LLM backtest on pre-cutoff data should be presumed contaminated until shown otherwise.

### Inferences
- [P] For any LLM-derived signal, restrict evaluation to periods **after the model's training cutoff**, or use a point-in-time model, and run a date-only recall probe (Gao et al.) as a contamination check.
- [P] Use TSFMs as volatility or risk baselines rather than return predictors. Tuned GBMs on engineered features remain the baseline to beat for cross-sectional returns.
- [P] OSAP's Python package, ending Dec 2024, provides a free set of about 200 or more replicated predictors for a personal project, subject to CRSP-revision caveats.

### Gaps
- I did not verify ML asset-pricing critiques or the factor-replication debate for 2024–2026 beyond OSAP. For example, I did not check papers on the "factor zoo" or on publication-induced decay published in this window.
- I found no dated JKP update for 2025–2026.
- I did not survey new open-source backtesting libraries for 2024–2026 (for example vectorbt releases, NautilusTrader, or zipline-reloaded status).
- The Alpha Arena figures come only from secondary crypto and finance press. I did not fetch nof1.ai's own leaderboard, and figures vary by snapshot date.
- I did not verify TimesFM-2.5 and Moirai-2.0 release dates from Google or Salesforce primary posts.

---

## Open-weight models for local inference (36 GB Apple Silicon), brief

### Takeaway
A 36 GB unified-memory Mac can comfortably run 4-bit quantized dense models up to about 30B parameters and MoE models of about 30–35B total parameters with about 3–4B active. Verified 2025–2026 releases in that class include OpenAI's gpt-oss-20b (Aug 2025) and Google's Gemma 4 family (Apr 2026, Apache-2.0, with a 26B MoE and a 31B dense model). Many 2026 "Qwen 3.x" naming and size claims come from low-quality blogs and need checking against model cards.

### Cited Findings
- **Gemma 4** (Google), released **2026-04-02** under Apache 2.0. Sizes are E2B, E4B, a 26B MoE, and a 31B dense model, with up to 256K context on the larger models. Google says it is built from Gemini 3 research and is available on Hugging Face, Kaggle, and Ollama. — [Google blog](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/) (Primary); [Google Cloud blog](https://cloud.google.com/blog/products/ai-machine-learning/gemma-4-available-on-google-cloud) (Primary)
- Community guides put Gemma 4 31B at about 17.5 GB at 4-bit and list the 26B A4B for the 24–32 GB tier. — [ai-on-mac.com](https://ai-on-mac.com/articles/best-open-llm-2026/) (Secondary, unverified)
- **Qwen family**: blogs cite "Qwen3.6 35B-A3B" (about 23–24 GB download) and "Qwen3.8-27B" (about 16 GB at 4-bit) as 32 GB-class picks. — [codepick.dev](https://codepick.dev/en/guides/qwen3-27b-mac-local/) (Secondary, **unverified**); [ReMynd](https://remyndai.com/blog/best-local-llm-for-mac-2026/) (Secondary, unverified)
- Ollama's MLX engine reportedly arrived in preview in March 2026. — [codersera](https://codersera.com/blog/apple-silicon-llms-complete-guide-2026/) (Secondary, unverified)
- **gpt-oss-20b / 120b** (OpenAI open-weight, Apache 2.0) were released in Aug 2025. The 20B targets machines with about 16 GB. — [OpenAI: Introducing gpt-oss](https://openai.com/index/introducing-gpt-oss/) (Primary; not re-fetched this session, so the date comes from my training knowledge). **Qwen3** (including 30B-A3B MoE) was released in late April 2025. — [Qwen3 blog](https://qwenlm.github.io/blog/qwen3/) (Primary; not re-fetched this session)
  - [P] Local models are adequate for parsing filings and transcripts, classifying text, and coding help. They avoid API cost and data-sharing concerns.
  - [H] The look-ahead caveat above applies with extra force: a local model's training cutoff is often undocumented, so any return-prediction use needs post-cutoff evaluation.

### Inferences
- [P] For a 36 GB Mac, a sensible choice is one MoE model with about 3–4B active parameters for speed, plus one roughly 27–31B dense model at 4-bit for quality, which leaves about 10 GB headroom for context and KV cache.

### Gaps
- I did not verify the existence, release dates, or licences of "Qwen3.6," "Qwen3.8," "Muse Glimmer," and "Inkling 2 mini" from primary sources. They appeared only in unofficial blogs.
- I did not verify memory and tokens-per-second figures on M-series 36 GB hardware.

---

## Strategy crowding, signal decay & regimes (labelled as hypotheses)

### Takeaway
2024–2026 was dominated by mega-cap concentration. The top 10 stocks were about 40% of the S&P 500 (a record 40.7% in 2025), and the "Magnificent 7" reached roughly 34–35% in mid/late 2026. Momentum returns were largely mega-cap tech beta, while value and small caps generally lagged. 0DTE options grew to a record two-thirds of SPX volume. I found no reliable documentation of a discrete momentum crash in 2025–2026. All of these are hypotheses about regime, not trade signals.

### Cited Findings
- **Concentration**: top-10 weight reached a record **40.7%** of the S&P 500 in 2025, per Pensions & Investments data as cited by an aggregator. One analysis gives 40.4% on 2026-10-01. — [Walnut Invest stats](https://walnutinvest.com/stats/market-concentration-statistics) (Secondary aggregator); [historyofmarket.com](https://historyofmarket.com/articles/magnificent-7-sp500-weight) (Secondary)
- The Magnificent 7 were reported at about 35% in early June 2026 (a claimed record), then about 32%. Other readings: 34.6% on 2026-10-27 and 34.0% on 2026-10-22 per SPY holdings. Sources conflict. — [Seeking Alpha](https://seekingalpha.com/article/4934484-is-the-s-and-p-500s-concentrated-rally-starting-to-diversify) (Secondary); [simianx](https://www.simianx.ai/stories/the-magnificent-7-in-2026-weights-concentration-risk) (Secondary); [claritx](https://www.claritx.ai/blog/sp-500-concentration-magnificent-7-risk-2026) (Secondary)
- **Factor returns**: in Q1 2026, MTUM was about +8% (about +3% vs SPY), SPYV about +2%, and IJR about −1%. The author argues momentum's lead "was mostly a restatement of mega-cap technology beta." — [Ferrante Capital](https://ferrantecapitaladvisers.com/insights/factor-performance-q1-2026-value-momentum-quality/) (Secondary, small adviser). The AQR Style Premia Alternative fund returned +17.0% for 2026 through Aug 13. — [Morningstar](https://global.morningstar.com/en-nd/stocks/factor-investing-is-very-much-alive) (Secondary). Long-run AQR factor statistics (Jan 1964–Feb 2026) show momentum at about 6.74% per year (14.2% vol), HML about 2.60%, and SMB about 0.84%. — [Portfolio Visualizer](https://www.portfoliovisualizer.com/factor-statistics) (Secondary; underlying data from AQR and Ken French)
- **0DTE options**: SPX 0DTE share was 56% (Feb 2025), more than 61% (May 2025), 62.4% (Aug 2025), and averaged 59% for full-year 2025 (2.3M contracts/day). It hit a record **66.2%** in July 2026, a record monthly ADV of 3.4M in Sept 2026, and a record ADV of 3.58M in Oct 2026. — [Cboe Feb 2025](https://www.cboe.com/insights/posts/spx-0-dte-options-jumped-to-record-56-share-in-feb/) (Primary); [Cboe Aug 2025](https://www.cboe.com/insights/posts/spx-0-dte-options-jump-to-record-62-share-in-august) (Primary); [Cboe State of Options 2025](https://www.cboe.com/insights/posts/the-state-of-the-options-industry-2025/) (Primary); [Cboe July 2026](https://www.cboe.com/insights/posts/market-metrics-that-matter-derivatives-july-2026-volume-highlights) (Primary); [Cboe Oct 2026](https://www.cboe.com/insights/posts/market-metrics-that-matter-derivatives-october-2026-volume-highlights) (Primary)
- **Retail and overnight flow episodes**: record Blue Ocean overnight volume came after the DeepSeek announcement on 2025-01-26, and the 2024-08-05 volatility spike triggered Blue Ocean trade cancellations. — [Blue Ocean newsletter](https://www.urbanacorp.com/ndgcnt/uploads/2025/11/October-2025-Blue-Ocean-Newsletter.pdf) (Secondary); [Bloomberg](https://www.bloomberg.com/news/articles/2024-08-06/biggest-overnight-stock-venue-suspends-trading-after-volatility) (Secondary)

**Hypotheses to test (not conclusions):**
- H1: With the top 10 at about 40% of the index, equal-weight versus cap-weight factor portfolios diverge more than usual, so factor conclusions are sensitive to weighting scheme and mega-cap exclusion.
- H2: The momentum factor's 2024–2026 return is substantially explained by exposure to a single industry or theme (AI/semis), which raises crash risk if that theme reverses (cf. 2009 and 2020 momentum crashes).
- H3: Record 0DTE share changes intraday volatility patterns, such as end-of-day dealer hedging flows. The evidence in the literature is mixed, and I did not verify it here.
- H4: Value and small-cap underperformance continues to be a regime rather than a permanent decay. Long-run premia remain positive but small.

### Inferences
- [P] Any personal factor study should report results with and without the top 10 names and under both equal and cap weighting, and should split samples at 2023 to separate the AI-concentration regime.

### Gaps
- I could not obtain primary factor-return series for 2024–2026 (AQR, Ken French, S&P DJI) in this session. The factor figures above are secondary and partly conflicting.
- I found no reliable source documenting a 2025–2026 momentum crash episode, so whether one occurred is unconfirmed. I did not check the April 2025 tariff-shock period specifically for momentum or low-vol behaviour.
- I did not verify the quality and low-volatility factor results for 2024–2026.
- I did not research the evidence on crowding measures (for example short-interest crowding or hedge-fund overlap) for 2024–2026.

---

## Changes in disclosure practices

### Takeaway
AI-risk disclosure in 10-Ks rose sharply: 72% of the S&P 500 reported at least one material AI risk in 2025, up from 58% in 2024 and 12% in 2023. The SEC withdrew the PDA rule but has an enforcement record on "AI-washing" (2024 cases). The largest pending change to reporting frequency is the optional semiannual Form 10-S, which is still only proposed. EDGAR Next changed filer access, not reader access.

### Cited Findings
- **AI risk factors**: 72% of S&P 500 companies disclosed at least one material AI risk in 2025 10-Ks (filings through 2025-08-15), up from 58% and 12% in 2023. Reputational risk was the most cited category (38%), cybersecurity about 20%, and regulatory/legal about one in eight. — [Conference Board press release](https://conference-board.org/press/AI-risks-disclosure-2025) (Primary, research org); [Harvard Law Forum 2025-10-15](https://corpgov.law.harvard.edu/2025/10/15/ai-risk-disclosures-in-the-sp-500-reputation-cybersecurity-and-regulation/) (Secondary)
- **AI-washing enforcement**: in March 2024 the SEC settled with Delphia ($225k) and Global Predictions ($175k) under the Advisers Act. Further actions followed against QZ Asset Management (Aug 2024) and Rimar Capital (Oct 2024). — [Orrick](https://www.orrick.com/en/Insights/2024/03/AI-Washing-SEC-Enforcement-Actions-Underscore-the-Need-for-Companies-to-Stick-to-the-Facts) (Secondary); [Harvard Law Forum 2024-10-22](https://corpgov.law.harvard.edu/2024/10/22/sec-settles-charges-for-defrauding-investors-in-ai-washing-scheme/) (Secondary); [Thomson Reuters](https://www.thomsonreuters.com/en-us/posts/investigation-fraud-and-risk/ai-washing-enforcement) (Secondary)
- **PDA rule withdrawn on 2025-06-12** (see Market structure). — [Proskauer](https://www.proskauer.com/alert/sec-withdraws-fourteen-rule-proposals) (Secondary)
- **Semiannual reporting proposal on 2026-05-05** (see Market structure). — [SEC 33-11414](https://www.sec.gov/files/rules/proposed/2026/33-11414.pdf) (Primary)
  - [P] Text features built from 10-K risk factors, such as AI-mention counts, have a strong time trend and need de-trending or cross-sectional normalization by year, or they will mainly measure calendar time.
  - [H] Hypothesis: the change in AI-risk disclosure carries information about exposure, but boilerplate adoption (72% of firms) likely dilutes it. Test it in the cross-section within year.

### Inferences
- [P] For filing-based NLP, the comparability break is in 2023–2025, when AI language became pervasive. Use within-year ranks.

### Gaps
- I did not research 2024–2026 changes to XBRL or Inline XBRL requirements, such as new taxonomies, the cybersecurity disclosure tagging phase-in, or the climate rule's status (the SEC ended its defense of the climate rule in 2025 according to my background knowledge, which I did not verify here).
- I did not research changes in earnings-call transcript availability, such as vendor pricing or free sources.
- I found no confirmed 2025–2026 SEC AI-washing enforcement actions or details of the Cyber and Emerging Technologies Unit (CETU) in this session.

---

## Digital assets: regulatory context only

### Takeaway
US stablecoin legislation (the GENIUS Act) became law in July 2025. In Sept 2025 the SEC approved generic listing standards for commodity-based trust shares, which removed the case-by-case gate for many crypto ETPs. The broader CLARITY market-structure bill failed a Senate cloture vote (49–50) on 2026-09-15 and is unlikely before the new Congress. In Sept 2026 the SEC granted a tokenized-NMS-stock Innovation Exemption.

### Cited Findings
- **GENIUS Act** (payment stablecoins): expected signature on **2025-07-18**. A 2026 prospectus describes it as the first comprehensive federal framework for payment stablecoins. — [Bitwise XRP ETF 424B3 (2026)](https://www.sec.gov/Archives/edgar/data/0002039525/000121390026104143/ea0306697-424b3_bitwisexrp.htm) (Primary filing; I did not directly confirm the signing date in this session)
- **Generic listing standards for Commodity-Based Trust Shares**: approved **2025-09-17**. On the same day the SEC approved the Grayscale Digital Large Cap Fund and certain Cboe bitcoin index options. Registration statements still need effectiveness, and leveraged/inverse products still need individual 19(b) filings. — [SEC press release 2025-121](https://www.sec.gov/newsroom/press-releases/2025-121-sec-approves-generic-listing-standards-commodity-based-trust-shares) (Primary); [Goodwin](https://www.goodwinlaw.com/en/insights/publications/2025/10/alerts-finance-dcb-crypto-and-commodity-based-etps-poised-to-boom) (Secondary)
- **CLARITY Act**: passed the House in July 2025. Senate Agriculture advanced it 12–11 on 2026-01-29, Senate Banking advanced its version in May 2026, a merged text followed in July 2026, and **cloture failed 49–50 on 2026-09-15**. — [DLA Piper](https://www.dlapiper.com/en/insights/publications/2026/09/senate-fails-to-advance-the-clarity-act) (Secondary); [FinTech Weekly tracker](https://www.fintechweekly.com/news/what-is-the-clarity-act-digital-asset-market-structure-explained-2026) (Secondary)
- **Tokenized NMS stock Innovation Exemption on 2026-09-17** (see Market structure). — [SEC press release 2026-90](https://www.sec.gov/newsroom/press-releases/2026-90-sec-issues-innovation-exemption-facilitate-trading-tokenized-nms-stock-request-comment) (Primary)
  - [P] Crypto ETPs give exchange-listed, EDGAR-documented price series for research on cross-asset correlations, so venue-specific crypto data is not required.
  - [H] Hypothesis: equity factor portfolios gained new crypto-correlated constituents (miners, treasury-holding companies, ETP issuers). Check whether crypto beta contaminates small-cap or momentum factors in 2024–2026.

### Inferences
- The regulatory status of crypto market structure remains unsettled as of 2026-11-29. Assumptions about the legal treatment of crypto-linked equities should be treated as unstable.

### Gaps
- I did not confirm the GENIUS Act signing date or its implementing-rule timeline from Congress.gov or Treasury.
- I did not review spot ETH ETF (2024), staking-in-ETP, or altcoin ETP approval dates for 2025–2026 individually.
- I did not verify other changes in SEC crypto posture in 2025, such as rescinding SAB 121, dismissing enforcement cases, or the Crypto Task Force.
- Non-US: I did not research EU MiCA implementation (fully applicable from Dec 2024) in this session.
