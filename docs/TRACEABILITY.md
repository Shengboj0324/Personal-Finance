# Traceability: dossier technical details → code → tests

Every technical requirement in `reports/Personal quant research feasibility.md` and `PREREGISTRATION.md` is listed here.

- **Implemented** items name the module that implements them and the test that checks them.
- **Partial** and **Not implemented** items give the reason and what would unblock them.
- Hypothesis results are in `results/hypotheses/REPORT.md`, the yardstick run in `results/report.md`, and the paper-trading replay in `paper/replay/REPORT.md`.

## Yardstick specification (PREREGISTRATION.md)

| Requirement | Code | Tests | Status |
|---|---|---|---|
| Signals at close t use prices through t; fills at open t+1; the overnight gap belongs to the old weights | `engine.run_backtest`, `signals.trend_momentum_targets` | `test_yardstick::test_targets_use_only_past_prices`, `test_overnight_gap_belongs_to_old_weights`; `test_crosscheck::test_engine_matches_share_simulator_*` | Implemented |
| Long only, weights sum ≤ 1, no leverage, no name above 50%, remainder in cash | `signals.check_targets` | `test_check_targets_rejects`, `test_targets_respect_constraints` | Implemented |
| 2 bp per side on turnover | `engine` | `test_cost_is_two_bp_per_side` | Implemented |
| Cash: BIL after 2007-05-30, lagged 3-month T-bill before | `data.build_cash_returns` | `test_cash_uses_lagged_tbill_then_bil`; `test_data_crosscheck::test_bil_tracks_tbill_yield` | Implemented |
| Universe SPY + nine original sector SPDRs; `PRIMARY` frozen; ablations cannot replace it | `config.PRIMARY`, `PRIMARY_FINGERPRINT`, `config.ABLATIONS` | `test_primary_is_frozen`, `test_ablation_does_not_share_fingerprint` | Implemented |
| CAGR, volatility, excess Sharpe, max drawdown, equity weight, turnover, block-bootstrap range of the Sharpe gap | `metrics.summarize`, `bootstrap.paired_gap`, `evaluate` | `test_metrics_*`, `test_bootstrap_*`, `test_pinned` | Implemented |
| Matched SPY/cash blend at the same average equity weight; pre-registered drawdown/Sharpe target | `evaluate.matched_blend`, `evaluate.verdict` | `test_matched_blend_matches_equity_weight` | Implemented |

## Section 8 — evaluation standards

| Requirement | Code | Tests | Status |
|---|---|---|---|
| Three-tier chronological split (development / validation / untouched test) | `validation.chronological_split` | `test_chronological_split_is_disjoint_and_ordered` | Implemented |
| Walk-forward evaluation | `validation.walk_forward`; walk-forward HAR and GARCH | `test_walk_forward_never_trains_on_the_future`, `test_har_forecast_uses_only_past`, `test_walk_forward_garch_uses_only_past` | Implemented |
| Purged and embargoed CV; combinatorial purged CV (paths) | `validation.purged_kfold`, `validation.cpcv` | `test_purged_kfold_removes_overlap_and_embargo`, `test_cpcv_paths_cover_every_group_once` | Implemented |
| Overlapping labels: effective sample size and t inflation; Newey-West | `stats.effective_sample_size`, `naive_t_inflation`, `newey_west_tstat` | `test_overlapping_labels`, `test_newey_west_matches_statsmodels` | Implemented |
| Leakage channels: same-bar fill, full-sample normalisation, future data | Engine timing; walk-forward fits only; no-look-ahead perturbation tests | `test_targets_use_only_past_prices`, `test_decisions_do_not_use_future_prices`, HAR/GARCH/pairs past-only tests | Implemented |
| Leakage: fundamentals stamped by availability date; restatements | `edgar.first_reported`, `edgar.available_date`, `edgar.as_of` | `test_first_reported_ignores_later_restatement`, `test_available_date_rules`, `test_as_of_never_uses_unavailable_values` | Implemented (offline; live fetch needs `SEC_USER_AGENT`) |
| Leakage: today's index constituents applied to the past | ETF universe fixed and alive since 1998 | — | Not applicable at ETF level; stock level needs paid survivorship-free data (see below) |
| PBO (CSCV) | `stats.pbo_cscv`; applied in `robustness.panel` and H2 | `test_pbo_noise_is_about_half_on_average`, `test_pbo_real_edge_is_low` | Implemented |
| Minimum backtest length; expected max Sharpe of N trials (0.61 for 20 trials over 10 years; ~45 trials over 5 years → Sharpe ~1) | `stats.min_backtest_length`, `expected_max_sharpe(_noise)` | `test_expected_max_sharpe_dossier_examples` | Implemented |
| Deflated Sharpe, PSR, MinTRL | `stats.deflated_sharpe`, `probabilistic_sharpe`, `min_track_record_length` | `test_psr_*`, `test_dsr_falls_with_more_trials`, `test_min_track_record_length_normal` | Implemented |
| Trial count logged (the most important missing number) | `registry.TrialRegistry` → `research_log/trials.jsonl`; DSR uses `n_trials` | `test_trial_registry_counts_distinct_configs` | Implemented |
| t > 3 hurdle; Harvey-Liu haircuts; Bonferroni, Holm, BH, BY | `stats.haircut_sharpe`, `adjust_pvalues` | `test_haircut_sharpe`, `test_adjust_pvalues_matches_statsmodels` | Implemented |
| White Reality Check, Hansen SPA, Romano-Wolf | `stats.reality_check`, `hansen_spa`, `romano_wolf` (used in H4, H5) | `test_reality_check_and_spa_null_and_alternative`, `test_romano_wolf_finds_only_true_edges` | Implemented |
| Lo (2002) Sharpe SE and autocorrelation-adjusted annualisation; years for power (45/91/105, 26/53/61, 17/35/41); interval [−0.16, 1.16]; IR 0.2 → ~96 years | `stats.sharpe_se_iid`, `sharpe_ci`, `years_for_significance`, `lo_adjusted_sharpe` | `test_years_needed_table`, `test_sharpe_interval_and_information_ratio`, `test_lo_factor_iid_is_sqrt_q` | Implemented |
| Benchmarks: cap-weighted, equal-weighted, T-bills, volatility-matched blend | `evaluate.matched_blend`; H3 volatility-matched blend; H11 VW vs EW | `test_blend_above_cap_is_allowed_for_comparison` | Implemented |
| Attribution: CAPM, FF3+Mom, FF5+Mom with HAC | `french.attribution`; `attribution.run` over PRIMARY, matched blend, C1 (daily, `results/daily_returns.csv`) and the H1/H2 tilts (monthly) → `results/attribution/REPORT.md`; trials logged in family `attribution` | `test_attribution::test_attribute_uses_common_dates_and_rubric_threshold`, `test_render_marks_surviving_alpha`; H1/H2 in the hypothesis run | Implemented. No strategy has alpha t ≥ 2 under FF5+Mom (rubric: absorbed by known factors) |
| Attribution: q-factors (Hou-Xue-Zhang q and q5) | `qfactors` (global-q.org q5 daily and monthly files, vintage 2025, cached in `data/cache/qfactors/`); `french.MODELS["q"]`, `["q5"]`; `attribution.run` | `test_attribution::test_parse_daily_fixture`, `test_parse_monthly_fixture_uses_month_end`, `test_parse_rejects_non_q5_files`, `test_load_reads_cache_without_network`, `test_q_attribution_recovers_alpha_and_loadings`, `test_q_misses_eg_and_q5_finds_it` | Implemented. Sample ends 2025-12-31 (the vintage's last date). No strategy has alpha t ≥ 2 under q or q5 |
| Fills: signal t, fill t+1; at least half the spread; limits must trade through; unfilled orders are missed trades | `paper.PaperBook._fill`, `costs.CostModel` | `test_limit_orders_need_trade_through` | Implemented |
| Costs: spreads (SPY ~0.04 bp; liquid ETFs a few bp); square-root impact (0.5 bp large-cap, ~90 bp microcap examples); turnover rule (100% monthly at 5 bp → 120 bp a year) | `costs` | `test_sqrt_impact_examples`, `test_turnover_rule_of_thumb`, `test_cost_model_stress_and_sides` | Implemented. Per-ETF spreads are labelled assumptions |
| Regulatory fees: SEC §31 $20.60/M from 2026-04-04 ($0 before); FINRA TAF $0.000195/share, $9.79 cap, paused 2026-10-01 to 2026-12-31 | `costs.sec_fee`, `taf_fee` | `test_sec_fee_schedule`, `test_taf_schedule_cap_and_pause` | Implemented. Pre-2024 rates are labelled assumptions |
| Metrics panel: CAGR, excess return, vol, downside deviation, Sortino, max DD and time to recover, Lo-adjusted, probabilistic and deflated Sharpe, beta, factor loadings, turnover, cost drag, concentration, skew, kurtosis | `metrics.summarize`, `metrics.extended_metrics`, `french.attribution` | `test_extended_metrics_panel` | Implemented |
| Win rate alone means nothing (70% win rate, losses 3× wins → loses money) | `metrics.win_rate_expectancy` | `test_win_rate_alone_means_nothing` | Implemented |
| Pre-registration (10 fields) committed before the test | `registry.prereg_template`; `prereg/hypotheses_2026-12.md` (committed before the run) | `test_prereg_template_has_ten_fields` | Implemented |
| Go / inconclusive / falsified rubric (DSR > 0.95, PBO < 0.3, 2× costs, lag, placebo, neighbourhood) | `rubric.judge`, `robustness.panel` | `test_rubric_outcomes` | Implemented |

## Section 9 — economics, taxes, settlement

| Requirement | Code | Tests | Status |
|---|---|---|---|
| Cost share of capital; break-even rule (12 × monthly ÷ capital: $10 → 12%, $30 → 36%, $84 → 100.8%); stacks 62.3% / 242% | `economics` | `test_breakeven_rule`, `test_stacks_and_time_value` | Implemented |
| Value of time; capital for hardware ($150k/$60k/$30k; $250k/$100k/$50k); +28% under 22% tax | `economics` | `test_hardware_table` | Implemented |
| Short-term gains at ordinary rates; $3,000 loss cap and carryforward; wash sales (30 days before/after, basis and holding-period adjustment) | `tax.TaxLedger` | `test_fifo_short_and_long_term`, `test_wash_sale_*`, `test_annual_summary_loss_cap_and_carryforward` | Implemented. Rates are inputs. Buys inside an IRA are not modelled |
| T+1 settlement (T+2/T+3 historically); Reg T freeriding / good-faith violations | `costs.settlement_days`; `paper` unsettled-cash tracking | `test_settlement_cycle_history`, `test_good_faith_violation_is_detected` | Implemented (GFVs detected and logged; the 90-day freeze is reported, not simulated) |
| Fractional shares, minimum orders, whole-share mode | `paper` (`fractional`, `min_order_dollars`) | `test_whole_share_mode` | Implemented |

## Section 10 — infrastructure

| Requirement | Code | Tests | Status |
|---|---|---|---|
| Idempotent capture that back-fills missed dates (laptop sleep) | `watcher.run_once` | `test_step_is_idempotent_and_catch_up_equals_one_shot` | Implemented |
| launchd schedule (runs on wake) | `watcher.launchd_plist` → `ops/com.yardstick.watcher.plist` (machine-specific, git-ignored) | `test_launchd_plist_is_valid` | Implemented. Generated only; installing it is the user's step |
| Heartbeat logs to measure reliability: missed runs, duration, disk, memory | `watcher.run_once` → `heartbeat.jsonl` | Checked in the catch-up test | Implemented |
| Immutable dated raw snapshots with checksums; vendor revision detection | `data.snapshot`, `data.revisions_since` | `test_snapshot_detects_vendor_revisions` | Implemented (tail rows only, because disk is tight) |
| 3-2-1 backups with verification | `watcher.backup`, `verify_backup`, `yardstick backup --to` | `test_backup_and_tamper_detection` | Implemented. The second and off-site copies are the user's step |
| Pinned environments | `requirements.lock`; venv outside iCloud (`~/.venvs/yardstick`) | — | Implemented |
| Experiment records: commit, data version, parameters, metrics | `registry.provenance`, `TrialRegistry` | `test_provenance_records_code_data_env` | Implemented |
| Model provenance (file, quantisation, hash, licence) | — | — | **Not applicable yet.** No local model is used (disk-bound) |
| Credentials kept out of research code | No broker connection exists; `.gitignore` covers caches | — | Implemented by design |
| Laptop 2 checklist | — | — | **Open.** Needs the user's input |

## Section 4 — data quality

| Requirement | Code | Tests | Status |
|---|---|---|---|
| Adjusted vs unadjusted prices; dividends | Backtests on total-return prices; paper book on traded prices with cash dividends (`data.dividends_from_adjustment`) | `test_dividend_is_paid_in_cash`; dividends match Yahoo's records (checked in development) | Implemented |
| Missing observations, non-positive prices, jumps, high < low, stale prints | `data.validate` | `test_validate_flags_stale_prices` | Implemented |
| Time zones and partial sessions | `watcher.complete_sessions` (17:00 ET cutoff); dates normalised | `test_complete_sessions_excludes_partial_today` | Implemented |
| Second-source checks (SPY vs FRED SP500; BIL vs DTB3) | `tests/test_data_crosscheck.py` | 2 tests | Implemented |
| Survivorship-free stock universe, delisting returns, identifier mapping (CIK/CUSIP/PERMNO) | — | — | **Not implemented.** Needs paid data (Norgate ~$630/yr) or CRSP. Spending is gated by Section 12 stage 10. ETF tests are unaffected |
| ALFRED macro vintages | — | — | **Not implemented.** No strategy uses macro data yet |

## Section 11 — hypotheses (`results/hypotheses/REPORT.md`, `paper/replay/REPORT.md`)

| ID | Status | Verdict on real data |
|---|---|---|
| H1 profitability tilt | Implemented (French BIG HiOP, FF5+Mom HAC, pre/post 2013, EW, 2× costs) | Inconclusive. Absorbed by RMW; DSR below threshold |
| H2 composite | Implemented (PBO over 15 blends, 2026 drawdown check) | Falsified. PBO 0.60; primary metric not met |
| H3 trend overlay 1926+ | Implemented (equity- and volatility-matched blends, look-backs, crisis removal, after-tax) | Falsified under the pre-registered robustness rule. The drawdown edge depends on 1929–32 |
| H4 HAR/GARCH volatility timing | Implemented (QLIKE, CE gain, SPA, bootstrap) | Falsified at the pre-registered 95% bar. Sharpe higher in point estimate (85–90% of resamples) |
| H5 risk-based allocation vs 1/N | Implemented (inverse-vol, ERC, sample and LW min-var; SPA, Romano-Wolf) | Falsified. No significant edge over a monthly-rebalanced 1/N |
| H6 Lazy Prices | **Not implemented.** EDGAR point-in-time groundwork is built (`edgar.py`); needs 10-K text download (disk), a stock universe and survivorship-free returns | — |
| H7 GBM ranking | **Not implemented.** Needs stock-level point-in-time characteristics (OSAP) and a survivorship-free universe | — |
| H8 TSFM vs HAR | Implemented (`candidates/tsfm.py`, `prereg/H8_tsfm.md`, `results/hypotheses/H8_tsfm.md`). Zero-shot Chronos-Bolt-small, with provenance and SHA-256 in `research_log/models/`. Test window starts after the cutoff (2025-01-02 to 2026-12-02). QLIKE with Diebold-Mariano (HAC, HLN) against HAR, GARCH and EWMA; MSE secondary; pre- vs post-cutoff leakage probe | Supported (MATCH, not BEAT). QLIKE ratio vs HAR 0.994, DM p = 0.40, non-inferior within 5% (p = 0.012). Fails if the median point forecast is used. No leakage signal |
| H9 LLM sentiment after cutoff | **Not implemented.** Needs a post-cutoff news corpus and a model with a known cutoff | — |
| H10 LLM extraction vs XBRL | **Partial.** The deterministic XBRL ground truth is implemented (`edgar.first_reported`). The LLM extraction audit needs an API budget and a hand-audited sample | — |
| H11 weighting sensitivity | Implemented (VW vs EW, 2023+). Top-10 exclusion needs stock data | Material differences: the regime caveat stands |
| H12 implementation shortfall | Implemented (`replay`, `paper`) | Holds in simulation (~1 bp per side vs the 2 bp model). Live fills are needed to confirm |

## Section 12 — research sequence

| Stage | Status |
|---|---|
| 0. Missing inputs (horizon, liquidity, loss tolerance, age, residence, tax, laptop 2) | **Open.** User input needed |
| 1. Reproducibility and logging | Done: trial registry, provenance, pre-registration template, environment lock |
| 2. Benchmark, cost and tax model | Done: `evaluate`, `costs`, `tax` |
| 3. Calibration against known answers | Done: UMD, HML and RMW rebuilt from the French portfolios (corr 1.0000, median diff < 1 bp); SPY vs French market |
| 4. Allocation hypotheses H3, H5, H4 | Done (see verdicts) |
| 5. Factor tilts H1, H2, H11 | Done on academic portfolio files; the stock-level version is gated on paid data |
| 6. Risk tools H8 | Done: TSFM matches HAR but does not beat it, so HAR stays the working forecaster (see above) |
| 7. Text/AI H10, H6, H9 | Groundwork only |
| 8. ML ranking H7 | Not started (data-gated) |
| 9. Forward paper record H12 | Running: `paper/live/` (PRIMARY and C1, from the 2026-12-04 close); scheduled by the generated launchd plist |
| 10. Spending gates | `economics` arithmetic implemented. No spend is justified by current results |
