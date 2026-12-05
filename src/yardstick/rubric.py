"""The go / inconclusive / falsified rubric (dossier Section 8).

Thresholds are the dossier's proposals, fixed here before use:
deflated Sharpe > 0.95, PBO < 0.3 (and >= 0.5 falsifies), survival at 2x costs,
HAC alpha t not absorbed by FF5 + momentum, robustness to an extra bar of lag,
placebo signals that do worse, and sub-period stability.
"""

from __future__ import annotations

from dataclasses import dataclass, field

DSR_PASS = 0.95
PBO_PASS = 0.30
PBO_FAIL = 0.50
ALPHA_T_PASS = 2.0


@dataclass
class Evidence:
    net_excess_return: float                 # annualised, vs the pre-registered benchmark
    net_excess_return_2x_costs: float | None = None
    primary_metric_passed: bool | None = None  # the pre-registered threshold
    dsr: float | None = None
    pbo: float | None = None
    oos_share_positive: float | None = None
    alpha_t_ff5_mom: float | None = None
    lag_survives: bool | None = None          # still meets the primary metric with one extra bar of lag
    placebo_beats_or_matches: bool | None = None
    stable_subperiods: bool | None = None
    stable_neighbourhood: bool | None = None
    shortfall_exceeds_edge: bool | None = None
    notes: list[str] = field(default_factory=list)


def judge(e: Evidence) -> dict:
    fail, weak = [], []
    if e.primary_metric_passed is False:
        fail.append("pre-registered primary metric not met")
    if e.net_excess_return <= 0:
        fail.append("net excess return <= 0")
    if e.net_excess_return_2x_costs is not None and e.net_excess_return_2x_costs <= 0:
        weak.append("does not survive 2x costs")
    if e.pbo is not None and e.pbo >= PBO_FAIL:
        fail.append(f"PBO {e.pbo:.2f} >= {PBO_FAIL}")
    elif e.pbo is not None and e.pbo >= PBO_PASS:
        weak.append(f"PBO {e.pbo:.2f} not below {PBO_PASS}")
    if e.lag_survives is False:
        fail.append("disappears with one extra bar of lag")
    if e.placebo_beats_or_matches:
        fail.append("placebo signals do as well")
    if e.shortfall_exceeds_edge:
        fail.append("implementation shortfall exceeds the gross edge")
    if e.dsr is not None and e.dsr <= DSR_PASS:
        weak.append(f"deflated Sharpe {e.dsr:.2f} not above {DSR_PASS}")
    if e.alpha_t_ff5_mom is not None and e.alpha_t_ff5_mom < ALPHA_T_PASS:
        weak.append(f"alpha t {e.alpha_t_ff5_mom:.2f} under FF5+momentum (absorbed by known factors)")
    if e.oos_share_positive is not None and e.oos_share_positive < 0.5:
        weak.append("out-of-sample distribution mostly negative")
    if e.stable_subperiods is False:
        weak.append("depends on one regime or sub-period")
    if e.stable_neighbourhood is False:
        weak.append("collapses under small parameter changes")
    if fail:
        verdict = "falsified"
    elif weak or any(v is None for v in (e.dsr, e.pbo, e.net_excess_return_2x_costs)):
        verdict = "inconclusive"
        if any(v is None for v in (e.dsr, e.pbo, e.net_excess_return_2x_costs)):
            weak.append("required evidence missing")
    else:
        verdict = "supports further investigation"
    return {"verdict": verdict, "failures": fail, "weaknesses": weak, "notes": list(e.notes)}
