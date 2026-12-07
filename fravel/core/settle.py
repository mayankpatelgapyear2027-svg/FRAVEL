"""Splitting costs: balances and the fewest transfers to settle up."""
from __future__ import annotations

from fravel.models import TripBundle


def _split_ids(b: TripBundle, raw: str) -> list[str]:
    ids = [x for x in (raw or "").split(",") if x]
    valid = {t.id for t in b.travellers}
    ids = [x for x in ids if x in valid]
    return ids or [t.id for t in b.travellers]


def shares(b: TripBundle) -> dict[str, float]:
    """What each traveller has consumed (their share of every expense), in EUR."""
    from fravel.core.budget import to_eur

    out = {t.id: 0.0 for t in b.travellers}
    for e in b.expenses:
        ids = _split_ids(b, e.split_between)
        part = to_eur(e.amount, e.currency, b) / len(ids)
        for i in ids:
            out[i] = out.get(i, 0.0) + part
    return out


def balances(b: TripBundle) -> dict[str, float]:
    """Paid minus share, per traveller (positive: is owed money). Sums to zero."""
    from fravel.core.budget import to_eur

    bal = {t.id: 0.0 for t in b.travellers}
    for e in b.expenses:
        bal[e.paid_by] = bal.get(e.paid_by, 0.0) + to_eur(e.amount, e.currency, b)
    for tid, s in shares(b).items():
        bal[tid] = bal.get(tid, 0.0) - s
    return {k: round(v, 2) for k, v in bal.items()}


def settle(bal: dict[str, float]) -> list[tuple[str, str, float]]:
    """Fewest transfers (greedy): list of (from, to, amount), amounts rounded to cents."""
    debtors: list[tuple[str, float]] = sorted(((k, -v) for k, v in bal.items() if v < -0.005), key=lambda x: -x[1])
    creditors: list[tuple[str, float]] = sorted(((k, v) for k, v in bal.items() if v > 0.005), key=lambda x: -x[1])
    owe = [v for _, v in debtors]
    due = [v for _, v in creditors]
    out: list[tuple[str, str, float]] = []
    i = j = 0
    while i < len(debtors) and j < len(creditors):
        amt = round(min(owe[i], due[j]), 2)
        if amt > 0:
            out.append((debtors[i][0], creditors[j][0], amt))
        owe[i] -= amt
        due[j] -= amt
        if owe[i] <= 0.005:
            i += 1
        if due[j] <= 0.005:
            j += 1
    return out


def settle_text(b: TripBundle, moves: list[tuple[str, str, float]], fmt) -> str:
    """Plain text for the group chat."""
    def name(tid: str) -> str:
        t = b.traveller(tid)
        return t.nickname if t else "?"
    if not moves:
        return "All settled: nobody owes anything."
    return "\n".join(f"{name(f)} → {name(t)}: {fmt(a)}" for f, t, a in moves)
