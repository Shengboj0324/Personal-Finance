"""US tax-lot accounting for a taxable account (dossier Section 9).

* FIFO lots; holding period over one year is long-term.
* Wash sales (IRS Pub 550): a loss on a sale is disallowed to the extent the
  same security is bought within 30 days before or after the sale. The
  disallowed loss is added to the replacement lot's basis and the sold lot's
  holding period is tacked on. "Substantially identical" is treated as the
  same ticker only (sector ETFs are not identical to each other or to SPY).
* Net capital losses offset ordinary income up to $3,000 a year; the rest
  carries forward.
* Rates are inputs (assumptions), not advice.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

WASH_WINDOW_DAYS = 30
LOSS_DEDUCTION_CAP = 3000.0


@dataclass
class Lot:
    ticker: str
    shares: float
    cost_per_share: float          # includes fees and any wash-sale basis adjustment
    acquired: pd.Timestamp         # adjusted for tacked holding periods
    bought: pd.Timestamp           # actual purchase date (for the 30-day window)
    wash_capacity: float = 0.0     # shares of this lot already used as a wash replacement


@dataclass
class Realized:
    date: pd.Timestamp
    ticker: str
    shares: float
    proceeds: float
    basis: float
    gain: float
    term: str                      # "short" or "long"
    wash_disallowed: float = 0.0


@dataclass
class TaxLedger:
    lots: dict[str, list[Lot]] = field(default_factory=dict)
    realized: list[Realized] = field(default_factory=list)
    dividends: list[tuple[pd.Timestamp, str, float]] = field(default_factory=list)
    _pending_losses: list[dict] = field(default_factory=list)   # loss sales awaiting replacements

    # -- events ------------------------------------------------------------------
    def buy(self, date, ticker: str, shares: float, price: float, fees: float = 0.0) -> None:
        date = pd.Timestamp(date)
        lot = Lot(ticker, shares, price + fees / shares, date, date)
        # wash sale "after": a loss sale in the previous 30 days is replaced by this purchase
        for p in self._pending_losses:
            if p["ticker"] != ticker or p["remaining"] <= 1e-12 or (date - p["date"]).days > WASH_WINDOW_DAYS:
                continue
            n = min(p["remaining"], lot.shares - lot.wash_capacity)
            if n <= 1e-12:
                continue
            self._apply_wash(p, lot, n)
        self.lots.setdefault(ticker, []).append(lot)

    def sell(self, date, ticker: str, shares: float, price: float, fees: float = 0.0) -> list[Realized]:
        date = pd.Timestamp(date)
        lots = self.lots.get(ticker, [])
        held = sum(lot.shares for lot in lots)
        if shares > held + 1e-9:
            raise ValueError(f"selling {shares} {ticker} but only {held} held")
        out = []
        remaining = shares
        while remaining > 1e-12:
            lot = lots[0]
            n = min(remaining, lot.shares)
            proceeds = n * price - fees * n / shares
            basis = n * lot.cost_per_share
            term = "long" if (date - lot.acquired).days > 365 else "short"
            r = Realized(date, ticker, n, proceeds, basis, proceeds - basis, term)
            out.append(r)
            lot.shares -= n
            lot.wash_capacity = min(lot.wash_capacity, lot.shares)
            remaining -= n
            if lot.shares <= 1e-12:
                lots.pop(0)
            if r.gain < 0:
                self._wash_before(r, lot)
        self.realized.extend(out)
        return out

    def dividend(self, date, ticker: str, amount: float) -> None:
        self.dividends.append((pd.Timestamp(date), ticker, amount))

    # -- wash-sale mechanics ---------------------------------------------------------
    def _wash_before(self, r: Realized, sold_lot: Lot) -> None:
        """A replacement bought within 30 days before the loss sale (and still held) washes it."""
        pend = {"date": r.date, "ticker": r.ticker, "remaining": r.shares, "loss_per_share": -r.gain / r.shares,
                "acquired": sold_lot.acquired, "realized": r}
        for lot in self.lots.get(r.ticker, []):
            if lot is sold_lot or (r.date - lot.bought).days > WASH_WINDOW_DAYS or lot.bought > r.date:
                continue
            if (r.date - lot.bought).days < 0:
                continue
            n = min(pend["remaining"], lot.shares - lot.wash_capacity)
            if n > 1e-12:
                self._apply_wash(pend, lot, n)
        self._pending_losses.append(pend)

    @staticmethod
    def _apply_wash(p: dict, lot: Lot, n: float) -> None:
        disallowed = n * p["loss_per_share"]
        lot.cost_per_share += disallowed / lot.shares
        holding = lot.bought - p["acquired"] if lot.bought >= p["acquired"] else pd.Timedelta(0)
        lot.acquired = min(lot.acquired, lot.bought - (p["date"] - p["acquired"])) if holding else lot.acquired
        lot.wash_capacity += n
        p["remaining"] -= n
        p["realized"].wash_disallowed += disallowed
        p["realized"].gain += disallowed

    # -- reporting -------------------------------------------------------------------
    def realized_frame(self) -> pd.DataFrame:
        return pd.DataFrame([r.__dict__ for r in self.realized])

    def annual_summary(self, st_rate: float = 0.22, lt_rate: float = 0.15, div_rate: float = 0.15) -> pd.DataFrame:
        """Per tax year: short/long gains, dividends, deductible loss, carryforward and estimated tax."""
        df = self.realized_frame()
        years = sorted(set(df["date"].dt.year) if len(df) else set()
                       | {d.year for d, _, _ in self.dividends})
        rows, carry = [], 0.0
        for y in years:
            sel = df[df["date"].dt.year == y] if len(df) else df
            st = float(sel.loc[sel["term"] == "short", "gain"].sum()) if len(sel) else 0.0
            lt = float(sel.loc[sel["term"] == "long", "gain"].sum()) if len(sel) else 0.0
            div = sum(a for d, _, a in self.dividends if d.year == y)
            net = st + lt - carry
            if net < 0:
                deductible = min(-net, LOSS_DEDUCTION_CAP)
                carry = -net - deductible
                tax = -deductible * st_rate + div * div_rate
                st_taxable = lt_taxable = 0.0
            else:
                deductible = 0.0
                # apply the carryforward to short-term gains first, then long-term
                st_taxable = max(st - carry, 0.0)
                lt_taxable = max(lt - max(carry - st, 0.0), 0.0) if st + lt > 0 else 0.0
                carry = 0.0
                tax = st_taxable * st_rate + lt_taxable * lt_rate + div * div_rate
            washed = float(sel["wash_disallowed"].sum()) if len(sel) else 0.0
            rows.append({"year": y, "short_term": st, "long_term": lt, "dividends": div,
                         # gross: a loss that rolls through several replacements is counted each time
                         "wash_disallowed": washed, "loss_deducted": deductible, "carryforward": carry,
                         "estimated_tax": tax})
        return pd.DataFrame(rows).set_index("year") if rows else pd.DataFrame()
