# Evaluation audit

- Branch: `codex/frozen-etf-yardstick`.
- Freeze commit: `d95a2d4e78858679fa6273b0cdaf39df4286e98a`.
- Implementation evaluated: `c40189b8f851d7b4762fd2cd824bf897dfe34ae0`.
- First historical evaluation completed 2026-12-04 UTC on a clean tree.
- No rule, candidate setting, success threshold or fingerprint changed after
  freezing. No implementation corrections or historical reruns were needed.
- 21 unit tests passed. The complete synthetic pipeline also completed: 22
  series, 13 paired bootstrap comparisons, 2,000 resamples per comparison.
- Historical output validation checked the fingerprint, evaluated commit,
  latest completed session, all 22 series' daily observation counts, all 13
  bootstrap configurations and each blend's exact exposure target.
- Raw Yahoo/FRED downloads are local in `.cache/yardstick/`, excluded from Git.
  `daily_returns.csv` is local beside this file, also excluded from Git.
- The 50% cap applies to decided allocations; passive drift is explicitly
  allowed to preserve the no-trade-unless-target-changes requirement. Realised
  exceedances are reported. PRIMARY itself never exceeded 50% in this run.

## Frozen outcome

PRIMARY, 1999-12-23 through 2026-12-04: maximum drawdown −37.8151% versus
−49.5022% for its matched blend; excess Sharpe 0.299496 versus 0.396757.
The Sharpe gap is −0.097261, so the pre-registered point criterion passes.
Bootstrap shares: 74.20% above the −0.20 Sharpe-gap threshold, 24.35% above
zero Sharpe gap, and 58.65% with a shallower drawdown. This is not a robust
statistical guarantee of loss reduction.

C1 passes both its own-blend and common-date PRIMARY criteria. C2 fails its
own-blend criterion but passes the PRIMARY criterion. C3 passes its own-blend
criterion but fails the PRIMARY criterion. None replaces PRIMARY. Ablations
remain descriptive, regardless of their outcomes.

See [report.md](report.md) for the full results and [summary.json](summary.json)
for exact metrics, hashes, package versions and all diagnostic windows.
