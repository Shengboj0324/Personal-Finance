import pandas as pd
import pytest

from yardstick import economics as ec
from yardstick import edgar


# --- dossier Section 9 numbers --------------------------------------------------
def test_breakeven_rule():
    assert ec.breakeven_excess_return(10) == pytest.approx(0.12)
    assert ec.breakeven_excess_return(30) == pytest.approx(0.36)
    assert ec.breakeven_excess_return(84) == pytest.approx(1.008)
    assert ec.capital_for_cost_share(30, 0.01) == pytest.approx(36_000)


def test_stacks_and_time_value():
    assert ec.STACKS[1].share == pytest.approx(0.623, abs=0.001)
    assert ec.STACKS[2].share == pytest.approx(2.424, abs=0.001)
    assert ec.value_of_time(260, 15) == 3900
    assert ec.dollars_per_hour(0.10, 260) == pytest.approx(0.38, abs=0.01)
    assert ec.capital_for_time_value(260, 25, 0.05) == pytest.approx(130_000)
    assert ec.tbill_income(0.0416) == pytest.approx(41.60)


def test_hardware_table():
    assert ec.capital_to_fund(3000, 0.02) == pytest.approx(150_000)
    assert ec.capital_to_fund(5000, 0.10) == pytest.approx(50_000)
    assert ec.capital_to_fund(3000, 0.05, tax_rate=0.22) / ec.capital_to_fund(3000, 0.05) == pytest.approx(1.28, abs=0.01)


def test_turnover_drag_and_report():
    assert ec.turnover_cost_drag(12, 0.0010) == pytest.approx(0.012)
    assert ec.turnover_cost_drag(2, 0.0002) == pytest.approx(0.0004)      # ~0.04%/yr liquid ETFs at 200%
    text = ec.render_report()
    assert "36.0%" in text and "$150,000" in text


# --- EDGAR point-in-time ----------------------------------------------------------
FACTS = {"facts": {"us-gaap": {"Revenues": {"units": {"USD": [
    {"start": "2024-01-01", "end": "2024-12-31", "val": 100, "fp": "FY", "form": "10-K", "filed": "2025-02-14",
     "accn": "a1"},
    {"start": "2024-01-01", "end": "2024-12-31", "val": 90, "fp": "FY", "form": "10-K/A", "filed": "2025-06-30",
     "accn": "a2"},                                  # restatement filed later
    {"start": "2025-01-01", "end": "2025-03-31", "val": 30, "fp": "Q1", "form": "10-Q", "filed": "2025-05-01",
     "accn": "a3"},
]}}}}}


def test_first_reported_ignores_later_restatement():
    df = edgar.facts_frame(FACTS, "Revenues")
    first = edgar.first_reported(df)
    last = edgar.last_reported(df)
    fy = first[first["fp"] == "FY"].iloc[0]
    assert fy["val"] == 100                           # as first seen
    assert last[last["fp"] == "FY"].iloc[0]["val"] == 90   # what the frames API would serve


def test_available_date_rules():
    # unknown time of day: disseminated next business day, usable the session after
    assert edgar.available_date("2025-02-14") == pd.Timestamp("2025-02-18")    # Fri -> Mon -> Tue
    # accepted before 17:30 ET: disseminated same day, usable next session
    assert edgar.available_date("2025-02-12", "2025-02-12 16:00") == pd.Timestamp("2025-02-13")
    # accepted after 17:30 ET: disseminated next business day
    assert edgar.available_date("2025-02-12", "2025-02-12 18:05") == pd.Timestamp("2025-02-14")


def test_as_of_never_uses_unavailable_values():
    first = edgar.first_reported(edgar.facts_frame(FACTS, "Revenues"))
    assert edgar.as_of(first, "2025-02-14") is None   # filed that day, not yet usable
    assert edgar.as_of(first, "2025-02-18")["val"] == 100
    assert edgar.as_of(first, "2025-05-06")["fp"] == "Q1"


def test_fetch_requires_user_agent(tmp_path, monkeypatch):
    monkeypatch.delenv("SEC_USER_AGENT", raising=False)
    with pytest.raises(RuntimeError):
        edgar.fetch_companyfacts(320193, tmp_path)
