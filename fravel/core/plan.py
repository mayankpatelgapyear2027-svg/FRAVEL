"""Building the day plan, pace checks, Plan B and swaps (pure logic)."""
from __future__ import annotations

from dataclasses import dataclass, field

from fravel.core.dates import day_count, from_min, stop_start_index, to_min
from fravel.core.legs import apply_leg, leg_options, recommended_index, sorted_options
from fravel.data_loader import ActivityRef, FoodRef, LegOption, ref
from fravel.models import Item, TripBundle

SLOTS = {  # (start, minutes) for activities on a full day; 30+ minute buffers between them
    "relaxed": [("10:00", 120), ("15:00", 120)],
    "balanced": [("09:30", 120), ("12:30", 120), ("15:30", 120)],
    "packed": [("09:00", 120), ("11:30", 120), ("14:30", 120), ("17:00", 90)],
}
DINNER = ("19:30", 90)
BUFFER_MIN = 30
TIGHT_MIN = 8 * 60

DIET_RULES = {
    "vegetarian": lambda f: ("ok", "Fits vegetarian") if "v" in f else ("ask", "Ask for a vegetarian version") if "a" in f else ("no", "Not vegetarian as served"),
    "halal": lambda f: ("no", "Usually has pork") if "k" in f else ("ask", "Ask if halal"),
    "nuts": lambda f: ("no", "Often has peanuts") if "p" in f else ("ask", "Ask about nuts"),
    "gluten": lambda f: ("no", "Contains wheat") if "w" in f else ("ask", "Ask about soy sauce"),
}


def diet_fit(flags: str, diet: str | None) -> tuple[str, str] | None:
    """('ok'|'ask'|'no', label) for a dish, given the trip's food need."""
    rule = DIET_RULES.get(diet or "")
    return rule(flags) if rule else None


MORNING_HINTS = ("sunrise", "dawn", "breakfast", "morning")
EVENING_HINTS = ("dusk", "sunset", "evening", "night", "bar", "fire show", "lantern", "alleys", "rooftop")


def time_hint(name: str) -> int:
    """-1 for morning-only, 1 for evening, 0 for any time."""
    low = name.lower()
    return -1 if any(h in low for h in MORNING_HINTS) else 1 if any(h in low for h in EVENING_HINTS) else 0


def _score(a: ActivityRef, interests: set[str]) -> int:
    return sum(1 for c in a.tags if c in interests) * 2


def _fit_slots(picks: list[ActivityRef], slots: list[tuple[str, int]]) -> list[tuple[ActivityRef, tuple[str, int]]]:
    """Put morning activities in morning slots and evening ones last."""
    ordered = sorted(picks, key=lambda a: time_hint(a.name))
    return list(zip(ordered, slots, strict=False))


def _pick(pool: list[ActivityRef], used: set[str], n: int, interests: set[str], step_free: bool) -> list[ActivityRef]:
    cands = [a for a in pool if a.name not in used and (a.step_free or not step_free)]
    cands.sort(key=lambda a: -_score(a, interests))
    out = cands[:n]
    used.update(a.name for a in out)
    return out


SPARES = 2  # places held back per city for rain plans and swaps


def reserve_spares(acts: list[ActivityRef], interests: set[str]) -> list[ActivityRef]:
    """The activities the planner may use: holds back SPARES places (indoor first, least matching first)."""
    ranked = sorted(acts, key=lambda a: (not a.indoor, _score(a, interests)))
    spare = {a.name for a in ranked[:SPARES]}
    return [a for a in acts if a.name not in spare]


def _food_pick(foods: list[FoodRef], used: set[str], diet: str | None) -> FoodRef | None:
    order = {"ok": 0, "ask": 1, "no": 2}
    cands = [f for f in foods if f.name not in used]
    if not cands:
        return None
    cands.sort(key=lambda f: order[(diet_fit(f.flags, diet) or ("ask", ""))[0]])
    used.add(cands[0].name)
    return cands[0]


def _act_item(b: TripBundle, stop_id: str, di: int, a: ActivityRef, start: str, minutes: int, city: str) -> Item:
    return Item(trip_id=b.trip.id, stop_id=stop_id, day_index=di, kind="activity", title=a.name, start=start, end=from_min(to_min(start) + minutes),
                trust="ESTIMATED", price=a.cost_eur, currency="EUR", note=a.note or None, place=f"{a.name}, {city}", step_free=a.step_free, indoor=a.indoor)


def _food_item(b: TripBundle, stop_id: str, di: int, f: FoodRef, start: str, minutes: int, city: str) -> Item:
    return Item(trip_id=b.trip.id, stop_id=stop_id, day_index=di, kind="food", title=f.name, start=start, end=from_min(to_min(start) + minutes),
                trust="ESTIMATED", note=f.note or None, place=f"{f.name}, {city}", option_key=f.flags)


def build_days(b: TripBundle) -> None:
    """Replace the trip's day items with a fresh template plan (keeps to-dos, stays, bookings and expenses)."""
    b.items = [i for i in b.items if i.day_index is None or i.kind in ("stay", "todo", "insurance")]
    stops = b.ordered_stops()
    if not stops:
        return
    interests = set((b.trip.interests or "").replace(",", ""))
    used: set[str] = set()
    used_food: set[str] = set()
    slots = SLOTS.get(b.trip.pace, SLOTS["balanced"])
    di = 0
    for so, s in enumerate(stops):
        city_ref = ref().city(b.trip.destination, s.city)
        pool = reserve_spares(city_ref.activities, interests) if city_ref else []
        foods = city_ref.food if city_ref else []
        for n in range(s.nights):
            if not city_ref:
                b.items.append(Item(trip_id=b.trip.id, stop_id=s.id, day_index=di, kind="activity", title=f"Explore {s.city}", start="10:00", end="12:00", trust="PENDING", place=s.city))
            elif so == 0 and n == 0:
                b.items.append(Item(trip_id=b.trip.id, stop_id=s.id, day_index=di, kind="logistics", title=f"Arrive in {s.city}; transfer to your stay",
                                    start="14:00", end="15:30", trust="PENDING", status="to_book"))
                if b.trip.long_flight:
                    light = _pick([a for a in pool if a.cost_eur <= 10 and time_hint(a.name) >= 0] or pool, used, 1, interests, b.trip.step_free)
                    for a in light:
                        it = _act_item(b, s.id, di, a, "17:30", 90, s.city)
                        it.note = "Keep the first evening light: you will be tired after a long flight."
                        b.items.append(it)
                else:
                    for a, (st, m) in zip(_pick(pool, used, 1, interests, b.trip.step_free), [("16:30", 120)], strict=False):
                        b.items.append(_act_item(b, s.id, di, a, st, m, s.city))
                    f = _food_pick(foods, used_food, b.trip.food_need)
                    if f:
                        b.items.append(_food_item(b, s.id, di, f, *DINNER, s.city))
            else:
                free_from = 0
                if n == 0 and so > 0:
                    opts = leg_options(b.trip.destination, stops[so - 1].city, s.city)
                    b.items.append(Item(trip_id=b.trip.id, stop_id=s.id, day_index=di, kind="travel", start="10:00"))
                    leg = apply_leg(b, so, recommended_index(opts))
                    free_from = to_min(leg.end) + BUFFER_MIN + 60  # check in and settle
                day_slots = [(st, m) for st, m in slots if to_min(st) >= free_from]
                day_pool = pool if not free_from or to_min(day_slots[0][0] if day_slots else "23:00") < 600 else [a for a in pool if time_hint(a.name) >= 0]
                for a, (st, m) in _fit_slots(_pick(day_pool, used, len(day_slots), interests, b.trip.step_free), day_slots):
                    b.items.append(_act_item(b, s.id, di, a, st, m, s.city))
                f = _food_pick(foods, used_food, b.trip.food_need)
                if f:
                    b.items.append(_food_item(b, s.id, di, f, *DINNER, s.city))
            di += 1
    last = stops[-1]
    b.items.append(Item(trip_id=b.trip.id, stop_id=last.id, day_index=di, kind="logistics", title="Check out and head to the airport", start="10:00", end="12:00", trust="PENDING"))
    ensure_stays(b)


def ensure_stays(b: TripBundle) -> None:
    """One stay item per stop (status and chosen option are kept if they exist)."""
    have = {i.stop_id for i in b.items if i.kind == "stay"}
    for so, s in enumerate(b.ordered_stops()):
        if s.id not in have:
            b.items.append(Item(trip_id=b.trip.id, stop_id=s.id, day_index=stop_start_index(b, so), kind="stay", title=f"Stay in {s.city}",
                                trust="ESTIMATED", option_key=b.trip.budget_level, status="to_book"))


def item_minutes(i: Item) -> int:
    if i.start and i.end:
        return max(0, to_min(i.end) - to_min(i.start))
    return 0


def pace_warnings(items: list[Item]) -> list[str]:
    """Plain-language warnings for a day: too much planned, overlaps, no time to move between places."""
    timed = sorted([i for i in items if i.start and i.end], key=lambda i: to_min(i.start))
    out: list[str] = []
    busy = sum(item_minutes(i) for i in timed if i.kind in ("activity", "travel"))
    if busy > TIGHT_MIN and timed:
        longest = max((i for i in timed if i.kind == "activity"), key=item_minutes, default=None)
        tip = f"; consider moving {longest.title}" if longest else ""
        out.append(f"This day is tight ({busy // 60} h planned){tip}.")
    for prev, cur in zip(timed, timed[1:], strict=False):
        gap = to_min(cur.start) - to_min(prev.end)
        if gap < 0:
            out.append(f"{cur.title} overlaps {prev.title}.")
        elif gap < BUFFER_MIN and prev.kind in ("activity", "food") and cur.kind in ("activity", "food") and prev.place != cur.place:
            out.append(f"Only {gap} min to get from {prev.title} to {cur.title}.")
    return out


def overlaps(items: list[Item]) -> set[str]:
    """Ids of items that overlap the item before them."""
    timed = sorted([i for i in items if i.start and i.end], key=lambda i: to_min(i.start))
    return {cur.id for prev, cur in zip(timed, timed[1:], strict=False) if to_min(cur.start) < to_min(prev.end)}


@dataclass
class PlanB:
    rain: list[ActivityRef] = field(default_factory=list)
    cancelled: list[tuple[int, LegOption]] = field(default_factory=list)
    cancelled_from: str = ""
    sos: list[tuple[str, str]] = field(default_factory=list)
    lighter: list[Item] = field(default_factory=list)


def plan_b(b: TripBundle, day_index: int) -> PlanB:
    """Rain plan (indoor only), if a journey is cancelled (next options), and if someone is unwell."""
    from fravel.core.dates import city_of_day

    city = city_of_day(b, day_index)
    day = b.day_items(day_index)
    used = {i.title for i in b.items}
    city_ref = ref().city(b.trip.destination, city)
    pb = PlanB()
    if city_ref:
        pb.rain = [a for a in city_ref.activities if a.indoor and a.name not in used and (a.step_free or not b.trip.step_free)][:3]
    travel = next((i for i in day if i.kind == "travel"), None)
    if travel:
        stops = b.ordered_stops()
        so = next((k for k, s in enumerate(stops) if s.id == travel.stop_id), 0)
        if so > 0:
            opts = leg_options(b.trip.destination, stops[so - 1].city, stops[so].city)
            chosen = int(travel.option_key) if travel.option_key and travel.option_key.isdigit() else recommended_index(opts)
            pb.cancelled = [(i, o) for i, o in sorted_options(opts, "time") if i != chosen]
            pb.cancelled_from = stops[so - 1].city
    d = ref().dest(b.trip.destination)
    pb.sos = list(d.sos.lines) if d else [("Emergency (many countries)", "112")]
    pb.lighter = [i for i in day if i.kind in ("activity", "food")][:1]
    return pb


def swap_alternatives(b: TripBundle, item: Item, limit: int = 6) -> list[ActivityRef | FoodRef]:
    """Unused places of the same type in the same city."""
    from fravel.core.dates import city_of_day

    city = city_of_day(b, item.day_index or 0)
    city_ref = ref().city(b.trip.destination, city)
    if not city_ref:
        return []
    used = {i.title for i in b.items}
    out: list[ActivityRef | FoodRef]
    if item.kind == "food":
        out = list[ActivityRef | FoodRef](f for f in city_ref.food if f.name not in used)[:limit]
        return out
    out = list[ActivityRef | FoodRef](a for a in city_ref.activities if a.name not in used and (a.step_free or not b.trip.step_free))[:limit]
    return out


def apply_swap(b: TripBundle, item: Item, alt: ActivityRef | FoodRef) -> None:
    from fravel.core.dates import city_of_day

    city = city_of_day(b, item.day_index or 0)
    item.title = alt.name
    item.note = alt.note or None
    item.place = f"{alt.name}, {city}"
    item.trust = "ESTIMATED"
    if isinstance(alt, ActivityRef):
        item.price, item.indoor, item.step_free = alt.cost_eur, alt.indoor, alt.step_free
    else:
        item.option_key = alt.flags


def days_total(b: TripBundle) -> int:
    return day_count(b)


def set_time(item: Item, start: str, minutes: int) -> None:
    """Move an item to a new start time and length (5 min to 12 h, inside the day). Raises ValueError on bad input."""
    from fravel.core.dates import from_min, to_min

    if not start or len(start) != 5 or start[2] != ":" or not (start[:2] + start[3:]).isdigit():
        raise ValueError("Use a time like 09:30.")
    s = to_min(start)
    if not 0 <= s < 24 * 60:
        raise ValueError("Use a time between 00:00 and 23:59.")
    minutes = int(minutes)
    if not 5 <= minutes <= 12 * 60:
        raise ValueError("Pick a length between 5 minutes and 12 hours.")
    item.start, item.end = from_min(s), from_min(min(s + minutes, 24 * 60 - 1))
