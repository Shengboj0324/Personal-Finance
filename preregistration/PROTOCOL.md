# Frozen ETF yardstick — version 1

This protocol and settings are committed before the first real-data evaluation.
PRIMARY never changes in response to results. Ablations cannot replace it. All
candidate settings and the operational conventions below are fixed in advance.
This is a fractional-share, $1,000 research account, not a trading recommendation.
No wealth-maximisation objective or parameter search is permitted.

## Data and dates

Download unadjusted daily Yahoo Finance OHLC and Adj Close from 1998-01-01,
and FRED DTB3. Multiply all OHLC by that day's Adj Close / Close. Use SPY's
observed sessions; reject missing observations after each ETF's inception,
invalid OHLC, duplicate dates, and missing required cash returns. Use the latest
NYSE session whose scheduled close has passed in UTC at invocation; do not
include a partial session or silently substitute stale end dates. Store raw data,
retrieval times, hashes and package versions locally; do not commit raw data.
DTB3 is forward-filled on SPY sessions, then lagged one SPY session. Through
2007-05-30 inclusive, cash earns lagged DTB3 / 100 times elapsed calendar days /360.
Later it earns BIL adjusted close / preceding adjusted close - 1. Divide daily
cash growth into two identical square-root growth factors. No yield conversion
beyond the specified discount-rate formula. Revised historical data are not
point-in-time vintages; record this limitation.

PRIMARY begins at the close of the first session for which all ten names have
253 observed closes (t-252 is required), and first earns a portfolio return on
the following session. Same full dates for ablations. C1 starts on the first
PRIMARY-ready close with an available HAR forecast; C2/C3 use PRIMARY dates.
Candidate vs PRIMARY uses the intersection of their realised return dates,
retaining PRIMARY's existing path, not restarting PRIMARY. A candidate's own
blend is constructed on exactly that candidate's dates.

## PRIMARY

At close t require close > SMA(200) and close[t-21]/close[t-252]-1 > 0.
Rank eligible names descending by this momentum; break ties in the fixed
universe order. Keep previously selected names if eligible and rank <= 5.
Fill to three from the highest-ranked remaining names. Each slot is 1/3;
unfilled slots are cash. A held name means a previously selected name, not a
weight rounded to some nominal amount. Start with no holdings.

Signals are close-dated targets, executed at next session open. Only a change
in the complete decided target vector triggers a fill; compare with the prior
decided vector, not drifted holdings. Keep shares unchanged otherwise. Overnight
growth belongs to existing holdings; intraday growth belongs to post-fill
holdings. Costs are 0.0002 of actual gross ETF dollars bought plus sold.
Self-finance fees: solve c = 0.0002 sum(abs((1-c)*target - pretrade_weight));
after paying c of pretrade NAV, allocate remaining NAV at the target. Report
actual traded notionals / pretrade NAV as delta weights. This prevents negative
cash at fully invested targets. No forced liquidation at the sample end.

Long-only, total target <= 1 and each target <= 0.5. These are allocation-time
constraints: passive drift can exceed 50% in a name. This is necessary to obey
the explicit no-rebalancing-unless-target-changes rule. Report maximum realised
name weight and any drift exceedances, never silently rebalance. Cash remains
nonnegative, and leverage is never allowed. Fractional shares are assumed;
whole-share rounding, taxes, broker minimums and additional slippage are absent.

## Comparisons and success

Average realised equity weight is the arithmetic mean of the equally weighted
overnight-start and intraday-start equity exposures. This reflects both return
segments. The matched blend targets that constant fraction in SPY, allows >50%
SPY, and rebalances at the first open in the sample and the first session open
of every month. Its *target* matches average strategy exposure; its realised
average may differ through drift. SPY buy-and-hold buys at the first sample
open with the same fee, then drifts. Cash has no fees. Both are comparison mixes.

PRIMARY succeeds iff its signed maximum drawdown (negative loss) is strictly
greater than the blend's and its excess Sharpe minus the blend's is >= -0.20.
No extra significance threshold is invented. Bootstrap uncertainty is reported
separately. Each candidate is judged by these same two inequalities against
its own blend and separately against PRIMARY on common dates; neither comparison
changes PRIMARY. Ablations have their own matched blends.

CAGR uses actual elapsed calendar years (365.25), including the interval from
the previous close to the last close. Volatility uses daily sample standard
deviation times sqrt(252). Excess Sharpe uses daily strategy minus cash returns,
mean / sample std times sqrt(252); undefined constant-excess Sharpe is null.
Drawdown includes starting NAV as a possible peak; report peak, trough and first
recovery dates. One-way turnover = half gross ETF turnover / elapsed years;
fill days / elapsed years. Cost drag reports summed fee fractions and the CAGR
difference against a parallel zero-fee run of identical decisions. Account NAV
starts at $1,000. Report full samples and 2000–09, 2010–19, 2020–end for context.

Stationary Politis–Romano bootstrap: 2,000 samples, geometric block lengths with
mean 63, uniform starting points, circular wrapping, seed 20261204, paired
indices for both portfolios and cash. Recompute daily-excess Sharpe and signed
max drawdown per resample. Report percentiles 5/25/50/75/95 and shares for Sharpe
gap > -0.20, > 0, and drawdown gap > 0. A zero-volatility bootstrap draw is null
for Sharpe and excluded from its denominator with valid draw count disclosed.

## Ablations

Apply only each named change to PRIMARY: no trend; no absolute momentum;
no hysteresis (hold rank 3); top 5 (hold rank 7, 1/5 slots); faster (100-day SMA,
126-day lookback still skipping 21 days); SPY only (one slot capped at 50%).
All use PRIMARY's start date and the same execution.

## C1: forecast and volatility overlay

Daily variance proxy = max(0, 0.5 log(H/L)^2 - (2log(2)-1)log(C/O)^2)
+ log(O / previous C)^2, on adjusted OHLC. Floor variances at 1e-12 for logs
and scoring. Forecast target is the following session's variance. Naive uses
today's proxy. EWMA uses squared close-to-close log returns, lambda 0.94,
initialised with the first available squared return. HAR features are logs of
the arithmetic 1-, 5-, and 22-session means of variance. Regress log(next
variance) on intercept and these features, with expanding OLS, first fitting
after 756 complete feature/label pairs, refit every 21 sessions. Include only
labels observed through the signal close. Bias correction exp(0.5 * residual
variance), residual variance = SSE/(n-4). Never fit using tomorrow's label.
Score all three on common HAR-available, observed next-day targets: QLIKE =
y/f - log(y/f) - 1, MSE of sqrt(252*f) vs sqrt(252*y), and Mincer–Zarnowitz OLS
of realised daily variance on forecast daily variance with intercept.
Overlay PRIMARY's target by floor(10 * min(1, .15/sqrt(252*HAR forecast)))/10.

## C2: long-only cointegrated pairs

Fixed-order 45 combinations of the ten ETFs. At PRIMARY's first decision and
every 63 sessions thereafter form pairs on 252 log-close observations ending
at the decision close. Engle–Granger: statsmodels coint(A,B), trend='c',
autolag='aic', default Schwert maximum lag. Admit p < .05 without multiplicity
adjustment; compare count with 2.25 expected by chance. OLS A on intercept+B
freezes alpha/beta; spread residual mean and sample std frozen too. Degenerate
spreads rejected. No beta-sign restriction. New window cancels old positions;
new qualifying entries may occur at that close for next-open fill.
At each close z < -2 buys A; z > +2 buys B. Exit A when z >= 0; exit B when
z <= 0. No same-close re-entry for an exited pair. One cheap leg per pair,
25% per position, max four positions and max 50% per name. Resolve simultaneous
entries in fixed pair order; multiple pairs may share a name. Do not resize
existing slots. Pair-level changes with unchanged aggregate target need no trade.

## C3: shrinkage

LedoitWolf(assume_centered=False), scaled-identity target as implemented in
scikit-learn (Ledoit–Wolf 2004). Selected names and total sleeve equal PRIMARY.
Use the latest 252 daily simple-return observations through signal close.
Minimise w'Cov w using SLSQP, nonnegative weights, sum = sleeve, each <= .5,
ftol=1e-12, maxiter=1000. Start equal within the sleeve. Rescale objective by
its mean diagonal for numerical stability. A failed solver aborts evaluation;
no silent fallback. Recompute when selection changes and at the close before
the first trading session of each month, for next-open execution.

Separate covariance diagnostic: all ten names, windows 60 and 252 returns,
nonoverlapping 21-session forward windows from first common 252-return-ready
close, refit every 21 sessions. Sample covariance (ddof=1), shrunk covariance,
and equal weights each use sleeve=1 and cap=.5. Execute at next open using the
same harness, retain costs and gaps, and measure sample std of the next 21
net daily returns times sqrt(252). Reinitialise each forward window in cash
for comparable first-open fills; include only complete forward windows. Report
window-level observations and mean/median realised volatility, plus win shares
against sample covariance and equal weights. This diagnostic does not select
settings or alter C3.

## Integrity

Fingerprint canonical JSON settings plus the exact protocol bytes and PRIMARY
source bytes with SHA-256. CLI verifies the stored digest before every run and
requires a clean committed freeze for real data. Store freeze commit, code
commit, input hashes, data ranges, runtime versions, and UTC run time in results.
Any implementation correction after real evaluation must be disclosed; no
outcome-based retuning. Never commit downloaded data or daily_returns.csv.
