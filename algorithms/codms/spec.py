"""Frozen rule card for CODMS.

These numbers were chosen from published defaults and from the constraints
in the feasibility dossier before any backtest of this code was used to
keep or drop a variant. Tests lock the primary values. Ablations may pass
a different Spec; they are reports, not a license to replace PRIMARY.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Spec:
    """One complete, auditable configuration.

    Momentum is the canonical 12-1 cross-sectional measure: the total-return
    close 21 sessions ago divided by the close 252 sessions ago, minus one
    (Jegadeesh and Titman 1993). The trend gate is a 200-session simple
    average. Absolute momentum requires that 12-1 return to be positive
    (Antonacci dual-momentum absolute leg). Vol scaling uses 63-session
    realized volatility of SPY and can only shrink equity exposure.
    """

    mom_lookback: int = 252
    mom_skip: int = 21
    sma_window: int = 200
    top_k: int = 2
    max_name_weight: float = 0.50
    vol_lookback: int = 63
    vol_target: float = 0.16
    vol_band: float = 0.10
    min_hold: int = 10
    mom_buffer: float = 0.02
    cost_per_side: float = 0.0002
    periods_per_year: int = 252
    vol_ticker: str = "SPY"
    rank_side: str = "top"
    decision_calendar: str = "daily"
    placebo: bool = False
    placebo_seed: int = 7

    def __post_init__(self) -> None:
        if self.mom_skip >= self.mom_lookback:
            raise ValueError("momentum skip must be shorter than the lookback")
        if self.top_k < 1:
            raise ValueError("top_k must be at least 1")
        if not 0 < self.max_name_weight <= 1:
            raise ValueError("max_name_weight must be in (0, 1]")
        if self.vol_target <= 0:
            raise ValueError("vol_target must be positive")
        if self.rank_side not in {"top", "bottom"}:
            raise ValueError("rank_side must be 'top' or 'bottom'")
        if self.decision_calendar not in {"daily", "month_end"}:
            raise ValueError("decision_calendar must be 'daily' or 'month_end'")
        if self.min_hold < 0:
            raise ValueError("min_hold cannot be negative")


PRIMARY = Spec()

# Evaluation rules, frozen with the trading rules. A 0.20 annualized Sharpe
# gap is about one IID standard error of a 0.40 Sharpe over 25 years
# (Lo 2002). It is the pre-registered meaning of "not meaningfully lower".
SHARPE_GAP_TOLERANCE = 0.20

# Names the primary book is allowed to buy. Cash is separate.
# XLRE (2015) and XLC (2018) are excluded so the universe does not expand
# inside the sample. The original nine sector SPDRs and SPY all existed
# by late 1998.
PRIMARY_TICKERS: tuple[str, ...] = (
    "SPY",
    "XLB",
    "XLE",
    "XLF",
    "XLI",
    "XLK",
    "XLP",
    "XLU",
    "XLV",
    "XLY",
)
