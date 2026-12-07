"""Transport options between cities, choosing one, and the JR Pass check."""
from __future__ import annotations

import math
from dataclasses import dataclass

from fravel.core.dates import add_days, from_min, stop_start_index, to_min
from fravel.data_loader import LegOption, ref
from fravel.models import Item, TripBundle

JR_PASS_ONLINE = {7: 50000, 14: 80000, 21: 100000}  # source: jrpass (online price)
JR_PASS_AGENT = {7: 53000, 14: 84000, 21: 105000}  # overseas agents since 1 Oct 2026 (source: jrpass)
NON_JR_CITIES = {"Hakone"}  # Odakyu, not JR


def leg_options(dest: str, a: str, b: str) -> list[LegOption]:
    """Options for travelling a→b (either direction); a single estimated option when we have no data."""
    d = ref().dest(dest)
    if d:
        opts = d.legs.get(f"{a}|{b}") or d.legs.get(f"{b}|{a}")
        if opts:
            return list(opts)
    return [LegOption(name="Train or bus", mode="train", hours=3, changes=0, eur=40, comfort=3, recommended=True, note="Check local operators.")]


def recommended_index(opts: list[LegOption]) -> int:
    return next((i for i, o in enumerate(opts) if o.recommended), 0)


SORTS = {
    "recommended": lambda o: (not o.recommended, o.eur),
    "price": lambda o: o.eur,
    "time": lambda o: o.hours,
    "comfort": lambda o: -o.comfort,
}


def sorted_options(opts: list[LegOption], by: str = "recommended") -> list[tuple[int, LegOption]]:
    key = SORTS.get(by, SORTS["recommended"])
    return sorted(enumerate(opts), key=lambda p: key(p[1]))


def travel_item(b: TripBundle, stop_order: int) -> Item | None:
    """The travel item that brings you into stop number `stop_order` (1-based order > 0)."""
    stops = b.ordered_stops()
    if stop_order <= 0 or stop_order >= len(stops):
        return None
    di = stop_start_index(b, stop_order)
    return next((i for i in b.items if i.kind == "travel" and i.day_index == di and i.stop_id == stops[stop_order].id), None)


def chosen_index(b: TripBundle, stop_order: int) -> int:
    stops = b.ordered_stops()
    opts = leg_options(b.trip.destination, stops[stop_order - 1].city, stops[stop_order].city)
    it = travel_item(b, stop_order)
    if it and it.option_key is not None and it.option_key.isdigit() and int(it.option_key) < len(opts):
        return int(it.option_key)
    return recommended_index(opts)


def chosen_leg(b: TripBundle, stop_order: int) -> LegOption:
    stops = b.ordered_stops()
    return leg_options(b.trip.destination, stops[stop_order - 1].city, stops[stop_order].city)[chosen_index(b, stop_order)]


def leg_title(o: LegOption, a: str, b: str) -> str:
    return f"{o.name}: {a} → {b}"


def apply_leg(b: TripBundle, stop_order: int, index: int) -> Item:
    """Choose option `index` for the journey into stop `stop_order`; rewrites that day's travel item (title, cost, end time)."""
    stops = b.ordered_stops()
    opts = leg_options(b.trip.destination, stops[stop_order - 1].city, stops[stop_order].city)
    o = opts[index]
    it = travel_item(b, stop_order)
    if it is None:
        it = Item(trip_id=b.trip.id, stop_id=stops[stop_order].id, day_index=stop_start_index(b, stop_order), kind="travel", start="10:00")
        b.items.append(it)
    start = to_min(it.start) if it.start else 600
    it.title = leg_title(o, stops[stop_order - 1].city, stops[stop_order].city)
    it.price = o.eur
    it.currency = "EUR"
    it.end = from_min(start + round(o.hours * 60))
    it.option_key = str(index)
    it.trust = "ESTIMATED"
    it.note = o.note or None
    it.step_free = o.step_free
    return it


@dataclass
class JrVerdict:
    legs: list[tuple[str, str, int]]  # (from, to, yen)
    total_yen: int
    days: int
    pass_yen: int
    agent_yen: int
    worth_it: bool


def jr_pass_check(b: TripBundle) -> JrVerdict | None:
    """Compare the trip's JR train journeys (per person) with the Japan Rail Pass."""
    if b.trip.destination != "Japan" or not b.trip.start_date:
        return None
    stops = b.ordered_stops()
    rate = ref().rates.rates.get("JPY", 174.37)
    legs: list[tuple[str, str, int]] = []
    dates = []
    for i in range(1, len(stops)):
        a, c = stops[i - 1].city, stops[i].city
        o = chosen_leg(b, i)
        if o.mode == "train" and a not in NON_JR_CITIES and c not in NON_JR_CITIES:
            legs.append((a, c, int(round(o.eur * rate / 100.0) * 100)))
            dates.append(add_days(b.trip.start_date, stop_start_index(b, i)))
    if not legs:
        return JrVerdict([], 0, 0, 0, 0, False)
    span = (dates[-1] - dates[0]).days + 1
    days = 7 if span <= 7 else 14 if span <= 14 else 21
    total = sum(y for _, _, y in legs)
    return JrVerdict(legs, total, days, JR_PASS_ONLINE[days], JR_PASS_AGENT[days], total > JR_PASS_ONLINE[days])


def hours_text(h: float) -> str:
    whole = math.floor(h)
    mins = round((h - whole) * 60)
    return f"{whole} h {mins} min" if whole and mins else f"{whole} h" if whole else f"{mins} min"
