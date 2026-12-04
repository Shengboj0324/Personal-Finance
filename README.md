# Frozen ETF research yardstick

A pre-registered trend/momentum baseline and three fixed candidates for a
fractional-share, $1,000, long-only US ETF research account. This evaluates loss
reduction relative to a matched-exposure SPY/cash mix, not wealth maximisation.

The immutable protocol is [preregistration/PROTOCOL.md](preregistration/PROTOCOL.md).
Its SHA-256 covers the protocol, all candidate settings, and PRIMARY's source.
The freeze was committed before any real-data evaluation. Nothing is committed
or merged into `main` by this work.

```bash
python -m pip install -e '.[test]'
yardstick fingerprint
pytest -q
yardstick run --synthetic
yardstick run --refresh
# Reuse the local cache (refreshes automatically when a newer session is due):
yardstick run
```

`python -m yardstick` is equivalent. Run from this repository checkout.
Real runs require the freeze and Python implementation to be committed. The
CLI refuses fingerprint mismatches, incomplete history, stale final sessions,
and optimiser failures. It uses the latest completed NYSE session at invocation,
including early closes. Download access is required for Yahoo Finance and FRED.

Outputs: `reports/yardstick/report.md`, `summary.json`, and `daily_returns.csv`.
Synthetic outputs go to `reports/synthetic/` and are labelled as synthetic.
Raw provider files and their retrieval manifest live in `.cache/yardstick/`.
Raw data and daily return CSVs are ignored by Git. Summary JSON includes data
hashes and provenance, software versions, the rule fingerprint, all bootstrap
statistics, all pair-window counts and all covariance diagnostic windows.

The harness assigns overnight gaps to existing holdings and intraday returns
to next-open holdings, with 2 bp charged on actual ETF purchases and sales.
The frozen protocol defines fee funding, tie breaks, forecast alignment,
formation windows and all evaluation conventions. Target weights respect the
50% name cap; passive drift is permitted and explicitly reported to obey the
no-trade-without-target-change requirement. Blends and SPY buy-and-hold are
comparison mixes exempt from the name cap.

Tests cover time leakage, hand accounting, costs, the cash switch, constraints,
bootstrap reproducibility, matching, covariance shrinkage, and candidate rules.
No tuning or promotion of an ablation occurs after seeing results. Historical
results do not establish that this account should be traded.

The committed historical evaluation is in
[reports/yardstick/report.md](reports/yardstick/report.md), with exact results in
[summary.json](reports/yardstick/summary.json) and the freeze/run chronology in
[EVALUATION.md](reports/yardstick/EVALUATION.md).
