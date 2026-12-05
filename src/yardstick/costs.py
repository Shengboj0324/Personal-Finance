"""Realistic execution costs for the paper broker (dossier Sections 8 and 9).

The frozen backtest convention is a flat 2 bp per side. The paper broker uses
this richer model and the H12 test checks that realised costs stay inside the
2 bp assumption.

Components, per fill:
* half the quoted spread (per-ETF assumption, bps);
* square-root market impact: ``Y * sigma_daily * sqrt(Q / ADV)``;
* SEC Section 31 fee on sale proceeds (dated schedule);
* FINRA Trading Activity Fee per share sold, capped per trade (dated schedule);
* commission (zero at the brokers reviewed);
* an optional stress multiplier (e.g. 2x for the rubric's cost-survival test).

Every rate carries its provenance. "verified" items were checked against
primary sources in the research notes; "assumption" items were not.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import pandas as pd

# (effective date, $ per $ of covered sales, provenance)
SEC_SECTION31 = (
    ("1990-01-01", 22.90e-6, "assumption: typical historical rate, not verified"),
    ("2024-05-22", 27.80e-6, "assumption: FY2024 rate, not verified"),
    ("2025-05-14", 0.0, "verified: $0.00/M through 2026-04-03 (start date of the $0 rate assumed)"),
    ("2026-04-04", 20.60e-6, "verified: SEC Fee Rate Advisory 2026-2"),
)

# (effective date, $ per share sold, cap per trade, provenance)
FINRA_TAF = (
    ("1990-01-01", 0.000166, 8.30, "assumption: 2024-2025 level applied to earlier dates"),
    ("2024-01-01", 0.000166, 8.30, "verified: SR-FINRA-2024-019 schedule"),
    ("2026-01-01", 0.000195, 9.79, "verified: SR-FINRA-2024-019 schedule"),
    ("2026-10-01", 0.0, 0.0, "verified: SR-FINRA-2026-021 pause"),
    ("2027-01-01", 0.000195, 9.79, "assumption: 2026 level after the pause; schedule rises to 2029"),
)

#: Half the quoted spread in bps (assumption: SPY from SSGA's ~0.04 bp to midpoint; sector SPDRs and BIL
#: are liquid ETFs with a few-bp quoted spread; no clean current source per ETF).
HALF_SPREAD_BPS = {"SPY": 0.05, "BIL": 0.5}
DEFAULT_HALF_SPREAD_BPS = 1.0


def _lookup(schedule, date):
    d = pd.Timestamp(date)
    current = schedule[0]
    for row in schedule:
        if pd.Timestamp(row[0]) <= d:
            current = row
    return current


def sec_fee(notional_sold: float, date) -> float:
    return notional_sold * _lookup(SEC_SECTION31, date)[1]


def taf_fee(shares_sold: float, date) -> float:
    _, per_share, cap, _ = _lookup(FINRA_TAF, date)
    return min(shares_sold * per_share, cap)


def sqrt_impact(notional: float, adv_dollars: float, sigma_daily: float, y: float = 1.0) -> float:
    """Fractional price impact of a market order (Toth et al.): Y sigma sqrt(Q/ADV)."""
    if notional <= 0 or not adv_dollars or adv_dollars <= 0 or not math.isfinite(adv_dollars):
        return 0.0
    return y * sigma_daily * math.sqrt(notional / adv_dollars)


@dataclass(frozen=True)
class CostModel:
    half_spread_bps: dict = field(default_factory=lambda: dict(HALF_SPREAD_BPS))
    default_half_spread_bps: float = DEFAULT_HALF_SPREAD_BPS
    impact_y: float = 1.0
    commission_per_order: float = 0.0
    stress: float = 1.0

    def price_slippage(self, ticker: str, notional: float, adv_dollars: float | None, sigma_daily: float) -> float:
        """Fractional adverse price move for a fill (spread + impact), times the stress factor."""
        hs = self.half_spread_bps.get(ticker, self.default_half_spread_bps) / 1e4
        imp = sqrt_impact(notional, adv_dollars or 0.0, sigma_daily, self.impact_y)
        return self.stress * (hs + imp)

    def regulatory_fees(self, side: str, notional: float, shares: float, date) -> float:
        if side != "sell":
            return 0.0
        return self.stress * (sec_fee(notional, date) + taf_fee(shares, date))


def settlement_days(trade_date) -> int:
    """US equity settlement cycle in business days: T+3, T+2 from 2017-09-05, T+1 from 2024-05-28."""
    d = pd.Timestamp(trade_date)
    if d >= pd.Timestamp("2024-05-28"):
        return 1
    if d >= pd.Timestamp("2017-09-05"):
        return 2
    return 3


def breakeven_cost_bps(annual_turnover_one_way: float, round_trip_bps: float) -> float:
    """Annual cost drag in bps: turnover x round-trip cost (dossier Section 9 rule of thumb)."""
    return annual_turnover_one_way * round_trip_bps
