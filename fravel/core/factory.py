"""Create trips from the wizard, and the demo trip."""
from __future__ import annotations

from datetime import date
from typing import Any

from fravel.core.dates import add_days, parse
from fravel.core.legs import apply_leg
from fravel.core.plan import build_days, ensure_stays
from fravel.models import Expense, Item, Stop, Traveller, Trip, TripBundle


def trip_name(dest: str, cities: list[str]) -> str:
    return f"{dest}: {', '.join(cities)}" if cities else dest


def create_bundle(d: dict[str, Any]) -> TripBundle:
    """Build a new trip (with a template day plan) from validated wizard data."""
    dest = str(d.get("dest_name") or "").strip() if d.get("dest") == "Other" and d.get("dest_name") else str(d.get("dest", "Japan"))
    stops_in = [s for s in d.get("stops", []) if (s.get("city") or "").strip()]
    trip = Trip(name=trip_name(dest, [s["city"].strip() for s in stops_in]), is_group=d.get("kind") == "group", destination=dest,
                start_date=parse(d.get("start")), budget_level=d.get("level", "balanced"), pace=d.get("pace", "balanced"),
                interests=",".join(d.get("interests", [])), food_need=d.get("food_need") or None, step_free=bool(d.get("step_free")),
                long_flight=d.get("long_flight", True), generated_with=d.get("generated_with", "template"))
    b = TripBundle(trip)
    for i, t in enumerate(d.get("travellers", [])):
        b.travellers.append(Traveller(trip_id=trip.id, nickname=(t.get("nickname") or "").strip() or ("Me" if i == 0 else f"Traveller {i + 1}"),
                                      passport_country=t.get("passport", ""), passport_expiry=parse(t.get("expiry")), role="organiser" if i == 0 else "member"))
    for i, s in enumerate(stops_in):
        b.stops.append(Stop(trip_id=trip.id, order=i, city=s["city"].strip(), nights=int(s["nights"])))
    build_days(b)
    return b


def demo_bundle(today: date) -> TripBundle:
    """'Four friends in Japan': Ravi (India), Ana (Spain), Lu and Kim (exempt passports)."""
    start = add_days(today, 120)
    b = create_bundle({
        "kind": "group", "dest": "Japan", "start": start.isoformat(), "level": "balanced", "pace": "balanced", "interests": ["c", "f"],
        "food_need": "vegetarian", "generated_with": "demo",
        "travellers": [{"nickname": "Ravi", "passport": "India", "expiry": add_days(today, 1500).isoformat()},
                       {"nickname": "Ana", "passport": "Spain", "expiry": add_days(today, 2000).isoformat()},
                       {"nickname": "Lu", "passport": "United Kingdom"}, {"nickname": "Kim", "passport": "South Korea"}],
        "stops": [{"city": "Tokyo", "nights": 4}, {"city": "Kyoto", "nights": 3}, {"city": "Osaka", "nights": 2}],
    })
    b.trip.name = "Example: four friends in Japan"
    ravi, ana, lu, kim = b.travellers
    ravi.visa_status = "applied"
    ana.visa_status = "not_needed"
    tokyo_stay = next(i for i in b.items if i.kind == "stay" and i.stop_id == b.stops[0].id)
    tokyo_stay.status, tokyo_stay.price, tokyo_stay.currency, tokyo_stay.owner_id, tokyo_stay.reference = "booked", 600.0, "EUR", ana.id, "BK-DEMO-0001"
    all_ids = ",".join(t.id for t in b.travellers)
    b.expenses = [
        Expense(trip_id=b.trip.id, what="teamLab tickets", amount=15600, currency="JPY", category="activities", paid_by=ravi.id, split_between=all_ids, spent_on=add_days(start, 1)),
        Expense(trip_id=b.trip.id, what="Vegetarian ramen dinner", amount=8400, currency="JPY", category="food", paid_by=ana.id, split_between=all_ids, spent_on=add_days(start, 1)),
        Expense(trip_id=b.trip.id, what="Airport train tickets", amount=12000, currency="JPY", category="transport", paid_by=ana.id, split_between=all_ids, spent_on=start),
    ]
    apply_leg(b, 1, 0)
    ensure_stays(b)
    b.items.append(Item(trip_id=b.trip.id, kind="todo", option_key="flights", title="flights", status="done", trust="PENDING", owner_id=ana.id))
    return b
