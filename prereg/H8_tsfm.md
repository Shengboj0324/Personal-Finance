# Pre-registration: H8_tsfm

Created 2026-12-05. Commit this file **before** running the test; the git timestamp is the proof of order.

**Hypothesis (dossier H8).** A zero-shot time-series foundation model (TSFM) matches or beats HAR-RV at forecasting SPY's next-day realised variance. The test uses only dates after the model's training cutoff. This tests a risk tool, not alpha: no trading result is evaluated here (H4 already covers the volatility overlay).

**Order of work.** The model was downloaded and run once on random synthetic numbers to check the API, its speed and its determinism. It has **not** been run on SPY or any other market series. Nothing below was tuned on market data. Implementation: `src/yardstick/candidates/tsfm.py` and `stats.diebold_mariano`. Runner: `yardstick h8`.

## 1. Economic rationale

There is no counterparty: this is a forecasting tool, not a trade. The question is practical. Volatility forecasts size risk: the H4 overlay, position caps and stop rules. A pretrained model that needs no fitting would be a cheap second opinion if it is as accurate as HAR-RV. Two reasons it might be:

- Log realised variance is persistent and mean-reverting, a shape common in the model's training corpus.
- Quantile outputs give a variance-of-the-forecast correction for free.

Two reasons to expect it to lose:

- HAR is fitted to this exact series, and its three-horizon structure is the known stylised fact.
- Published zero-shot TSFM results on financial series are weak (dossier §TSFM row; Rahimikia, Ni & Wang 2025).

## 2. Signal definition

| Item | Setting |
|---|---|
| Target | `rv[t+1]`, next-day realised variance of SPY from `realized_vol.realized_variance`: Garman-Klass open-to-close plus the squared overnight log return; non-positive values are missing |
| Decision time | Close of day t. Every forecast uses `rv` through t only |
| Model | `amazon/chronos-bolt-small`, revision `772f3d25d38a`, weights SHA-256 `06a6a19b…a21dd`; full provenance in `research_log/models/chronos-bolt-small.json`. CPU, float32, deterministic (no sampling) |
| Model input | The last **512** values of `log rv` through t (a missing value is passed as NaN; Chronos masks it). One series per forecast date, batches of 256, prediction length 1 |
| Point forecast (primary, `tsfm`) | Lognormal mean from the predicted quantiles of `log rv[t+1]`: μ = q0.5, σ = (q0.9 − q0.1) / (2 × 1.2816), forecast = exp(μ + σ²/2). This mirrors HAR's exp(Xβ + σ²/2) correction. A forecast is made only when at least 400 of the 512 context values are present |
| Baselines | Unchanged from H4, all walk-forward from `realized_vol`: **HAR-RV** (logs; refit every 21 days, expanding window, minimum 756 days), **GARCH(1,1)** (Gaussian QMLE on close-to-close returns, refit every 252 days), **EWMA** (λ = 0.94). Naive (`rv[t]`) is reported but not tested |

## 3. Universe and data

- SPY from the frozen research cache `data/cache`, data hash `1a5a4b1a9145c9bf` (1998-01-02 to 2026-12-03). The cache is not refreshed.
- One series, so there is no survivorship issue.
- The model is downloaded once, its SHA-256 is checked at load, and it is never fine-tuned.

## 4. Windows

| Window | Dates (forecast date t) | Role |
|---|---|---|
| Training cutoff | **2024-11-13** | Upper bound: the weights were committed to the Hub that day and have not changed since. The model card gives no cutoff date |
| **Test (confirmatory)** | **2025-01-02 to 2026-12-02** (targets through 2026-12-03) | The only window that decides H8. About 7 weeks after the cutoff; about 23 months, about 480 days |
| Leakage probe, matched | 2023-01-03 to 2024-11-12 | Pre-cutoff window of about the same length |
| Leakage probe, long | 2005-01-03 to 2024-11-12 | Pre-cutoff, secondary |

There is no development window. The model is zero-shot, and the context length, input transform and point-forecast mapping are fixed above without using market data. All methods are compared on the common set of dates where every forecast and the target exist.

## 5. Fill convention

Not applicable: no positions are taken. Forecasts are made at close t with information through close t and scored against `rv[t+1]`.

## 6. Cost model

Not applicable (no trading). Compute is small: one forward pass per day on a laptop CPU.

## 7. Benchmark and factor models

- **Primary benchmark: HAR-RV.**
- **Secondary benchmarks:** GARCH(1,1) and EWMA. Their three p-values are Holm-adjusted, with HAR included in that family for the secondary report.
- No factor attribution, because this is a forecast-accuracy test.

## 8. Primary metric and threshold

**Loss.** QLIKE per day: L = y/f − log(y/f) − 1, where y = `rv[t+1]` and f is the forecast. This is robust to noise in the realised-variance proxy (Patton 2011).

**Test.** Diebold-Mariano on d_t = L_TSFM,t − L_HAR,t:

- Bartlett-kernel HAC variance with lag floor(4·(n/100)^(2/9)).
- Harvey-Leybourne-Newbold small-sample correction.
- Student-t reference distribution with n − 1 degrees of freedom.

**Non-inferiority test.** The same DM statistic on d′_t = L_TSFM,t − 1.05 · L_HAR,t, with a 5% margin.

**Verdict on the test window.** Rules are applied in this order. All tests are one-sided at α = 0.05.

1. **FAIL (falsified):** the TSFM is significantly worse than HAR (DM p < 0.05 for mean d > 0). This is the dossier's kill condition: "loses to HAR on QLIKE post-cutoff".
2. **BEAT (supports):** the TSFM is significantly better than HAR (DM p < 0.05 for mean d < 0).
3. **MATCH (supports):** non-inferior within 5% (non-inferiority p < 0.05 for mean d′ < 0).
4. **INCONCLUSIVE:** none of the above.

H8 is supported by BEAT or MATCH. The verdict against GARCH and EWMA uses the same rules and is reported but does not decide H8.

## 9. Robustness checks

All of these are exploratory, logged as trials in family `H8_tsfm`, and none can change the verdict.

- **MSE on daily variance** (also Patton-robust) with the same DM test.
- **Mincer-Zarnowitz** slope and intercept.
- **Sub-periods:** calendar 2025 and 2026 separately.
- **Context length:** 256 and 1024 instead of 512.
- **Point-forecast mapping:**
  - `tsfm_median`: exp(q0.5) with no variance correction.
  - `tsfm_level`: the model is given `rv` in levels and the forecast is the mean of the 9 quantiles.
- **Leakage probe.**
  - Regress d_t = L_TSFM,t − L_HAR,t on a constant and a post-cutoff dummy, with the same HAC variance.
  - Use the matched pre-cutoff window and the test window.
  - A positive, significant dummy (one-sided p < 0.05) means the TSFM's edge relative to HAR shrank after the cutoff. That is consistent with memorisation, though regime change cannot be ruled out, and it is flagged in the results.
  - The same comparison is reported with the long pre-cutoff window.
  - If the TSFM is relatively better before the cutoff, pre-cutoff TSFM results are treated as unusable.

## 10. Stop rule

- **FAIL:** a TSFM is not adopted as a risk tool, and H8 is closed for this model family at this size. The model is not re-specified or re-tuned on the test window.
- **INCONCLUSIVE:** keep HAR. One re-run with exactly this specification is allowed after at least 12 more months of post-cutoff data. It is reported with the original result, not instead of it.
- **MATCH or BEAT:** the TSFM may be used only as a second opinion next to HAR in the risk tools. It never replaces `config.PRIMARY` or the H4 pre-registration. Any use in a live overlay needs its own pre-registration.
