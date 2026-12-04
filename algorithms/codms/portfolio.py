"""Path-dependent selection, weights, and one-day accounting.

Selection is deliberately a small state machine so a reviewer can read the
order of operations: risk exit, minimum hold, then a momentum buffer.
"""

from __future__ import annotations

from typing import Mapping

import numpy as np

CASH = "CASH"


def choose_names(
    current: tuple[str, ...],
    entry_index: Mapping[str, int],
    t: int,
    eligible_best_first: tuple[str, ...],
    score: Mapping[str, float],
    *,
    top_k: int,
    min_hold: int,
    buffer: float,
) -> tuple[str, ...]:
    """Pick up to ``top_k`` names. Higher ``score`` is better.

    A held name that is no longer eligible is sold even inside the minimum
    hold. A held name that is still eligible cannot be replaced until it has
    been held ``min_hold`` sessions. After that, a new name replaces it only
    by beating its score by ``buffer``.
    """

    eligible = set(eligible_best_first)
    locked: list[str] = []
    unlocked: list[str] = []
    for name in current:
        if name not in eligible or name not in score:
            continue
        age = t - entry_index.get(name, t)
        if age < min_hold:
            locked.append(name)
        else:
            unlocked.append(name)

    locked_sorted = sorted(locked, key=lambda name: score[name], reverse=True)[:top_k]
    chosen: list[str] = list(locked_sorted)
    incumbents = sorted(unlocked, key=lambda name: score[name], reverse=True)
    outsiders = [name for name in eligible_best_first if name not in chosen and name not in incumbents]

    while len(chosen) < top_k and (incumbents or outsiders):
        incumbent = incumbents[0] if incumbents else None
        outsider = outsiders[0] if outsiders else None
        if incumbent is None:
            chosen.append(outsider)  # type: ignore[arg-type]
            outsiders.pop(0)
            continue
        if outsider is None:
            chosen.append(incumbent)
            incumbents.pop(0)
            continue
        if score[outsider] > score[incumbent] + buffer:
            chosen.append(outsider)
            outsiders.pop(0)
            continue
        chosen.append(incumbent)
        incumbents.pop(0)

    return tuple(chosen)


def target_weights(
    names: tuple[str, ...],
    equity_budget: float,
    max_name_weight: float,
) -> dict[str, float]:
    """Long-only weights. No name exceeds ``max_name_weight``. Remainder is cash.

    The equity sleeve is ``equity_budget`` of the account, split equally, then
    capped. Scale-up above 1 is impossible because the budget is clipped.
    """

    budget = float(np.clip(equity_budget, 0.0, 1.0))
    if not names or budget == 0.0:
        return {CASH: 1.0}
    raw = budget / len(names)
    weight = min(raw, max_name_weight)
    weights = {name: weight for name in names}
    weights[CASH] = 1.0 - weight * len(names)
    return weights


def update_budget(previous: float | None, proposed: float, band: float, names_changed: bool) -> float:
    """Ignore small vol-scale changes so the book does not trade every wiggle."""

    if previous is None or names_changed or abs(proposed - previous) >= band:
        return proposed
    return previous


def one_way_turnover(old: Mapping[str, float], new: Mapping[str, float]) -> float:
    keys = set(old) | set(new)
    return 0.5 * sum(abs(new.get(key, 0.0) - old.get(key, 0.0)) for key in keys)


def account_day(
    gap: Mapping[str, float],
    intra: Mapping[str, float],
    overnight: Mapping[str, float],
    new: Mapping[str, float],
    cost_per_side: float,
) -> tuple[float, float]:
    """Close-to-close return of one session, and the cost charged at the open.

    The book held overnight earns the gap from the prior close to the open.
    The rebalance happens at the open. The new book earns the open-to-close
    move. Cost is ``2 * one_way_turnover * cost_per_side``, charged on
    post-gap wealth, because one-way turnover of 1.0 means selling the whole
    book and buying a different one.
    """

    gap_return = _weighted(overnight, gap)
    traded = one_way_turnover(overnight, new)
    cost = traded * 2.0 * cost_per_side
    intra_return = _weighted(new, intra)
    gross = (1.0 + gap_return) * (1.0 - cost) * (1.0 + intra_return) - 1.0
    return gross, cost


def _weighted(weights: Mapping[str, float], returns: Mapping[str, float]) -> float:
    total = 0.0
    for name, weight in weights.items():
        value = returns.get(name)
        if value is None or not np.isfinite(value):
            if weight != 0.0:
                raise ValueError(f"missing return for held asset {name}")
            continue
        total += weight * float(value)
    return total
