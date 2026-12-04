"""Frozen configuration for the yardstick.

Everything in this module that feeds ``PRIMARY`` was fixed before the first run
on real data. ``PRIMARY_FINGERPRINT`` is a hash of those settings; the test
suite fails if they change. Ablations may be added and reported, but they never
replace ``PRIMARY`` as the benchmark.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass

# ---------------------------------------------------------------------------
# Universe and market conventions
# ---------------------------------------------------------------------------
#: The nine original Select Sector SPDRs (launched December 1998).
SECTORS: tuple[str, ...] = ("XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY")
#: Tradable universe: SPY plus the nine original sector SPDRs.
UNIVERSE: tuple[str, ...] = ("SPY",) + SECTORS
#: Benchmark equity asset for the matched blend.
BENCHMARK: str = "SPY"
#: Cash proxy ETF. Its total return is used strictly after ``BIL_SWITCH_DATE``.
CASH_TICKER: str = "BIL"
#: Last date on which the lagged 3-month T-bill yield (FRED DTB3) is used.
BIL_SWITCH_DATE: str = "2007-05-30"
#: Cost charged on every dollar bought or sold (2 bp per side).
COST_PER_SIDE: float = 0.0002
#: No single name may exceed this weight. Weights are long-only and sum to <= 1.
MAX_WEIGHT: float = 0.5
#: Trading days per year used for annualisation.
PERIODS_PER_YEAR: int = 252
#: Earliest date requested from the data source (SPY history before sectors exist).
DATA_START: str = "1998-01-01"


@dataclass(frozen=True)
class TrendMomentumRule:
    """Slow trend-and-momentum selection rule, evaluated at each close.

    An asset is *eligible* when its total-return close is above its simple
    moving average (trend) and its skip-month momentum is positive (absolute
    momentum). Eligible assets are ranked by momentum. The top ``top_k`` are
    held at ``min(1/top_k, MAX_WEIGHT)`` each; empty slots stay in cash.
    An asset already held is kept while it is eligible and ranked within
    ``hold_rank`` (hysteresis to slow turnover).
    """

    name: str
    universe: tuple[str, ...] = UNIVERSE
    sma_window: int = 200
    mom_lookback: int = 252
    mom_skip: int = 21
    top_k: int = 3
    hold_rank: int = 5
    require_trend: bool = True
    require_positive_momentum: bool = True

    @property
    def slot_weight(self) -> float:
        return min(1.0 / self.top_k, MAX_WEIGHT)

    def fingerprint(self) -> str:
        payload = asdict(self)
        payload.pop("name")
        payload["_conventions"] = {
            "cost_per_side": COST_PER_SIDE,
            "max_weight": MAX_WEIGHT,
            "bil_switch_date": BIL_SWITCH_DATE,
            "cash_ticker": CASH_TICKER,
            "benchmark": BENCHMARK,
        }
        blob = json.dumps(payload, sort_keys=True).encode()
        return hashlib.sha256(blob).hexdigest()[:16]


#: The frozen benchmark rule. Do not edit; add an ablation instead.
PRIMARY = TrendMomentumRule(name="PRIMARY")
#: Hash of PRIMARY plus execution conventions, recorded before the first real run.
PRIMARY_FINGERPRINT = "901e2d9b08ab3e34"

#: Ablations are reported next to PRIMARY. They cannot replace it.
ABLATIONS: tuple[TrendMomentumRule, ...] = (
    TrendMomentumRule(name="A1_no_trend_filter", require_trend=False),
    TrendMomentumRule(name="A2_no_absolute_momentum", require_positive_momentum=False),
    TrendMomentumRule(name="A3_no_hysteresis", hold_rank=3),
    TrendMomentumRule(name="A4_top5", top_k=5, hold_rank=7),
    TrendMomentumRule(name="A5_faster_sma100_mom126", sma_window=100, mom_lookback=126),
    TrendMomentumRule(name="A6_spy_only_capped", universe=("SPY",), top_k=1, hold_rank=1),
)

# ---------------------------------------------------------------------------
# Pre-registered targets (written before the first run on real data)
# ---------------------------------------------------------------------------
#: PRIMARY must have a shallower max drawdown than the matched blend ...
TARGET_SHALLOWER_MAX_DRAWDOWN: bool = True
#: ... and an excess Sharpe no more than this far below the matched blend's.
TARGET_MAX_SHARPE_SHORTFALL: float = 0.20

# ---------------------------------------------------------------------------
# Evaluation settings
# ---------------------------------------------------------------------------
BOOTSTRAP_SAMPLES: int = 2000
#: Mean block length (trading days) of the stationary block bootstrap.
BOOTSTRAP_MEAN_BLOCK: int = 63
BOOTSTRAP_SEED: int = 20261204

# ---------------------------------------------------------------------------
# Candidate algorithm settings (fixed before their first run)
# ---------------------------------------------------------------------------
#: Realised-volatility overlay: annualised target for the equity sleeve.
VOL_TARGET_ANNUAL: float = 0.15
#: Overlay scale is rounded down to this grid to avoid daily churn.
VOL_SCALE_STEP: float = 0.1
#: HAR model: minimum training days and refit interval.
HAR_MIN_TRAIN: int = 756
HAR_REFIT_EVERY: int = 21

#: Pairs: formation window, trading window, significance, z-score bands.
PAIRS_FORMATION: int = 252
PAIRS_TRADING: int = 63
PAIRS_PVALUE: float = 0.05
PAIRS_ENTRY_Z: float = 2.0
PAIRS_EXIT_Z: float = 0.0
PAIRS_MAX_POSITIONS: int = 4

#: Shrinkage: covariance estimation window (trading days).
SHRINK_WINDOW: int = 252
