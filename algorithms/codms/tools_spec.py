"""Frozen settings for the volatility, shrinkage, and pairs book.

These are literature defaults. They are not a search over the CODMS
backtest. ``TOOLS`` is the shipped combination. Flags turn one piece off
for a pre-registered ablation. They do not replace ``PRIMARY``.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ToolsSpec:
    """HAR size, Ledoit-Wolf long-only weights, and a cointegration veto.

    The momentum and trend gates match the benchmark. The new pieces only
    change size, relative weight, and whether a rich cointegrated sector
    is allowed in. Nothing here adds leverage or a short sale to the
    tradable book.
    """

    mom_lookback: int = 252
    mom_skip: int = 21
    sma_window: int = 200
    vol_target: float = 0.16
    vol_lookback_fallback: int = 63
    har_week: int = 5
    har_month: int = 21
    har_ols: int = 252
    cov_lookback: int = 252
    max_name_weight: float = 0.50
    weight_band: float = 0.10
    pair_lookback: int = 252
    pair_z_enter: float = 2.0
    pair_z_exit: float = 0.5
    pair_hedge_min: float = 0.25
    pair_hedge_max: float = 4.0
    adf_lag: int = 1
    borrow_annual: float = 0.005
    cost_per_side: float = 0.0002
    periods_per_year: int = 252
    vol_ticker: str = "SPY"
    use_har: bool = True
    use_shrink: bool = True
    use_pairs: bool = True

    def __post_init__(self) -> None:
        if self.mom_skip >= self.mom_lookback:
            raise ValueError("momentum skip must be shorter than the lookback")
        if self.har_week > self.har_month:
            raise ValueError("the HAR week window must fit inside the month window")
        if self.adf_lag < 0:
            raise ValueError("adf lag cannot be negative")
        if not 0 < self.max_name_weight <= 1:
            raise ValueError("max_name_weight must be in (0, 1]")
        if self.pair_z_exit >= self.pair_z_enter:
            raise ValueError("the exit band must sit inside the entry band")
        if self.pair_hedge_min <= 0 or self.pair_hedge_max <= self.pair_hedge_min:
            raise ValueError("hedge-ratio bounds are inconsistent")


TOOLS = ToolsSpec()

# MacKinnon (2010), constant, N=2, 5% response surface.
# Critical value = b0 + b1/T + b2/T^2 + b3/T^3.
MACKINNON_N2_5PCT = (-3.33613, -6.1101, -6.823, 0.0)
