import pandas as pd
import pytest

from yardstick import costs
from yardstick.tax import TaxLedger


# --- fees and impact: dossier worked examples -------------------------------------
def test_sec_fee_schedule():
    assert costs.sec_fee(10_000, "2026-06-01") == pytest.approx(0.206)      # $10k x $20.60/M
    assert costs.sec_fee(10_000, "2026-01-15") == 0.0                        # $0 before 2026-04-04
    assert costs.sec_fee(10_000, "2026-04-04") == pytest.approx(0.206)


def test_taf_schedule_cap_and_pause():
    assert costs.taf_fee(100, "2026-06-01") == pytest.approx(0.0195)
    assert costs.taf_fee(1_000_000, "2026-06-01") == pytest.approx(9.79)    # cap
    assert costs.taf_fee(100, "2026-11-15") == 0.0                          # paused Oct-Dec 2026
    assert costs.taf_fee(100, "2025-06-01") == pytest.approx(0.0166)


def test_sqrt_impact_examples():
    # large cap: $10k into $1B ADV at 1.5% daily vol -> ~0.5 bp
    assert costs.sqrt_impact(10_000, 1e9, 0.015) * 1e4 == pytest.approx(0.47, abs=0.05)
    # microcap: $10k into $200k ADV at 4% -> ~90 bp
    assert costs.sqrt_impact(10_000, 200_000, 0.04) * 1e4 == pytest.approx(89.4, abs=1)
    assert costs.sqrt_impact(10_000, 0, 0.02) == 0.0


def test_cost_model_stress_and_sides():
    m = costs.CostModel()
    base = m.price_slippage("XLK", 300, 5e8, 0.012)
    assert m.price_slippage("SPY", 300, 5e10, 0.012) < base
    assert costs.CostModel(stress=2.0).price_slippage("XLK", 300, 5e8, 0.012) == pytest.approx(2 * base)
    assert m.regulatory_fees("buy", 1000, 5, "2026-06-01") == 0.0
    assert m.regulatory_fees("sell", 1000, 5, "2026-06-01") > 0


def test_settlement_cycle_history():
    assert costs.settlement_days("2010-01-04") == 3
    assert costs.settlement_days("2020-01-06") == 2
    assert costs.settlement_days("2024-05-28") == 1


def test_turnover_rule_of_thumb():
    # 100% monthly one-way turnover at 5 bp per side (10 bp round trip) -> 120 bp a year
    assert costs.breakeven_cost_bps(12.0, 10.0) == pytest.approx(120.0)


# --- tax lots -------------------------------------------------------------------
def test_fifo_short_and_long_term():
    t = TaxLedger()
    t.buy("2020-01-02", "SPY", 10, 100)
    t.buy("2021-06-01", "SPY", 10, 120)
    t.sell("2021-07-01", "SPY", 15, 130)
    df = t.realized_frame()
    assert list(df["term"]) == ["long", "short"]
    assert df["gain"].tolist() == pytest.approx([300.0, 50.0])


def test_wash_sale_after_disallows_and_shifts_basis():
    t = TaxLedger()
    t.buy("2025-01-02", "XLK", 10, 100)
    t.sell("2025-03-03", "XLK", 10, 90)          # $100 loss
    t.buy("2025-03-20", "XLK", 10, 92)           # replacement within 30 days
    r = t.realized[0]
    assert r.wash_disallowed == pytest.approx(100.0) and r.gain == pytest.approx(0.0)
    lot = t.lots["XLK"][0]
    assert lot.cost_per_share == pytest.approx(102.0)
    assert lot.acquired < pd.Timestamp("2025-03-20")  # holding period tacked on
    t.sell("2025-06-02", "XLK", 10, 105)
    assert t.realized[-1].gain == pytest.approx(30.0)  # 1050 - 1020: the loss comes back later


def test_wash_sale_before_and_partial():
    t = TaxLedger()
    t.buy("2025-01-02", "XLE", 10, 50)
    t.buy("2025-02-20", "XLE", 4, 45)            # bought 10 days before the loss sale
    t.sell("2025-03-02", "XLE", 10, 40)          # $100 loss on the first lot (FIFO)
    r = t.realized[0]
    assert r.wash_disallowed == pytest.approx(40.0)  # 4 replacement shares x $10
    assert r.gain == pytest.approx(-60.0)


def test_no_wash_outside_window_or_other_ticker():
    t = TaxLedger()
    t.buy("2025-01-02", "XLF", 10, 50)
    t.sell("2025-02-03", "XLF", 10, 45)
    t.buy("2025-02-10", "XLV", 10, 45)           # different security
    t.buy("2025-03-10", "XLF", 10, 45)           # 35 days later
    assert t.realized[0].wash_disallowed == 0.0


def test_annual_summary_loss_cap_and_carryforward():
    t = TaxLedger()
    t.buy("2024-01-02", "SPY", 100, 100)
    t.sell("2024-06-03", "SPY", 100, 50)         # -5,000 short-term
    t.buy("2025-01-02", "XLK", 10, 100)
    t.sell("2025-06-02", "XLK", 10, 400)         # +3,000 short-term
    s = t.annual_summary(st_rate=0.22, lt_rate=0.15)
    assert s.loc[2024, "loss_deducted"] == pytest.approx(3000.0)
    assert s.loc[2024, "carryforward"] == pytest.approx(2000.0)
    assert s.loc[2025, "estimated_tax"] == pytest.approx(1000.0 * 0.22)
