"""Budget: plan by level, confirmed vs still to pay, limits, cheaper swaps, currency."""
from __future__ import annotations

import json
import math
from dataclasses import dataclass

from fravel.core.dates import day_count, nights
from fravel.core.legs import chosen_index, leg_options
from fravel.data_loader import ref
from fravel.models import Item, TripBundle

CATEGORIES = [("flights", "Flights"), ("stay", "Stays"), ("transport", "Transport"), ("food", "Food"), ("activities", "Activities"), ("other", "Other")]
LEVELS = [("save", "Save money"), ("balanced", "Balanced"), ("comfort", "Comfort first")]
EXTRAS = [  # optional extras, € per person (ESTIMATED)
    ("insurance", "Travel insurance", 40.0, None),
    ("esim", "Mobile data (eSIM) for the trip", 15.0, None),
    ("luggage", "Luggage forwarding, one bag per city change", 15.0, "Japan"),
    ("tour", "One guided day tour", 60.0, None),
]
STAY_OPTIONS = {  # three options per city (what to look for), priced from the level's room cost
    "save": ("Hostel or simple business hotel", "Small rooms, shared spaces, near a station"),
    "balanced": ("3-star hotel near transport", "Private bathroom, breakfast often available"),
    "comfort": ("4–5-star hotel or ryokan", "Bigger rooms, onsen or pool, more service"),
}


def fx_rates(b: TripBundle) -> dict[str, float]:
    rates = dict(ref().rates.rates)
    try:
        rates.update({k: float(v) for k, v in json.loads(b.trip.fx_overrides or "{}").items() if float(v) > 0})
    except (ValueError, TypeError):
        pass
    return rates


def convert(amount: float, cur_from: str, cur_to: str, rates: dict[str, float]) -> float:
    """Convert via EUR. Unknown currencies are treated as EUR."""
    if cur_from == cur_to:
        return float(amount)
    eur = float(amount) / rates.get(cur_from, 1.0)
    return eur * rates.get(cur_to, 1.0)


def to_eur(amount: float | None, cur: str | None, b: TripBundle) -> float:
    return convert(amount or 0.0, cur or "EUR", "EUR", fx_rates(b))


def rooms(b: TripBundle) -> int:
    return max(1, math.ceil(b.people / 2))


def stay_level(b: TripBundle, it: Item | None) -> str:
    return it.option_key if it and it.option_key in STAY_OPTIONS else b.trip.budget_level


def stay_cost(b: TripBundle, city_nights: int, level: str) -> float:
    """Total for one city's stay for the whole group, in EUR."""
    return ref().costs(b.trip.destination, level).room * city_nights * rooms(b)


@dataclass
class Plan:
    per: dict[str, float]  # € per person by category
    pp: float
    group: float
    people: int


def plan(b: TripBundle, level: str | None = None, use_overrides: bool = True) -> Plan:
    """Estimated cost per person and for the group. `level` forces one level everywhere (for comparisons)."""
    lv = level or b.trip.budget_level
    c = ref().costs(b.trip.destination, lv)
    ppl = b.people
    d = ref().dest(b.trip.destination)
    flights = d.flight_pp_eur if d else ref().other.flight_pp_eur
    stays = {i.stop_id: i for i in b.items if i.kind == "stay"}
    stay_total = sum(stay_cost(b, s.nights, level or stay_level(b, stays.get(s.id))) for s in b.stops)
    travel = sum(to_eur(i.price, i.currency, b) for i in b.items if i.kind == "travel")
    acts = sum(to_eur(i.price, i.currency, b) for i in b.items if i.kind == "activity")
    days = max(1, day_count(b))
    per = {"flights": flights, "stay": stay_total / ppl, "transport": c.local * days + travel, "food": c.food * days,
           "activities": max(acts, c.act * 0.5 * nights(b)), "other": 0.0}
    extras = chosen_extras(b)
    per["other"] = (per["stay"] + per["transport"] + per["food"] + per["activities"]) * 0.08 + sum(e[2] for e in extras)
    if use_overrides:
        try:
            for k, v in json.loads(b.trip.budget_overrides or "{}").items():
                if k in per and float(v) >= 0:
                    per[k] = float(v)
        except (ValueError, TypeError):
            pass
    per = {k: round(v, 2) for k, v in per.items()}
    pp = round(sum(per.values()), 2)
    return Plan(per, pp, round(pp * ppl, 2), ppl)


def chosen_extras(b: TripBundle) -> list[tuple[str, str, float, str | None]]:
    try:
        ids = set(json.loads(b.trip.extras or "[]"))
    except ValueError:
        ids = set()
    return [e for e in available_extras(b) if e[0] in ids]


def available_extras(b: TripBundle) -> list[tuple[str, str, float, str | None]]:
    return [e for e in EXTRAS if e[3] in (None, b.trip.destination)]


def confirmed(b: TripBundle) -> float:
    """Booked prices plus costs logged, for the whole group, in EUR."""
    booked = sum(to_eur(i.price, i.currency, b) for i in b.items if i.status == "booked" and i.price and i.kind in ("stay", "travel", "flight", "insurance", "activity"))
    spent = sum(to_eur(e.amount, e.currency, b) for e in b.expenses)
    return round(booked + spent, 2)


def still_to_pay(b: TripBundle) -> float:
    return round(max(0.0, plan(b).group - confirmed(b)), 2)


def levels_compared(b: TripBundle) -> list[tuple[str, str, float, float]]:
    """(level, label, € per person, € group) for save, balanced and comfort."""
    out = []
    for k, label in LEVELS:
        p = plan(b, level=k, use_overrides=False)
        out.append((k, label, p.pp, p.group))
    return out


@dataclass
class LimitCheck:
    over: bool
    diff_pp: float  # positive: over by; negative: to spare


def limit_check(b: TripBundle) -> LimitCheck | None:
    if not b.trip.max_pp_eur:
        return None
    pp = plan(b).pp
    return LimitCheck(pp > b.trip.max_pp_eur, round(pp - b.trip.max_pp_eur, 2))


@dataclass
class Swap:
    kind: str  # "leg" | "stay"
    text: str
    save_group: float
    stop_order: int
    option: str  # leg index or stay level


def cheaper_swaps(b: TripBundle) -> list[Swap]:
    """Cheaper journeys and stays than the ones chosen, with the saving for the whole group."""
    out: list[Swap] = []
    stops = b.ordered_stops()
    for so in range(1, len(stops)):
        opts = leg_options(b.trip.destination, stops[so - 1].city, stops[so].city)
        ch = chosen_index(b, so)
        cheaper = sorted([(i, o) for i, o in enumerate(opts) if o.eur < opts[ch].eur], key=lambda p: p[1].eur)
        if cheaper:
            i, o = cheaper[0]
            out.append(Swap("leg", f"{stops[so - 1].city} → {stops[so].city}: {o.name} instead of {opts[ch].name}", round((opts[ch].eur - o.eur) * b.people, 2), so, str(i)))
    stays = {i.stop_id: i for i in b.items if i.kind == "stay"}
    order = ["save", "balanced", "comfort"]
    for so, s in enumerate(stops):
        it = stays.get(s.id)
        if it and it.status == "booked":
            continue
        lv = stay_level(b, it)
        if order.index(lv) > 0:
            lower = order[order.index(lv) - 1]
            save = stay_cost(b, s.nights, lv) - stay_cost(b, s.nights, lower)
            if save > 0:
                out.append(Swap("stay", f"{s.city}: {STAY_OPTIONS[lower][0]} instead of {STAY_OPTIONS[lv][0]}", round(save, 2), so, lower))
    return sorted(out, key=lambda s: -s.save_group)


def per_traveller(b: TripBundle) -> list[tuple[str, float, float]]:
    """(nickname, paid so far, share so far) in EUR."""
    from fravel.core.settle import shares

    paid: dict[str, float] = {t.id: 0.0 for t in b.travellers}
    for e in b.expenses:
        paid[e.paid_by] = paid.get(e.paid_by, 0.0) + to_eur(e.amount, e.currency, b)
    sh = shares(b)
    return [(t.nickname, round(paid.get(t.id, 0.0), 2), round(sh.get(t.id, 0.0), 2)) for t in b.travellers]


@dataclass
class StayOption:
    level: str
    title: str
    sub: str
    group_eur: float
    recommended: bool
    fits: bool | None  # None when no limit is set


def stay_options(b: TripBundle, stop_id: str) -> list[StayOption]:
    """The three stay levels for one city: group price, the recommended one (the trip's level) and whether each keeps the trip within the limit."""
    stop = next(s for s in b.stops if s.id == stop_id)
    it = next((i for i in b.items if i.kind == "stay" and i.stop_id == stop_id), None)
    out = []
    for lv, (title, sub) in STAY_OPTIONS.items():
        fits = None
        if b.trip.max_pp_eur and it is not None:
            old = it.option_key
            it.option_key = lv
            fits = plan(b).pp <= b.trip.max_pp_eur
            it.option_key = old
        out.append(StayOption(lv, title, sub, round(stay_cost(b, stop.nights, lv), 2), lv == b.trip.budget_level, fits))
    return out


def stays_booked(b: TripBundle) -> tuple[int, int]:
    stays = [i for i in b.items if i.kind == "stay"]
    return sum(1 for i in stays if i.status == "booked"), len(stays)
