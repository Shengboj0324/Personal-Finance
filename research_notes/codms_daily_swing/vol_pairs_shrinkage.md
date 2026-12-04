# Next-day volatility, cointegration, and covariance shrinkage

These three pieces sit beside the locked CODMS benchmark. They do not edit `PRIMARY`. The tradable book is `TOOLS` in `algorithms/codms/tools_spec.py`. It is long-only and unlevered. A dollar-neutral spread is computed and then set aside, because this account cannot short.

The constants below were taken from the cited papers and from the benchmark's existing risk limits. They were not chosen by looking at this book's backtest. Ablations that turn one tool off are reports. A better ablation does not become the shipped book.

## What each tool is, and what a trading desk would recognize

**Next-day variance.** Garman and Klass (1980, Journal of Business) estimate one session's variance from that session's open, high, low, and close:

```
σ² = 0.5 (ln H/L)² − (2 ln 2 − 1) (ln C/O)²
```

Corsi (2009, Journal of Financial Econometrics) forecasts the next session with a heterogeneous autoregression on the daily value, the 5-session average, and the 21-session average. The regression at the close of t is fit only on pairs whose target session is t or earlier, then applied to the averages known at t. A non-positive forecast is discarded and the book falls back to SPY's trailing 63-session close-to-close volatility, which is the benchmark's scaler. The forecast only reduces exposure: budget = min(1, 0.16 / σ̂).

A futures desk would build the same HAR on 5-minute realized variance. This account has daily bars, so the range estimator is the realized-variance proxy it can actually compute. Cederburg, O'Doherty, Wang, and Yan (2020) is still the reason this is a size limit and not an alpha claim: real-time volatility targeting was not robust across their 103 portfolios.

**Covariance shrinkage.** Ledoit and Wolf (2004, Journal of Multivariate Analysis) replace the sample covariance with a convex combination of that matrix and `(trace / N) I`. The intensity is the closed form in that paper, in the scaling used by scikit-learn's `ledoit_wolf` (the sample covariance divides by the number of sessions, not by n−1). On the names that pass the benchmark's trend and positive 12-1 gates, the book holds the long-only global minimum-variance portfolio of the shrunk matrix. Ten names have 1,024 subsets, so the long-only solution is enumerated rather than approximated. Each name is then capped at 50% of the account and the equity budget scales the whole sleeve. DeMiguel, Garlappi, and Uppal (2009) found that 1/N usually beats optimized weights out of sample. That is why the equal-weight ablation exists. With a handful of ETFs, shrinkage is there to keep the matrix well-conditioned. It is not a 500-stock risk model.

**Cointegration.** Engle and Granger (1987) test a sector ETF against SPY. The hedge ratio is an ordinary regression of log prices over the previous 252 sessions, not including today. Today's residual is scored with that fit. The augmented Dickey-Fuller regression on the residual has one fixed lag and no intercept. The 5% gate is MacKinnon's 2010 response surface for two series and a constant:

```
−3.33613 − 6.1101/T − 6.823/T²
```

A sector is refused only when the hedge ratio is between 0.25 and 4, the residual passes that gate, and today's z-score is at least +2. A cheap sector is not forced into the book. The minimum-variance step is free to ignore it. Nine sector tests at 5% will sometimes veto a name that is not truly cointegrated. The gate was not tightened after the fact to hide those vetoes.

Gatev, Goetzmann, and Rouwenhorst (2006) is the pairs method. Do and Faff (2010, 2012) is the experience: the gross spread shrank, and costs took what remained. Sector ETFs against SPY are a hard place to find a stationary spread. The veto should be quiet on most days.

The dollar-neutral diagnostic trades at most one spread, gross exposure one, hedged with the formation beta. It enters at |z| = 2, exits when the z-score comes back through 0.5, and pays 2 basis points a side plus 50 basis points a year on the short notional. SPY and the sector SPDRs are easy to borrow; 50 basis points is a retail-realistic fee for that, not a hard-to-borrow stock. The diagnostic needs a short sale and margin. It is not a candidate for this account, whatever number it prints.

## Shared rules that did not change

Eligibility still requires a close above the 200-session average and a positive 12-1 return. Fills are still the next open. The overnight gap still belongs to the old weights. Costs are still 2 basis points a side. Cash is still BIL, or the lagged 3-month bill before BIL exists. A one-way turnover below 0.10 is not traded, unless a held name has lost its gate. That 0.10 is the benchmark's existing no-trade band, applied to the weight vector.

## How this book is allowed to beat the benchmark

The comparison uses only sessions both books actually trade. `TOOLS` clears CODMS when, on that overlap, its maximum drawdown is shallower or equal, its ending wealth is higher, and its Sharpe is no more than 0.20 below its own equity-weight-matched SPY/cash blend. A higher Sharpe from the short-sale diagnostic does not count. A higher Sharpe from an ablation does not change `TOOLS`.

## Results

Rules above were committed before this run. Nothing in `TOOLS` was changed after the numbers came back. Prices are the same Yahoo panel as the benchmark, 22 December 1998 through 4 December 2026. The tools book starts on 24 January 2000 because the HAR regression needs a year of daily ranges on top of the 12-1 window. The horse race uses the 6,758 sessions both books trade. Highs and lows are a second pull of the same Yahoo chart, adjusted by that pull's close factor, and forced to contain the benchmark open and close. Cache files stay local.

HAR produced a positive next-day variance forecast on 99.96% of decision sessions. The cointegration veto fired on 64 name-sessions out of 6,759. The short-spread diagnostic was gross-invested only 7.7% of the time.

| Book | CAGR | Volatility | Sharpe | Max drawdown | Ending wealth | Equity weight | Turnover / year |
|---|---:|---:|---:|---:|---:|---:|---:|
| TOOLS | 3.1% | 9.8% | 0.17 | −27.1% | 2.28× | 77.5% | 17.0 |
| No HAR, trailing vol | 3.5% | 9.6% | 0.21 | −27.3% | 2.50× | 75.4% | 15.4 |
| No shrinkage, equal weight | 4.5% | 12.3% | 0.27 | −32.2% | 3.26× | 85.8% | 17.7 |
| No cointegration veto | 3.2% | 9.8% | 0.18 | −26.8% | 2.30× | 77.5% | 16.4 |
| CODMS, same sessions | 5.7% | 14.7% | 0.32 | −35.9% | 4.43× | 82% | 9.6 |
| TOOLS matched SPY/cash | 7.0% | 14.9% | 0.40 | −45.0% | 6.16× | 77.5% | — |

`TOOLS` does **not** clear the benchmark. The drawdown is shallower (−27.1% versus −35.9%). Ending wealth is lower (2.28× versus 4.43×). The Sharpe gap versus its own matched blend is 0.23, outside the 0.20 tolerance. A block bootstrap of the Sharpe difference versus CODMS, 21-session blocks, runs from about −0.39 to +0.08. The IID standard error of the 0.17 Sharpe is 0.19. The probabilistic Sharpe against zero is 0.81. Cost drag is about 0.68% a year, against about 0.39% for CODMS, because turnover is 17 turns a year rather than 10.

The ablations say which piece did it. Removing shrinkage and using equal weight raises wealth from 2.28× to 3.26× and the Sharpe from 0.17 to 0.27, and it is still behind CODMS. That is the DeMiguel, Garlappi, and Uppal result on this universe: the optimized weights gave up the equity premium inside the same eligible set. Removing HAR, and sizing with the benchmark's 63-session volatility instead, raises wealth only to 2.50×. The forecast was on almost every day and it did not improve the book. Removing the veto changes wealth from 2.28× to 2.30×. Sixty-four vetoes are not an edge.

The dollar-neutral diagnostic compounds at 1.9% with a Sharpe of 0.03, a worst loss of −11.7%, and ending wealth of 1.67×, after 2 basis points a side and 50 basis points of borrow. Its probability of a positive true Sharpe is 0.56. It was in a spread only 7.7% of sessions. Sector-versus-SPY cointegration, traded with a short leg this account does not have, does not survive costs here. That matches Do and Faff, and it is why the diagnostic is not promoted.

On the stress windows the tools book loses less than SPY in the long bears (dot-com −18% versus −33%, the financial crisis −23% versus −46%) and also loses 2022 (−11%), a year the momentum benchmark made +13%. In 2026 through 4 December it made +13% against the benchmark's +22%, while staying about 99% invested. Lower variance was purchased by missing the rebounds and the sector winners.

The competitive conclusion is the pre-registered one. CODMS remains the benchmark. Adding a next-day variance forecast, a shrunk minimum-variance weight, and a cointegration veto made a smoother path and a poorer account. The code that implements the three estimators is tested against the published formulas. The data do not support replacing the simpler book with them.
