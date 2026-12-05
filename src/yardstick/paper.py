"""Paper-trading book: a dollar account that trades like a real small cash account.

One call of :meth:`PaperBook.step` processes one trading day, in the order a
real account experiences it:

1. **Open:** fill yesterday's orders (sells first, then buys). Market orders
   fill at the open plus half-spread and square-root impact; limit orders fill
   only if the price trades *through* the limit, otherwise they are recorded as
   missed. Regulatory fees are charged on sales. Sale proceeds settle T+1
   (T+2 / T+3 historically); buying with unsettled cash and selling that
   position before the cash settles is logged as a good-faith violation.
2. **Ex-dividend:** cash dividends on shares held overnight.
3. **Cash:** uninvested cash accrues the cash yield (sweep assumption).
4. **Close:** mark to market at the traded (not dividend-adjusted) close.
5. **Stop rules:** pre-registered limits on drawdown, time under water and
   execution shortfall. A tripped rule halts new orders.
6. **Decide:** run the frozen strategy on total-return data through today's
   close; if the target changes, size orders in dollars (fractional shares
   with a minimum order, or whole shares) for the next open.

All state is plain JSON plus CSV logs so a book can be stopped and resumed by
the daily watcher without loss.
"""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from . import config
from .candidates import realized_vol as rv_mod
from .costs import CostModel, settlement_days
from .data import PaperData
from .signals import latest_inputs, select_names
from .tax import TaxLedger

STRATEGIES = ("PRIMARY", "C1_vol_overlay")


# ---------------------------------------------------------------------------
# Strategies (decision at a close, from total-return data through that close)
# ---------------------------------------------------------------------------
def decide(strategy: str, data: PaperData, d: pd.Timestamp, held: list[int]) -> tuple[dict, list[int]] | None:
    """Return (target weights by ticker, new held positions) or None if not ready."""
    rule = config.PRIMARY
    close = data.adj_close_upto(d)
    mom, elig, ready = latest_inputs(close, rule)
    if not ready:
        return None
    new_held = select_names(mom, elig, held, rule)
    tickers = list(rule.universe)
    w = {t: 0.0 for t in tickers}
    for j in new_held:
        w[tickers[j]] = rule.slot_weight
    if strategy == "C1_vol_overlay":
        sub = data.adj.subset([config.BENCHMARK])
        sub = type(sub)(sub.open.loc[:d], sub.high.loc[:d], sub.low.loc[:d], sub.close.loc[:d],
                        sub.cash_return.loc[:d])
        last = rv_mod.forecast_har_last(rv_mod.realized_variance(sub))
        if not np.isfinite(last):
            return None
        ann = math.sqrt(last * config.PERIODS_PER_YEAR)
        scale = math.floor(min(1.0, config.VOL_TARGET_ANNUAL / ann) / config.VOL_SCALE_STEP + 1e-9) * config.VOL_SCALE_STEP
        w = {t: v * scale for t, v in w.items()}
    elif strategy != "PRIMARY":
        raise ValueError(strategy)
    return w, new_held


# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------
@dataclass
class StopRules:
    """Pre-registered when the book is created, from backtest data before the start date only."""

    max_drawdown: float            # e.g. -0.25: halt if the book falls this far from its peak
    max_days_underwater: int       # halt if no new high for this many trading days
    max_exec_cost_bps: float       # halt if average execution cost per side exceeds this ...
    min_fills_for_cost_check: int = 20  # ... once at least this many fills exist
    action: str = "halt"           # "halt" stops new orders; positions are kept


@dataclass
class BookState:
    name: str
    strategy: str
    start: str
    initial_cash: float
    fractional: bool
    min_order_dollars: float
    cash_interest: bool
    stop: StopRules
    cash: float = 0.0
    positions: dict = field(default_factory=dict)          # ticker -> shares
    held_idx: list = field(default_factory=list)            # selection state (column positions)
    last_target: dict | None = None
    pending: list = field(default_factory=list)             # orders for the next open
    unsettled: list = field(default_factory=list)           # [settle_date, amount]
    funded_by_unsettled: dict = field(default_factory=dict)  # ticker -> settle date of the cash that paid for it
    last_date: str | None = None
    peak_equity: float = 0.0
    days_underwater: int = 0
    halted: bool = False
    halt_reasons: list = field(default_factory=list)
    good_faith_violations: list = field(default_factory=list)
    exec_cost_bps_sum: float = 0.0
    n_fills: int = 0

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=1, default=str)

    @classmethod
    def from_json(cls, text: str) -> "BookState":
        d = json.loads(text)
        d["stop"] = StopRules(**d["stop"])
        return cls(**d)


# ---------------------------------------------------------------------------
# The book
# ---------------------------------------------------------------------------
class PaperBook:
    FILES = ("orders.csv", "fills.csv", "equity.csv", "dividends.csv", "targets.csv", "alerts.log")

    def __init__(self, root: Path, state: BookState, costs: CostModel | None = None):
        self.root = Path(root)
        self.s = state
        self.costs = costs or CostModel()
        self.tax = TaxLedger()
        self._rebuild_tax()

    # -- persistence -------------------------------------------------------------
    @classmethod
    def create(cls, root: Path, name: str, strategy: str, start, stop: StopRules, initial_cash: float = 1000.0,
               fractional: bool = True, min_order_dollars: float = 1.0, cash_interest: bool = True,
               costs: CostModel | None = None) -> "PaperBook":
        if strategy not in STRATEGIES:
            raise ValueError(strategy)
        root = Path(root)
        if (root / "state.json").exists():
            raise FileExistsError(f"book already exists at {root}")
        root.mkdir(parents=True, exist_ok=True)
        st = BookState(name, strategy, str(pd.Timestamp(start).date()), initial_cash, fractional,
                       min_order_dollars, cash_interest, stop, cash=initial_cash, peak_equity=initial_cash)
        book = cls(root, st, costs)
        book.save()
        return book

    @classmethod
    def load(cls, root: Path, costs: CostModel | None = None) -> "PaperBook":
        root = Path(root)
        return cls(root, BookState.from_json((root / "state.json").read_text()), costs)

    def save(self) -> None:
        tmp = self.root / "state.json.tmp"
        tmp.write_text(self.s.to_json())
        tmp.replace(self.root / "state.json")   # atomic: a crash never leaves half a state file

    SCHEMAS = {
        "fills.csv": ["decision_date", "fill_date", "ticker", "side", "shares", "fill_price", "fees", "slippage_bps",
                      "decision_price", "status", "open", "exec_cost_bps", "delay_bps"],
        "orders.csv": ["decision_date", "ticker", "side", "shares", "type", "limit", "decision_price",
                       "target_weight", "status"],
    }

    def _append(self, fname: str, row: dict) -> None:
        path = self.root / fname
        new = not path.exists()
        df = pd.DataFrame([row])
        if fname in self.SCHEMAS:
            df = df.reindex(columns=self.SCHEMAS[fname])
        elif fname == "targets.csv" and not new:
            df = df.reindex(columns=pd.read_csv(path, nrows=0).columns)
        df.to_csv(path, mode="a", header=new, index=False)

    def _alert(self, d, msg: str) -> None:
        with (self.root / "alerts.log").open("a") as fh:
            fh.write(f"{pd.Timestamp(d).date()} {self.s.name}: {msg}\n")

    def _rebuild_tax(self) -> None:
        """Replay fills and dividends into a fresh tax ledger (the CSV logs are the source of truth)."""
        self.tax = TaxLedger()
        events = []
        if (self.root / "fills.csv").exists():
            for r in pd.read_csv(self.root / "fills.csv").to_dict("records"):
                if r.get("status") != "filled":
                    continue
                events.append((pd.Timestamp(r["fill_date"]), 0 if r["side"] == "sell" else 1, r))
        if (self.root / "dividends.csv").exists():
            for r in pd.read_csv(self.root / "dividends.csv").to_dict("records"):
                events.append((pd.Timestamp(r["date"]), 2, r))
        for d, kind, r in sorted(events, key=lambda e: (e[0], e[1])):
            if kind == 0:
                self.tax.sell(d, r["ticker"], r["shares"], r["fill_price"], r["fees"])
            elif kind == 1:
                self.tax.buy(d, r["ticker"], r["shares"], r["fill_price"], r["fees"])
            else:
                self.tax.dividend(d, r["ticker"], r["amount"])

    # -- helpers -----------------------------------------------------------------
    def equity(self, prices: pd.Series) -> float:
        return self.s.cash + sum(sh * float(prices[t]) for t, sh in self.s.positions.items())

    @staticmethod
    def _business_days_after(d: pd.Timestamp, n: int, index: pd.DatetimeIndex) -> pd.Timestamp:
        later = index[index > d]
        return later[n - 1] if len(later) >= n else d + pd.offsets.BDay(n)

    def _sigma_adv(self, data: PaperData, t: str, d: pd.Timestamp) -> tuple[float, float]:
        c = data.raw_close[t].loc[:d].iloc[-64:]
        sigma = float(np.log(c).diff().std()) if len(c) > 5 else 0.01
        adv = float((data.volume[t].loc[:d].iloc[-63:] * c.iloc[-63:]).mean()) if t in data.volume else float("nan")
        return sigma, adv

    # -- one trading day ------------------------------------------------------------
    def step(self, data: PaperData, d) -> dict:
        d = pd.Timestamp(d)
        if self.s.last_date is not None and d <= pd.Timestamp(self.s.last_date):
            return {"date": str(d.date()), "skipped": "already processed"}
        if d < pd.Timestamp(self.s.start):
            return {"date": str(d.date()), "skipped": "before start"}
        idx = data.index
        report = {"date": str(d.date()), "fills": 0, "missed": 0}

        # 1. open: fill pending orders, sells first
        orders = sorted(self.s.pending, key=lambda o: 0 if o["side"] == "sell" else 1)
        self.s.pending = []
        for o in orders:
            filled = self._fill(data, d, o, idx)
            report["fills" if filled else "missed"] += 1

        # 2. dividends on shares held into the ex-date
        for t, sh in list(self.s.positions.items()):
            dps = float(data.dividends[t].get(d, 0.0)) if t in data.dividends else 0.0
            if dps > 0 and sh > 0:
                amt = sh * dps
                self.s.cash += amt
                self.tax.dividend(d, t, amt)
                self._append("dividends.csv", {"date": str(d.date()), "ticker": t, "shares": sh,
                                               "per_share": dps, "amount": amt})

        # 3. settlement and cash yield
        self.s.unsettled = [[sd, a] for sd, a in self.s.unsettled if pd.Timestamp(sd) > d]
        self.s.funded_by_unsettled = {t: sd for t, sd in self.s.funded_by_unsettled.items() if pd.Timestamp(sd) > d}
        if self.s.cash_interest and self.s.last_date is not None:   # funded at the first close: no interest that day
            cr = data.adj.cash_return.get(d, 0.0)
            if np.isfinite(cr) and self.s.cash > 0:
                self.s.cash *= 1.0 + float(cr)

        # 4. close: mark to market
        px = data.raw_close.loc[d]
        eq = self.equity(px)
        if eq > self.s.peak_equity:
            self.s.peak_equity, self.s.days_underwater = eq, 0
        else:
            self.s.days_underwater += 1
        dd = eq / self.s.peak_equity - 1.0
        invested = eq - self.s.cash
        self._append("equity.csv", {"date": str(d.date()), "equity": eq, "cash": self.s.cash,
                                    "equity_weight": invested / eq if eq > 0 else 0.0, "drawdown": dd,
                                    "positions": json.dumps({t: round(s, 6) for t, s in self.s.positions.items()})})
        report.update(equity=eq, drawdown=dd)

        # 5. pre-registered stop rules
        self._check_stops(d, dd)

        # 6. decide at the close for the next open
        if not self.s.halted:
            dec = decide(self.s.strategy, data, d, list(self.s.held_idx))
            if dec is not None:
                target, held = dec
                self.s.held_idx = held
                if self.s.last_target is None or any(abs(target[t] - self.s.last_target.get(t, 0.0)) > 1e-12
                                                     for t in target):
                    self._make_orders(d, target, px, eq)
                    self.s.last_target = target
                    self._append("targets.csv", {"decision_date": str(d.date()), **target})
        report["pending"] = len(self.s.pending)
        self.s.last_date = str(d.date())
        return report

    def _check_stops(self, d, dd: float) -> None:
        rules, reasons = self.s.stop, []
        if dd <= rules.max_drawdown:
            reasons.append(f"drawdown {dd:.1%} breached the {rules.max_drawdown:.1%} limit")
        if self.s.days_underwater > rules.max_days_underwater:
            reasons.append(f"{self.s.days_underwater} days under water > {rules.max_days_underwater}")
        if self.s.n_fills >= rules.min_fills_for_cost_check:
            avg = self.s.exec_cost_bps_sum / self.s.n_fills
            if avg > rules.max_exec_cost_bps:
                reasons.append(f"average execution cost {avg:.2f} bp/side > {rules.max_exec_cost_bps} bp")
        if reasons and not self.s.halted:
            self.s.halted = True
            self.s.halt_reasons = reasons
            self.s.pending = []
            for r in reasons:
                self._alert(d, "STOP RULE: " + r)

    def _make_orders(self, d, target: dict, px: pd.Series, eq: float) -> None:
        for t, w in target.items():
            price = float(px[t])
            cur = self.s.positions.get(t, 0.0)
            want = w * eq / price
            if not self.s.fractional:
                want = math.floor(want + 1e-9)
            delta = want - cur
            if w == 0.0:
                delta = -cur                      # close fully
            if abs(delta) * price < self.s.min_order_dollars and not (w == 0.0 and cur > 0):
                continue
            if abs(delta) < 1e-9:
                continue
            self.s.pending.append({"decision_date": str(pd.Timestamp(d).date()), "ticker": t,
                                   "side": "buy" if delta > 0 else "sell", "shares": abs(delta),
                                   "type": "market", "limit": None, "decision_price": price, "target_weight": w})
            self._append("orders.csv", {**self.s.pending[-1], "status": "submitted"})

    def _fill(self, data: PaperData, d, o: dict, idx) -> bool:
        t = o["ticker"]
        op = float(data.raw_open.at[d, t])
        if not np.isfinite(op):
            self._alert(d, f"no open for {t}; order missed")
            return False
        side = o["side"]
        shares = float(o["shares"])
        if o.get("type") == "limit" and o.get("limit") is not None:
            lim = float(o["limit"])
            low, high = float(data.raw_low.at[d, t]), float(data.raw_high.at[d, t])
            through = (op <= lim or low < lim) if side == "buy" else (op >= lim or high > lim)
            if not through:
                self._append("fills.csv", {**self._fill_row(o, d, float("nan"), 0, 0, 0.0), "status": "missed"})
                return False
            base = min(op, lim) if side == "buy" else max(op, lim)
        else:
            base = op
        sigma, adv = self._sigma_adv(data, t, d - pd.Timedelta(days=1))
        slip = self.costs.price_slippage(t, shares * base, adv, sigma)
        price = base * (1 + slip) if side == "buy" else base * (1 - slip)
        if side == "sell":
            shares = min(shares, self.s.positions.get(t, 0.0))
            if shares <= 1e-12:
                return False
            fees = self.costs.regulatory_fees("sell", shares * price, shares, d)
            proceeds = shares * price - fees
            self.s.cash += proceeds
            settle = self._business_days_after(d, settlement_days(d), idx)
            self.s.unsettled.append([str(settle.date()), proceeds])
            if t in self.s.funded_by_unsettled and pd.Timestamp(self.s.funded_by_unsettled[t]) > d:
                self.s.good_faith_violations.append({"date": str(d.date()), "ticker": t})
                self._alert(d, f"good-faith violation: sold {t} bought with unsettled funds")
            self.tax.sell(d, t, shares, price, fees)
            left = self.s.positions.get(t, 0.0) - shares
            if left <= 1e-9:
                self.s.positions.pop(t, None)
            else:
                self.s.positions[t] = left
        else:
            fees = self.costs.regulatory_fees("buy", shares * price, shares, d)
            cost = shares * price + fees
            if cost > self.s.cash:                       # never borrow: shrink the order
                shares = max((self.s.cash - fees) / price, 0.0)
                if not self.s.fractional:
                    shares = math.floor(shares)
                cost = shares * price + fees
            if shares * price < self.s.min_order_dollars:
                self._append("fills.csv", {**self._fill_row(o, d, price, 0, fees, slip), "status": "missed"})
                return False
            unsettled_cash = sum(a for sd, a in self.s.unsettled if pd.Timestamp(sd) > d)
            settled_cash = self.s.cash - unsettled_cash
            if cost > settled_cash + 1e-9:
                later = max((pd.Timestamp(sd) for sd, a in self.s.unsettled if pd.Timestamp(sd) > d), default=d)
                self.s.funded_by_unsettled[t] = str(later.date())
            self.s.cash -= cost
            self.s.positions[t] = self.s.positions.get(t, 0.0) + shares
            self.tax.buy(d, t, shares, price, fees)
        exec_bps = (price / base - 1) * 1e4 * (1 if side == "buy" else -1) + fees / (shares * price) * 1e4
        self.s.exec_cost_bps_sum += exec_bps
        self.s.n_fills += 1
        self._append("fills.csv", {**self._fill_row(o, d, price, shares, fees, slip), "status": "filled",
                                   "open": op, "exec_cost_bps": exec_bps,
                                   "delay_bps": (op / o["decision_price"] - 1) * 1e4 * (1 if side == "buy" else -1)})
        return True

    @staticmethod
    def _fill_row(o, d, price, shares, fees, slip) -> dict:
        return {"decision_date": o["decision_date"], "fill_date": str(pd.Timestamp(d).date()), "ticker": o["ticker"],
                "side": o["side"], "shares": shares, "fill_price": price, "fees": fees,
                "slippage_bps": slip * 1e4, "decision_price": o["decision_price"]}

    # -- reporting -------------------------------------------------------------------
    def equity_curve(self) -> pd.DataFrame:
        p = self.root / "equity.csv"
        return pd.read_csv(p, parse_dates=["date"]).set_index("date") if p.exists() else pd.DataFrame()

    def targets(self) -> pd.DataFrame:
        """Decided target weights, one row per decision day, forward-filled (decision-date index)."""
        p = self.root / "targets.csv"
        if not p.exists():
            return pd.DataFrame()
        t = pd.read_csv(p, parse_dates=["decision_date"]).set_index("decision_date")
        return t

    def fills(self) -> pd.DataFrame:
        p = self.root / "fills.csv"
        return pd.read_csv(p) if p.exists() else pd.DataFrame()
