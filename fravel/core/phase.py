"""Trip phases ("What matters now") and Today mode."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Literal

from fravel.core.dates import end_date, to_min
from fravel.models import Item, TripBundle

Phase = Literal["shaping", "booking", "ready", "on_trip", "after"]
PHASE_LABELS = {"shaping": "Shaping", "booking": "Booking", "ready": "Getting ready", "on_trip": "On the trip", "after": "After the trip"}


def phase(b: TripBundle, today: date) -> Phase:
    """shaping >60 days out (or no dates) · booking 60–15 · ready 14–1 · on_trip during · after."""
    s = b.trip.start_date
    if not s:
        return "shaping"
    e = end_date(b) or s
    days_to = (s - today).days
    if today > e:
        return "after"
    if days_to <= 0:
        return "on_trip"
    if days_to <= 14:
        return "ready"
    if days_to <= 60:
        return "booking"
    return "shaping"


def days_to_go(b: TripBundle, today: date) -> int:
    return max(0, (b.trip.start_date - today).days) if b.trip.start_date else 0


@dataclass
class TodayView:
    day_index: int
    current: Item | None
    next: Item | None
    items: list[Item]


def today_view(b: TripBundle, now: datetime) -> TodayView | None:
    """Current and next items for the trip day that is `now` (None outside the trip)."""
    if not b.trip.start_date:
        return None
    di = (now.date() - b.trip.start_date).days
    e = end_date(b)
    if di < 0 or (e and now.date() > e):
        return None
    items = [i for i in b.day_items(di) if i.start]
    m = now.hour * 60 + now.minute
    current = next((i for i in items if to_min(i.start) <= m < (to_min(i.end) if i.end else to_min(i.start) + 60)), None)
    upcoming = [i for i in items if to_min(i.start) > m]
    nxt = upcoming[0] if upcoming else None
    return TodayView(di, current, nxt, items)
