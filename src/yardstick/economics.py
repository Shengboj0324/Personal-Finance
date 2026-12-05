"""Small-account economics (dossier Section 9), as functions with tests.

ILLUSTRATIVE arithmetic only: these are not forecasts. Prices are those found
on 2026-11-29 and recorded in the dossier.
"""

from __future__ import annotations

from dataclasses import dataclass

CAPITAL = 1000.0

# (item, $/month, source note) — dossier Section 9 table
PRICES = (
    ("Free tiers (Tiingo Starter, QuantConnect Free, Portfolio Visualizer Free, EDGAR, FRED)", 0.0),
    ("IBKR NYSE + Nasdaq non-pro L1", 3.00),
    ("TradingView Essential (annual)", 12.95),
    ("EODHD All-World EOD (annual)", 199 / 12),
    ("Tiingo Power (monthly)", 30.0),
    ("Portfolio Visualizer Basic", 30.0),
    ("Koyfin Plus", 39.0),
    ("Norgate Platinum (survivorship-free)", 52.50),
    ("QuantConnect Researcher (monthly)", 84.0),
    ("Alpaca Algo Trader Plus (real-time SIP)", 99.0),
    ("Massive Stocks Advanced", 199.0),
)


def annual_cost_share(monthly: float, capital: float = CAPITAL) -> float:
    """Annual subscription cost as a fraction of capital."""
    return 12 * monthly / capital


def breakeven_excess_return(monthly: float, capital: float = CAPITAL) -> float:
    """Gross excess return needed just to pay for a tool: 12 x monthly / capital."""
    return annual_cost_share(monthly, capital)


def capital_for_cost_share(monthly: float, share: float) -> float:
    """Capital at which a tool costs ``share`` of capital per year."""
    return 12 * monthly / share


def capital_to_fund(target: float, edge: float, tax_rate: float = 0.0) -> float:
    """Capital whose one-year pre-tax (or after-tax) excess return equals ``target``."""
    return target / (edge * (1 - tax_rate))


def value_of_time(hours: float, wage: float) -> float:
    return hours * wage


def excess_dollars(edge: float, capital: float = CAPITAL) -> float:
    return edge * capital


def dollars_per_hour(edge: float, hours: float, capital: float = CAPITAL) -> float:
    return excess_dollars(edge, capital) / hours


def capital_for_time_value(hours: float, wage: float, edge: float) -> float:
    return value_of_time(hours, wage) / edge


def turnover_cost_drag(annual_one_way_turnover: float, round_trip_cost: float) -> float:
    return annual_one_way_turnover * round_trip_cost


def tbill_income(rate: float, capital: float = CAPITAL) -> float:
    return rate * capital


@dataclass
class Stack:
    name: str
    annual_cost: float

    @property
    def share(self) -> float:
        return self.annual_cost / CAPITAL


STACKS = (Stack("Free", 0.0), Stack("Lean paid: Tiingo Power + TradingView Essential + Sonnet API", 360 + 155.4 + 108),
          Stack("Platform: QuantConnect Researcher + EODHD All-in-One + Opus API", 1008 + 1200 + 216))


def render_report() -> str:
    L = ["# Economics of a $1,000 account (illustrative arithmetic, not forecasts)", "",
         "Prices as found on 2026-11-29 (dossier Section 9).", "",
         "| Item | $/month | $/year | % of $1,000 a year = break-even excess return |", "|---|---|---|---|"]
    for name, m in PRICES:
        L.append(f"| {name} | ${m:,.2f} | ${12 * m:,.0f} | {annual_cost_share(m):.1%} |")
    L += ["", "| Stack | $/year | % of capital |", "|---|---|---|"]
    for s in STACKS:
        L.append(f"| {s.name} | ${s.annual_cost:,.0f} | {s.share:.1%} |")
    L += ["", f"- Capital at which a $30/month tool costs 1% a year: ${capital_for_cost_share(30, 0.01):,.0f}.",
          f"- 10% excess on $1,000 = ${excess_dollars(0.10):.0f}; over 260 hours = ${dollars_per_hour(0.10, 260):.2f}/hour; "
          f"260 hours at $15/hour are worth ${value_of_time(260, 15):,.0f}.",
          f"- Capital for a 5% edge to pay 260 hours at $25: ${capital_for_time_value(260, 25, 0.05):,.0f}.",
          f"- T-bills at 4.16%: ${tbill_income(0.0416):.2f} a year with no equity risk.",
          f"- Turnover drag: 100% monthly turnover at 10 bp round trip = {turnover_cost_drag(12, 0.0010):.2%} a year.", "",
          "| Hardware target | 2% edge | 5% edge | 10% edge |", "|---|---|---|---|"]
    for t in (3000, 5000):
        L.append(f"| ${t:,} | " + " | ".join(f"${capital_to_fund(t, e):,.0f}" for e in (0.02, 0.05, 0.10)) + " |")
    L += ["", f"With an assumed 22% tax the capital rises by {1 / (1 - 0.22) - 1:.0%}. From $1,000 the targets need "
          f"{3000 / CAPITAL:.0%}–{5000 / CAPITAL:.0%} returns in a year."]
    return "\n".join(L) + "\n"
