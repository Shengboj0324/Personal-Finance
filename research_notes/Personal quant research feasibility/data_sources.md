# Financial Data Sources for an Individual Quant Researcher (US equities/ETFs default)

Research date: 2026-11-29. About 22 search/fetch calls. Only pages actually fetched or seen in search results are cited. Official-page fetches: SEC EDGAR API docs, SEC "Accessing EDGAR Data", Tiingo pricing, Alpha Vantage premium, Massive pricing (only partly rendered). Many other figures come from search-result summaries of official pages or from aggregators; these are marked **[agg]** and need re-checking. Anything not verified this session is in the Gaps sections and is marked "background knowledge, unverified".

---

## Q1. What sources exist by category, and how do they compare (coverage, granularity, history, update frequency, access, licensing, cost, reliability, point-in-time)?

### Takeaway
A free stack built on SEC EDGAR, FRED/ALFRED, Stooq and yfinance (best-effort), plus academic factor libraries, covers prices, filings-based fundamentals, macro vintages and factor returns. Survivorship-free prices, point-in-time vendor fundamentals, estimates and transcripts all cost money. Cheap individual price APIs run about $20–$80/month; survivorship-free US data starts around $630/year (Norgate Platinum).

### Comparison table (prices/volume, corporate actions, delistings)

| Source | Coverage / granularity | History | Access | Licensing / ToS | Cost (as found) | Reliability / PIT notes |
|---|---|---|---|---|---|---|
| yfinance (Yahoo, unofficial) | Global daily/intraday OHLCV, dividends, splits, some fundamentals | Long daily history (depth not verified) | Python scraping library, no key | Yahoo terms bar automated collection and commercial or high-volume use without consent | Free | Frequent `YFRateLimitError` / 429s in 2025, with reports persisting across versions 0.2.57–0.2.59; limits are not published |
| Stooq | Daily OHLCV for US and global equities, indices, FX | Long (depth not verified) | CSV download; since about March 2026 needs a CAPTCHA-issued API key; daily hit quota | Not verified | Free | pandas-datareader's Stooq reader breaks without a key (no official fix found) |
| Tiingo | EOD prices for about 49.7k US/Chinese stocks and 60.9k ETFs/mutual funds; fundamentals | 30+ yrs prices; fundamentals 5 yrs (free) / 15+ yrs (Power) | REST API | Individual plans are "internal use only": no display or sharing; commercial internal use priced separately | Free: 50 req/hr, 1,000/day, 500 symbols/mo. Power: $30/mo ($300/yr). Commercial internal: $50/mo | Fundamentals API is a third-party add-on |
| Alpha Vantage | Equities, FX, crypto, technical indicators | Not verified | REST API | Realtime / 15-min delayed US data and options need a separate entitlement process | Free: 25 req/day. Premium: $49.99/mo (75 req/min) to $249.99/mo (1,200 req/min) | Free tier too small for universe-scale research |
| Massive (formerly Polygon.io) | US stocks: aggregates, trades, quotes, reference data, financials | Starter 5 yrs; Developer 10 yrs **[agg]**; Advanced "20+ years" | REST, websockets, file downloads | Individual plans labeled "Individual use only"; business plans separate | Basic $0; Starter $29/mo (15-min delayed, 5 yrs); Developer $79/mo **[agg]**; Advanced $199/mo; Financials & Ratios $29/mo; annual billing saves 20% | Rebrand date conflicts across sources (Oct 30, 2025 vs early 2026) |
| Alpaca Market Data | US equities bars, trades, quotes | Historical SIP available | REST and websocket | Not verified | Free: IEX-only real-time (about 2–3% of trades); SIP data delayed 15 min; historical SIP older than 15 min is free and identical to paid. Algo Trader Plus $99/mo (real-time SIP plus OPRA) | IEX-only quotes can differ from the consolidated market |
| Databento | Tick/L1/L2/L3 and OHLCV, US equities | Standard plan: 7 yrs OHLCV, 12 mo L0/L1, 1 mo L2/L3 | API and portal | Not verified | Usage-based historical at $/GB, no monthly fee; Standard $199/mo (Jan 2025 launch price); live data needs a subscription | Institutional-grade; overkill for daily research |
| EODHD | Global EOD; fundamentals feed | Not verified | REST | Not verified | All-World EOD $19.99/mo ($199/yr); Fundamentals $59.99/mo ($49.99/mo annual) **[agg]** | Promo pricing varies by page |
| Financial Modeling Prep (FMP) | Prices, fundamentals, ratios, calendars, transcripts (tier-dependent) | Not verified | REST | Personal vs commercial plan types | Conflicting: Starter/Premium/Ultimate $29/$69/$139 monthly per an FMP "personal use" page, vs $22/$59/$149 billed annually per third-party trackers **[agg]**. Limits 300/750/3,000 calls/min; bandwidth 20/50/150 GB per 30 days | Prices conflict; verify on the official page |
| Nasdaq Data Link – Sharadar | SEP (equity prices), SF1 (fundamentals), insiders (SF2), institutional 13F (SF3), fund prices; includes delisted tickers (background knowledge) | SEP: 10 yrs or full history | API and bulk | Licensed only for select use-cases; professional users must buy from Nasdaq | SEP personal: $39/mo or $299/yr (10 yrs), $399/yr (full) **[agg, undated]**; bundle price not found | SF1 is commonly described as having "as-reported" PIT dimensions (unverified) |
| Norgate Data | US equities including delisted (survivorship-free), index constituent history | Platinum from 1990; Diamond from 1950 | Desktop updater plus Python/AmiBroker etc. integrations | Subscription | Platinum: $346.50 / 6 mo, $630 / 12 mo. Diamond: $433.13 / 6 mo, $787.50 / 12 mo. Delisted stocks only in Platinum and Diamond, not Silver/Gold | Delisted symbols carry a last-traded suffix, e.g. `ALOG-201806`; an aggregator lists conflicting lower prices |
| IEX Cloud | — | — | — | — | Shut down Aug 2024 | Massive published a migration guide |

### Cited Findings

Prices / corporate actions
- Yahoo Terms of Service: no commercial activity on non-commercial properties and no "high volume activity without our prior written consent" — [Yahoo ToS (US)](https://legal.yahoo.com/us/en/frontier/terms/otos/index.html). A prior (2025-06-09) Irish version bars collecting data "using any automated means" — [Yahoo ToS previous version](https://legal.yahoo.com/ie/en/yahoo/terms/otos/previousversion-2025-06-09/index.html). The Yahoo API terms also prohibit automated means other than the Yahoo APIs — [Yahoo API T&C](https://legal.yahoo.com/us/en/yahoo/terms/product-atos/apitnc/index.html).
- yfinance rate limiting in 2025 (all community reports, nothing official):
  - `YFRateLimitError('Too Many Requests...')` reported 2025-04-29 on v0.2.57, persisting across IP changes — [yfinance issue #2422](https://github.com/ranaroussi/yfinance/issues/2422)
  - "still here, 0.2.59/0.2.58/0.2.57" — [issue #2480](https://github.com/ranaroussi/yfinance/issues/2480)
  - Some users report blocks lasting more than 24h — [discussion #2431](https://github.com/ranaroussi/yfinance/discussions/2431)
  - About 950 tickers fetched before 429s — [Massive vs yfinance comparison (competitor page)](https://massive.com/compare/massive-vs-yfinance)
- Stooq: since about March 2026 it returns an HTML "request API key" page instead of CSV, which breaks pandas-datareader — [pandas-datareader issue #1012](https://github.com/pydata/pandas-datareader/issues/1012). The key comes from a CAPTCHA page — [Qiita write-up](https://qiita.com/katafuchix/items/c74793e5041e1b5e3051). A daily-hits quota exists — [apis.io Stooq Q API](https://apis.io/apis/stooq/stooq-q-api/).
- Tiingo plans and limits as in the table, including "internal use only" and news API history of 3 months (up to 15 yrs for commercial clients) — [Tiingo pricing (fetched)](https://www.tiingo.com/about/pricing).
- Alpha Vantage: free tier 25 requests/day; premium $49.99–$249.99/mo for 75–1,200 req/min; annual plans equal 10× monthly — [Alpha Vantage premium (fetched)](https://www.alphavantage.co/premium/).
- Massive (Polygon):
  - Rebrand: APIs, accounts and integrations unchanged — [Massive announcement tag](https://massive.com/blog/tag/announcement)
  - Rebrand date and unchanged prices — [apicostcalc rebrand article [agg]](https://apicostcalc.com/blog/polygon-massive-rebrand-api-pricing.html)
  - Stocks Advanced $199/mo "Individual use only", Financials & Ratios $29/mo, 20% annual discount; Starter $29/mo with 5 yrs history, 15-min delay, unlimited file downloads — [Massive pricing (fetched / search snippet)](https://massive.com/pricing)
  - Business-plan requirement for displaying data in an app — [Massive KB](https://massive.com/knowledge-base/article/which-plan-do-i-need-to-show-massive-data-in-my-app)
- Alpaca: free = IEX real-time plus 15-min-delayed SIP (`delayed_sip`); historical SIP older than 15 min is free; free plan 200 req/min; Algo Trader Plus $99/mo with real-time SIP, OPRA and 10,000 req/min — [Alpaca market data docs](https://docs.alpaca.markets/docs/about-market-data-api); [Alpaca FAQ](https://docs.alpaca.markets/us/v1.4.2/docs/market-data-faq).
- Databento: $/GB usage-based historical with no subscription fee; Standard $199/mo with 7 yrs OHLCV, 12 mo L0/L1, 1 mo L2/L3; live equities require a subscription — [Databento Jan 2025 pricing blog](https://databento.com/blog/upcoming-changes-to-pricing-plans-in-january-2025); [usage pricing FAQ](https://databento.com/docs/faqs/usage-pricing-and-data-credits.md).
- EODHD prices — [EODHD pricing](https://eodhd.com/pricing?via=ben) (affiliate URL as surfaced; prices vary by landing page) **[agg]**.
- FMP: calls/min and bandwidth per tier — [FMP pricing plans](https://site.financialmodelingprep.com/pricing-plans). Personal-use prices — [FMP pricing-md](https://site.financialmodelingprep.com/api/pricing-md). Conflicting annual figures — [multiples.vc [agg]](https://multiples.vc/compare/fmp-api-alternatives).
- Sharadar: SEP pricing **[agg]** — [FitGap](https://us.fitgap.com/products/022549/nasdaq-data-link). "Licensed only for select use-cases" — [Nasdaq Data Link help](https://help.data.nasdaq.com/article/568-how-much-does-nasdaq-data-link-data-cost-how-do-i-find-pricing). Professional users must buy direct — [QuantRocket Sharadar](https://quantrocket.com/pricing/data/sharadar).
- Norgate: prices and history start dates — [Norgate stock market packages](https://norgatedata.com/stockmarketpackages.php). Delisted only in Platinum/Diamond — [Norgate data content tables](https://norgatedata.com/data-content-tables.php). Conflicting aggregator prices — [apis.io Norgate [agg]](https://apis.io/plans/norgate-data/norgate-data-plans-pricing/).
- IEX Cloud migration guide (confirms the shutdown context) — [Massive blog](https://www.massive.com/blog/iex-cloud-migration-guide).

Fundamentals / filings (SEC EDGAR)
- data.sec.gov APIs (fetched):
  - Endpoints: Submissions (`/submissions/CIK##########.json`), Company Concept, Company Facts (`/api/xbrl/companyfacts/CIK##########.json`), Frames (`/api/xbrl/frames/us-gaap/{concept}/USD/CY2019Q1I.json`)
  - No authentication or API keys; no CORS
  - Updated in real time; processing delay typically <1 s for submissions and <1 min for XBRL
  - Bulk `companyfacts.zip` and `submissions.zip` republished nightly about 3:00 a.m. ET
  - XBRL APIs cover 10-Q, 10-K, 8-K, 20-F, 40-F, 6-K, and only non-custom taxonomies (us-gaap, ifrs-full, dei, srt)
  - XBRL first required in 2009
  - Frames return "one fact per reporting entity that is last filed that most closely fits the calendrical period," aligned to calendar periods (365±30 / 91±30 days)
  - Source: [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
- Fair access (fetched):
  - "Current max request rate: 10 requests/second"
  - Declare a User-Agent such as "Sample Company Name AdminContact@<sample company domain>.com"
  - The SEC may limit rates
  - Index files cover 1994Q3 to present; daily indexes are built nightly from about 10 p.m. ET
  - EDGAR accepts filings 6 a.m.–10 p.m. ET; submissions after 5:30 p.m. (10 p.m. for Forms 3/4/5) are disseminated next business day
  - Source: [SEC Accessing EDGAR Data](https://www.sec.gov/os/accessing-edgar-data)

Macro
- The FRED API real-time period is set with `realtime_start`/`realtime_end`, which default to today; the earliest allowed start is 1776-07-04 and the latest end 9999-12-31 — [FRED realtime period docs](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html).
- `series/vintagedates` lists the dates a series' values changed — [FRED vintagedates](https://fred.stlouisfed.org/docs/api/fred/series_vintagedates.html). FRED vs ALFRED explanation — [FRED vs ALFRED](https://fred.stlouisfed.org/docs/api/fred/fred_vs_alfred.html); [ALFRED](https://alfred.stlouisfed.org/).
- Python `fredapi` has `get_series_as_of_date` and `get_series_all_releases` — [fredapi GitHub](https://github.com/mortada/fredapi).
- A third-party issue reports confusing results when a real-time window is combined with a vintage-date filter — [Vyntix FredClient issue #4](https://github.com/leaderanalytics/Vyntix.Fred.FredClient/issues/4).

Factor / research data
- Open Source Asset Pricing (Chen–Zimmermann):
  - The paper reproduced 319 characteristics; published in Critical Finance Review 11(2), 2022 — [Fed FEDS page](https://www.federalreserve.gov/econres/feds/open-source-cross-sectional-asset-pricing.htm); [CFR](https://nowpublishers.com/article/Details/CFR-0112)
  - The October 2025 release has data through Dec 2024; some OptionMetrics predictors end Dec 2022
  - The October 2024 patch fixed a lookahead-bias bug in AnnouncementReturn
  - The release details come from search-result snippets of the project's release notes (Google Docs) — [release notes doc](https://docs.google.com/document/d/18b77C1ZfdTVvhOES0Pf45jx6lyeJNJ4l/export?format=pdf)
- JKP Global Factor Data:
  - 153 factors in 93 countries (Jensen, Kelly, Pedersen, JF 2023) — [NBER w28432](https://nber.org/system/files/working_papers/w28432/w28432.pdf)
  - Downloadable at jkpfactors.com; the maintained code is bkelly-lab/jkp-data, with the latest data also on WRDS — [ReplicationCrisis GitHub](https://github.com/bkelly-lab/ReplicationCrisis)
  - Files are zipped CSVs in a public S3 bucket, accessible via R `tidyfinance::download_data_jkp` — [tidyfinance docs](https://rdrr.io/cran/tidyfinance/man/download_data_jkp.html)

News / alternative data
- X API:
  - Pay-per-use with credits bought upfront and no subscriptions — [X docs pricing](https://docs.x.com/x-api/getting-started/pricing)
  - Launched Feb 2026 — [Gigazine](https://gigazine.net/gsc_news/en/20260209-x-api-pay-per-use)
  - Replaced the $200 Basic entry plan — [Open Terms Archive](https://opentermsarchive.org/en/memos/x-replaces-its-dollar200-entry-level-api-plan-with-a-pay-per-use-model/)
  - Legacy Basic ($200/mo) deprecated after June 1, 2026; legacy Pro ($5,000/mo) after Sept 1, 2026 **[agg]** — [bundle.social](https://bundle.social/blog/x-api-pricing-2026-costs-limits)
  - Basic was raised to $200 in Oct 2024 — [TechCrunch 2024-10-30](https://techcrunch.com/2024/10/30/x-makes-its-basic-api-tier-more-costly-launches-annual-subscriptions)
  - Per-read rates and caps conflict across sources (e.g., $0.005/read with a 2M vs 3M monthly cap)

### Inferences
- For a daily-bar research loop, Tiingo Power ($30/mo) or Massive Starter ($29/mo) is the cheapest legitimate keyed API with long history. Alpaca's free historical SIP bars are a strong free alternative for intraday or daily history back to its start date, which was not verified.
- Yahoo/yfinance suits exploration but not a reproducible pipeline: limits are unpublished and the terms prohibit automated collection.
- Stooq's 2026 key requirement removes the most common keyless fallback.
- "Individual use only" / "internal use only" licenses (Tiingo, Massive) allow personal research. They do not allow publishing raw data, sharing it with collaborators, or building public apps.

### Gaps
- Background knowledge, unverified this session; check before use:
  - CRSP via WRDS is available only through institutional (university) subscriptions — [WRDS](https://wrds-www.wharton.upenn.edu/)
  - Compustat requires WRDS or an S&P license
  - SimFin has a free tier with a delayed bulk download and a paid "START/BASIC/PRO" tier — [SimFin](https://www.simfin.com/)
  - Ken French Data Library is free — [Ken French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)
  - Hou-Xue-Zhang q-factors are free at global-q.org — [global-q.org](http://global-q.org/)
  - AQR publishes free factor datasets — [AQR datasets](https://www.aqr.com/Insights/Datasets)
  - GDELT is free — [GDELT](https://www.gdeltproject.org/)
  - Reddit API commercial pricing started in 2023 (about $0.24 per 1,000 calls widely reported)
  - GICS is proprietary to MSCI/S&P and requires a license; EDGAR submissions JSON includes the SIC code
  - SPDR Select Sector ETFs (XLK, XLF, etc.) can proxy sectors
  - EDGAR full-text search covers 2001 onward
  - SEC Financial Statement Data Sets are quarterly and include filing dates
  - The FRED API requires a free key
- Not found:
  - Earnings estimates (I/B/E/S, Zacks, FactSet), transcripts (Seeking Alpha, FMP) and scraping legality
  - Current Massive Developer tier details and flat-files entitlement (official page only partly rendered)
  - Current Sharadar bundle price (behind login)
  - Norgate Silver/Gold prices
  - Exact history depth for yfinance, Stooq, EODHD
  - Official Nasdaq/NYSE non-professional data fees
  - Massive rebrand date (sources conflict)
  - X pay-per-use unit rates (conflicting)

---

## Q2. What are the key data-quality issues (point-in-time, survivorship, identifiers, adjustments, timestamps, revisions)?

### Takeaway
The biggest risks are look-ahead bias and survivorship bias. EDGAR gives exact filing and dissemination times, but its XBRL frames API returns the last-filed (possibly restated) value. ALFRED gives macro vintages. Free price sources generally lack delisted securities and delisting returns, which biases small-cap and value results upward.

### Cited Findings
- **Filing timing:**
  - EDGAR accepts filings 6 a.m.–10 p.m. ET; filings submitted after 5:30 p.m. ET (10 p.m. for Forms 3/4/5) are disseminated the next business day
  - So the "known" date for a backtest should be the dissemination or acceptance time, not the period end
  - Source: [SEC Accessing EDGAR Data](https://www.sec.gov/os/accessing-edgar-data)
- **Restatements in XBRL frames:**
  - Frames return the "last filed" fact that best fits the calendar period
  - A historical frame can therefore reflect later amendments or restatements rather than the first-reported number
  - Facts in a frame can have different start and end dates because fiscal calendars are mapped to calendar quarters
  - Source: [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
- **XBRL coverage limits:** XBRL was mandated from 2009, and the APIs include only standard-taxonomy, entity-wide facts, so custom tags and segment data are excluded — [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces).
- **Macro revisions:** ALFRED / FRED real-time parameters let you retrieve the value as known on a past date, and `vintagedates` lists each revision date — [FRED realtime period](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html); [vintagedates](https://fred.stlouisfed.org/docs/api/fred/series_vintagedates.html).
- **Delisting bias:**
  - Shumway (1997, JF 52:327–340): correct delisting returns are missing for most stocks delisted for negative reasons since 1962, and the omitted returns are large — [RePEc](https://ideas.repec.org/a/bla/jfinan/v52y1997i1p327-40.html)
  - Shumway & Warther (1999, JF 54): for CRSP Nasdaq, using −55% for missing performance-related delisting returns corrects the bias, with implications for the size effect — [RePEc](https://ideas.repec.org/a/bla/jfinan/v54y1999i6p2361-2379.html)
- **Survivorship-free retail data:** Norgate includes delisted stocks only in Platinum/Diamond, with symbols suffixed by last-trade month (e.g., `ALOG-201806`) — [Norgate content tables](https://norgatedata.com/data-content-tables.php).
- **Coded-in lookahead:** even curated academic datasets have had lookahead bugs; OSAP's Oct 2024 patch fixed lookahead bias in AnnouncementReturn — [OSAP release notes doc](https://docs.google.com/document/d/18b77C1ZfdTVvhOES0Pf45jx6lyeJNJ4l/export?format=pdf).
- **Feed coverage:** IEX-only feeds cover about 2–3% of trades, so last-trade or quote values can be stale or unrepresentative compared with SIP — [Alpaca docs](https://docs.alpaca.markets/docs/about-market-data-api).
- **Identifiers:** EDGAR Submissions JSON carries current and former names, exchanges and tickers keyed by CIK, which helps map tickers over time — [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces).

### Inferences
- A defensible free PIT fundamentals pipeline:
  1. Use `companyfacts` (each fact includes `filed` date and accession number, per background knowledge) rather than `frames`.
  2. Take the first-filed value per (concept, period).
  3. Lag availability to the next trading day after dissemination.
- Adjusted-close series from Yahoo-type sources are recomputed backwards whenever new dividends or splits occur, so stored snapshots are not reproducible. Keep unadjusted prices plus a separate corporate-actions table (inference from general practice).
- Using a current S&P 500 constituent list for historical tests creates survivorship bias. Historical membership data comes from Norgate (included in its index constituent history per background knowledge) or from reconstruction.

### Gaps
- Background knowledge, unverified this session:
  - Shumway's 1997 headline estimate of about −30% for NYSE/AMEX performance delistings (the search could not confirm the number)
  - `companyfacts` JSON fields (`filed`, `accn`, `fy`, `fp`, `frame`)
  - CUSIP licensing (CUSIP Global Services; restricted) vs OpenFIGI (free, Bloomberg) vs PERMNO (CRSP-only)
  - Time-zone conventions: EDGAR uses ET; vendor timestamps are often UTC or ET
  - Dividend adjustment methods (multiplicative ratio vs subtractive)
- No source fetched on stale prices for illiquid securities or on vendor-specific missing-bar handling.

---

## Q3. What can a zero-subscription setup credibly establish, and what can it not?

### Takeaway
At zero cost you can rigorously study macro signals with true vintages, analyze filings-based fundamentals with exact availability timestamps from 2009 onward, test factor premia using published academic portfolios, and backtest on large or liquid current stocks and ETFs. You cannot run a survivorship-free stock-level cross-section, get vendor-grade PIT fundamentals before 2009, or use analyst estimates, transcripts or reliable intraday consolidated quotes.

### Cited Findings
- **Can (free, verified sources):**
  - SEC EDGAR APIs: no key, near-real-time, nightly bulk zips, 10 req/s fair access, so systematic fundamentals and filings datasets from 2009-era XBRL onward are feasible — [SEC APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces); [SEC access](https://www.sec.gov/os/accessing-edgar-data)
  - Macro with first-release vs revised vintages via ALFRED — [FRED realtime docs](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html)
  - Factor returns and characteristics: OSAP (data through Dec 2024, Oct 2025 release) and JKP (153 factors, 93 countries) are free downloads — [OSAP](https://www.federalreserve.gov/econres/feds/open-source-cross-sectional-asset-pricing.htm); [JKP NBER](https://nber.org/system/files/working_papers/w28432/w28432.pdf)
  - Historical consolidated (SIP) bars free via Alpaca for data older than 15 min — [Alpaca docs](https://docs.alpaca.markets/docs/about-market-data-api)
  - Tiingo free: 30+ yrs EOD but only 500 symbols/month and 1,000 req/day — [Tiingo pricing](https://www.tiingo.com/about/pricing)
- **Cannot / weak:**
  - Delisted securities are only in paid tiers (Norgate Platinum+) — [Norgate](https://norgatedata.com/data-content-tables.php)
  - Missing delisting returns bias results — [Shumway 1997](https://ideas.repec.org/a/bla/jfinan/v52y1997i1p327-40.html)
  - Free keyed APIs are too throttled for universe-scale pulls (Alpha Vantage 25/day; Tiingo 500 symbols/mo) — [Alpha Vantage](https://www.alphavantage.co/premium/); [Tiingo](https://www.tiingo.com/about/pricing)
  - Yahoo is ToS-restricted and rate-limited — [Yahoo ToS](https://legal.yahoo.com/us/en/frontier/terms/otos/index.html); [yfinance #2422](https://github.com/ranaroussi/yfinance/issues/2422)
  - Stooq now requires a CAPTCHA key — [pandas-datareader #1012](https://github.com/pydata/pandas-datareader/issues/1012)
  - Free real-time data is IEX-only (about 2–3% of volume) — [Alpaca](https://docs.alpaca.markets/docs/about-market-data-api)
  - Social data is no longer free at scale: X moved to pay-per-use in 2026 — [X docs](https://docs.x.com/x-api/getting-started/pricing)

### Inferences
- Results from free stock-level cross-sectional backtests should be framed as "upper bounds / biased toward survivors" unless restricted to large-cap universes with low delisting rates. A better framing is to replicate using the academic factor portfolios (OSAP/JKP, which are CRSP/Compustat-based) rather than building them from free prices.
- Free setups can credibly test timing and allocation strategies on ETFs and indices plus macro signals, where survivorship and PIT issues are smaller.
- Earnings-surprise or estimate-revision research is effectively unavailable at zero cost. EDGAR 8-K Item 2.02 filing times can proxy announcement dates (Item mapping is background knowledge).

### Gaps
- Whether OSAP/JKP signal files can be legally combined with self-sourced prices for personal research (license terms not fetched).
- Free sources of historical index membership (none verified).
- Legality of scraping company IR sites and transcripts (not researched).

---

## Q4. What are the cheapest credible paid upgrade paths and their monthly cost?

### Takeaway
Ranked by marginal value per dollar:
1. Better daily prices via a keyed API: about $20–$30/mo.
2. Survivorship-free US equities including delisted stocks and index history: Norgate Platinum, about $52.50/mo on an annual plan.
3. Vendor fundamentals with PIT dimensions (Sharadar, price not confirmed) or broad APIs: FMP/EODHD about $22–$69/mo.
4. Real-time SIP via Alpaca at $99/mo, or tick history via Databento ($/GB usage or $199/mo).

CRSP/Compustat stay out of reach outside academia.

### Cited Findings
- Tiingo Power: $30/mo or $300/yr; 100k req/day; fundamentals 15+ yrs; internal personal use — [Tiingo](https://www.tiingo.com/about/pricing).
- Massive Starter: $29/mo with 5 yrs history and 15-min delay — [Massive pricing](https://massive.com/pricing). Developer about $79/mo **[agg]** — [apicostcalc](https://apicostcalc.com/blog/polygon-massive-rebrand-api-pricing.html). Advanced $199/mo; Financials & Ratios $29/mo — [Massive pricing](https://massive.com/pricing).
- EODHD All-World EOD: $19.99/mo; Fundamentals $59.99/mo **[agg]** — [EODHD pricing](https://eodhd.com/pricing?via=ben).
- FMP: Starter/Premium/Ultimate $29/$69/$139 monthly (personal), or about $22/$59/$149 annual-billed per third parties; conflicting — [FMP pricing-md](https://site.financialmodelingprep.com/api/pricing-md); [multiples.vc](https://multiples.vc/compare/fmp-api-alternatives).
- Norgate: Platinum $630/12 mo (≈$52.50/mo) from 1990, including delisted; Diamond $787.50/12 mo (≈$65.60/mo) from 1950 — [Norgate packages](https://norgatedata.com/stockmarketpackages.php).
- Sharadar SEP personal: $39/mo or $299–$399/yr **[agg, undated]**; the bundle is behind login — [FitGap](https://us.fitgap.com/products/022549/nasdaq-data-link); [Nasdaq help](https://help.data.nasdaq.com/article/568-how-much-does-nasdaq-data-link-data-cost-how-do-i-find-pricing).
- Alpha Vantage: $49.99/mo minimum premium — [Alpha Vantage](https://www.alphavantage.co/premium/).
- Alpaca Algo Trader Plus: $99/mo — [Alpaca docs](https://docs.alpaca.markets/docs/about-market-data-api).
- Databento Standard: $199/mo (Jan 2025 terms), or usage-based $/GB historical with no subscription — [Databento blog](https://databento.com/blog/upcoming-changes-to-pricing-plans-in-january-2025).

### Inferences
- **Lowest-cost credible "research-grade" stack:** EDGAR + FRED/ALFRED + OSAP/JKP (free), plus Norgate Platinum (about $52.50/mo annualized). That totals roughly $50–$55/mo, and adds a survivorship-free price and constituent universe since 1990.
- **Alternative path:** Sharadar (prices plus SF1 fundamentals in one licensed bundle) if its personal-tier price is confirmed. This is the main path to vendor PIT fundamentals for an individual.
- **Optional extra:** adding Tiingo Power ($30) or Massive Starter ($29) gives API convenience. Total stays around $80–$85/mo.
- Estimates and transcripts (I/B/E/S, FactSet, Zacks) are likely enterprise-priced with no individual tier verified, so they belong in the "not feasible" bucket unless WRDS access is available.

### Gaps
- Exact current Sharadar bundle price and PIT field definitions (login-gated; not verified).
- Whether Norgate requires annual commitment for the quoted rates, and Silver/Gold prices.
- Official Massive Developer price and features, and flat-file inclusion.
- Personal-tier prices for estimates and transcripts vendors (FactSet, Zacks, I/B/E/S, Seeking Alpha API): none found.
- Non-professional exchange fees for real-time Nasdaq/NYSE data: not researched.
