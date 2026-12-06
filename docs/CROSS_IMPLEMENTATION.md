# Cross-implementation review (2026-12-05)

Two other agents built the same kind of backtest from the same brief:

- **Codex**, branch `codex/frozen-etf-yardstick` (code `c40189b`): an independent implementation of *our* specification (PRIMARY, matched blend, C1–C3).
- **Cursor "CODMS"**, branch `cursor/codms-daily-swing-42ed`, `algorithms/codms/`: a *different* rule (top-2 dual momentum, 10-session minimum hold, 2% momentum buffer, SPY volatility scaling to 16% with a 0.10 band).

Neither branch was modified. Both were read from a throwaway worktree, and their code was run on our frozen cache (data hash `1a5a4b1a9145c9bf`, last session 2026-12-03), so that code and data differences could be separated.

## Summary

- **PRIMARY agrees exactly.** On the same data, Codex's daily PRIMARY returns equal ours to within 8e-8 on every one of the 6,777 sessions. The published gap (CAGR 5.23% vs 5.21%) comes from Codex's extra session, 2026-12-04, and from a different CAGR annualisation convention. Neither implementation is wrong.
- **C2 (long-only pairs) had three bugs on our side.** They are fixed here, with regression tests. Our C2 moves from CAGR 2.29% / excess Sharpe 0.090 to 3.24% / 0.172. The rest of the gap to Codex (3.48% / 0.192) comes from the order in which simultaneous entries are taken. The specification does not set that order, so we keep ours (most significant pair first). C2 still fails its pre-registered target.
- **C1 and C3 differ only through conventions.** C1's gap is its start date (when the HAR model is first fitted). C3's gap is the date of its monthly re-optimisation, plus solver tolerance. Neither is material.
- **CODMS was ported exactly.** Our decisions match CODMS's own engine on every session. Its accounting can be reproduced to 4e-16. Through our engine, which lets weights drift and trades only when the target changes, CODMS earns 5.68% CAGR, excess Sharpe 0.320 and max drawdown −36.2%. Its own accounting reports 5.75% / 0.325 / −35.9% on the same data and decisions. The resetting accounting overstates CAGR by 0.08 pp and Sharpe by 0.005, and understates drawdown by 0.4 pp. CODMS meets our pre-registered target against its matched blend either way. It is reported as an external comparison and cannot replace PRIMARY.

## 1. Codex versus ours

Columns: Codex's published report (Yahoo data refetched through 2026-12-04); Codex's code run on our frozen cache (through 2026-12-03); our committed results before this review; our results after the C2 fix. Each cell is CAGR / excess Sharpe / max drawdown.

| Series | Codex published | Codex code, our data | Ours before | Ours after | Cause of the difference | Which is right |
|---|---|---|---|---|---|---|
| PRIMARY | 5.23% / 0.2995 / −37.82% | 5.20% / 0.2973 / −37.82% | 5.21% / 0.2973 / −37.82% | unchanged | One extra session, plus the CAGR convention (a, b). Daily returns are identical on the same data (max \|diff\| 8e-8). | Both |
| PRIMARY matched blend | 7.34% / 0.3968 / −49.50% | 7.39% / 0.3998 / −49.50% | 7.40% / 0.3998 / −49.50% | unchanged | (a), (b), plus the definition of average equity weight (c): 0.86342 vs 0.86347. | Both |
| SPY buy and hold | 8.04% / 0.3997 / −55.19% | 8.10% / 0.4027 / −55.19% | 8.12% / 0.4027 / −55.19% | unchanged | (a), (b). Daily returns identical (4e-8). | Both |
| Cash | 1.90% | identical series | 1.90% | unchanged | Same construction: lagged DTB3 at days/360 through 2007-05-30, BIL afterwards. | Both |
| C1 HAR overlay | 6.38% / 0.4399 / −18.41% | 6.36% / 0.4379 / −18.41% | 6.29% / 0.4313 / −18.68% | unchanged | Start date (d). On their common dates the two agree to 0.02 pp (6.37% vs 6.39%; Sharpe 0.438 vs 0.439). | Both; convention |
| C2 pairs | 3.48% / 0.1925 / −37.19% | 3.48% / 0.1919 / −37.19% | **2.29% / 0.0898 / −37.19%** | **3.24% / 0.1719 / −37.19%** | Three bugs on our side, now fixed, plus entry order (Section 2). | **Codex** on the bugs; both on the order |
| C3 shrinkage | 3.81% / 0.2071 / −38.34% | 3.77% / 0.2045 / −38.34% | 3.78% / 0.2043 / −38.30% | unchanged | Re-optimisation date and solver tolerance (e). | Both; convention |

Conventions behind the small differences:

- **(a) End date.** Codex's run includes 2026-12-04. PRIMARY held XLE, XLU and XLV that day and gained 0.90%; SPY lost 1.50%. Codex's code on our live cache through 2026-12-04 reproduces its published figures to the reported precision: PRIMARY 5.233% / 0.2995, C2 3.483%, SPY 8.037%.
- **(b) Annualisation.** Codex divides calendar days since the close before the first fill by 365.25 (26.95 years). We divide sessions by 252 (6,777 / 252 = 26.89 years). On identical returns this alone moves PRIMARY's CAGR from 5.21% to 5.20%. Sharpe and drawdown are unaffected.
- **(c) Equity weight.** Codex averages the start-of-day and post-trade equity weights. We use the closing weight. The matched blend's target weight differs in the fifth decimal.
- **(d) C1 first fit.** Codex fits the HAR model once 756 *usable training rows* exist, so its first return is 2001-02-05. We fit once 756 *sessions of data* exist, so ours is 2001-01-03. Refit dates are anchored differently, so coefficients differ slightly. Three decision days fall on the other side of a 0.1 rounding step: 2001-10-10, 2008-03-12 and 2014-04-16. "`HAR_MIN_TRAIN` = 756 minimum training days" can be read either way. This is not a bug.
- **(e) C3 re-optimisation.** The Ledoit-Wolf covariances are identical (max \|diff\| 3e-20). Codex re-solves at each month's *last* close. We re-solve at its *first* close. Codex also scales the covariance before SLSQP. Our solver ends up to 0.13% above the true minimum variance (400 random cases), which is numerical tolerance. The C3 CAGR difference on the same data is 0.004 pp.

The two engines agree on fills, costs and cash. Both decide at the close, fill at the next open, split cash accrual geometrically across the overnight and intraday segments, and charge 2 bp per side on ETF trades. Codex solves for the fee as a fixed point, (1 − fee) × target; we charge `cost × |Δw|` after the trade. The difference is far below 1e-6 a day: PRIMARY's daily returns match to 8e-8.

## 2. C2: root cause and fix

All replicas below are exact. Our replica reproduces our committed C2 targets on every day, and the Codex replica reproduces Codex's targets on every day. Each row switches one difference.

| Variant (our data, our engine) | CAGR | Excess Sharpe | Avg equity | One-way turnover / yr |
|---|---|---|---|---|
| Ours before the fix | 2.29% | 0.090 | 0.329 | 2.60 |
| Fix 1 only: no forced exit at the window's last close | 3.29% | 0.176 | 0.336 | 2.57 |
| Fix 2 only: new signals cannot displace open positions | 2.26% | 0.087 | 0.328 | 2.39 |
| Fix 3 only: a cap-blocked entry does not use a slot | 2.32% | 0.093 | 0.330 | 2.63 |
| **All three fixes (ours now)** | **3.24%** | **0.172** | **0.337** | **2.38** |
| Plus Codex's entry order (= Codex) | 3.48% | 0.192 | 0.338 | 2.37 |

The confirmed bugs, in `src/yardstick/candidates/pairs.py`:

1. **Off-by-one at window end.** Each window's last decision was forced to zero. A window therefore held positions for 62 of its 63 sessions, and the boundary session was always in cash. A position re-selected by the next formation was sold, then bought back the next day at a cost, missing that day's overnight gap. The fix holds positions through the window's last close; the next formation close decides afresh. The boundary sessions account for 0.20 log points over 27 years, and the missed re-entry gaps and costs for another 0.06. That is the whole 1.0 pp. It is concentrated in a few large days (2009-04-01 +3.6%, 2020-04-06 +2.7%, 2015-10-02 +2.7%), so read it as a correctness fix, not evidence of skill.
2. **New entries displaced open positions.** Pairs were scanned in p-value order, and entries were checked before open positions were counted. A newly signalling, more significant pair could therefore close an open position whose z-score had not reached 0. That contradicts "exit at z = 0". The fix keeps open positions first and adds new entries only into free slots.
3. **Cap-blocked positions used a slot.** A third or fourth position on the same ETF counted as open but added no weight, because of the 50% cap. It could block a real entry in another ETF. The fix skips an entry that would breach the cap.

Regression tests: `tests/test_pairs_regression.py`. The first three tests fail on the old code and pass on the new. The fourth checks that the exit at z = 0 still works.

**Remaining difference: entry order.** When more candidate pairs signal than there are free slots, we take them in ascending p-value order; Codex takes them in alphabetical pair order (`itertools.combinations` over the universe). This affects 86 decision days and is worth 0.24 pp of CAGR. The specification does not say which order to use. We keep the significance order, which is now written in the module docstring, because alphabetical order systematically favours SPY and XLB pairs for no economic reason.

**C2's verdict is unchanged.** It still fails its pre-registered target against its matched blend: drawdown gap −15.7%, Sharpe gap −0.22 (it was −0.30 before the fix). In the bootstrap, 1% of resamples show a shallower drawdown.

## 3. CODMS

`src/yardstick/candidates/codms.py` ports the rule. Our decisions equal those of CODMS's `algorithms/codms/engine.run` on all 6,777 sessions, using the same adjusted prices and our cash series. Our `reset_to_target_returns` equals CODMS's `_account` to 4e-16. The port is reported in `results/` as an external comparison. It is logged as an exploratory trial and is not a candidate. Tests are in `tests/test_codms_port.py`.

CAGR / excess Sharpe / max drawdown, sessions 1999-12-23 to 2026-12-03 unless stated:

| Version | CAGR | Excess Sharpe | Max drawdown | Step effect on CAGR |
|---|---|---|---|---|
| CODMS published (its Yahoo data through 2026-12-04, DGS3MO cash) | 5.76% | 0.3265 | −35.93% | |
| CODMS code on our data and cash | 5.75% | 0.3252 | −35.87% | data, cash and end date: −0.01 pp |
| Same accounting, cash leg not charged | 5.83% | 0.3299 | −35.51% | cash-leg double charge: −0.07 pp |
| Our engine, reset to target at every open, *charged* | 5.81% | 0.3290 | −35.50% | cost of the resets and cash-split convention: −0.01 pp |
| **Our engine, weights drift, trade only when the target changes** | **5.68%** | **0.3198** | **−36.24%** | drift instead of a daily constant mix: −0.14 pp |
| Its matched blend (ours: SPY/cash, monthly rebalanced, 82.2% equity) | 7.18% | 0.3989 | −47.65% | |
| PRIMARY, for reference | 5.21% | 0.2973 | −37.82% | |

How CODMS's accounting differs from its own rule:

- **It resets the book every session for free.** The book carried overnight is the previous *target*, not the drifted holdings, and costs are charged only when the target changes. The rule itself says to trade "only when the holding set changes, the risk gate fails, or the volatility budget moves by a pre-set band", so a real account would drift between those trades. The bottom bold row is that real account. The free daily reset is worth +0.14 pp of CAGR and +0.009 Sharpe, and it hides 0.7 pp of drawdown. Paying for the resets would cost only 0.01–0.02 pp a year. The gain comes from the implied daily rebalancing, not from skipped costs.
- **It charges the cash leg.** Cost is 2 × one-way turnover × 2 bp, with the cash line counted in the turnover. Moving from 100% cash to 50% SPY is charged 2 bp of NAV instead of 1 bp. This partly offsets the first effect: −0.07 pp.
- **Net effect.** CODMS's accounting overstates the drifting book by 0.08 pp of CAGR and 0.005 Sharpe, and understates its drawdown by 0.4 pp. Its reported turnover (9.64 a year) counts the cash leg; ours (7.92) does not.
- **Different blend.** CODMS's matched blend is rebalanced daily at the full-sample weight, so its Sharpe equals SPY's (0.401). Ours is rebalanced monthly (0.399). The verdict is the same either way.

Verdict under our pre-registered test: CODMS meets it. Drawdown gap +11.4 pp, Sharpe gap −0.079; in the bootstrap, 54% of resamples show a shallower drawdown and 78% a Sharpe gap above −0.20. Next to PRIMARY, it has a slightly higher Sharpe and a shallower drawdown. This is a comparison seen after the results. It cannot replace PRIMARY. It is one more rule evaluated on these data, so it carries the usual multiple-testing caveat.

## How to reproduce

The scratch scripts used for this review ran each branch's code on `data/cache`. They are not committed, because they import the other branches. The checks that matter are now in the repository:

- `tests/test_pairs_regression.py`: the three C2 bugs.
- `tests/test_codms_port.py`: the CODMS rule card, selection logic, causality, caps and accounting conventions.
- `yardstick run` writes the CODMS block to `results/summary.json` under `external.CODMS` and to `results/report.md`.
