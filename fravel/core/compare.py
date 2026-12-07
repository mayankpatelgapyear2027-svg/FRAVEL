"""Compare two trips side by side."""
from __future__ import annotations

from fravel.core.budget import STAY_OPTIONS, plan, stay_level
from fravel.core.dates import city_of_day, day_count, end_date, fmt
from fravel.core.tasks import readiness
from fravel.models import TripBundle


def compare(a: TripBundle, b: TripBundle, money=lambda v: f"€{v:,.0f}") -> list[tuple[str, str, str]]:
    """Rows of (label, trip A value, trip B value)."""

    def row(label, f):
        return (label, str(f(a)), str(f(b)))

    rows = [
        row("Made with", lambda x: x.trip.generated_with),
        row("Dates", lambda x: f"{fmt(x.trip.start_date)} → {fmt(end_date(x))}"),
        row("Cities", lambda x: " → ".join(f"{s.city} ({s.nights})" for s in x.ordered_stops())),
        row("Days", lambda x: day_count(x)),
        row("Travellers", lambda x: ", ".join(t.nickname for t in x.travellers)),
        row("Activities", lambda x: sum(1 for i in x.items if i.kind == "activity")),
        row("Per person", lambda x: money(plan(x).pp)),
        row("Whole group", lambda x: money(plan(x).group)),
        row("Stays", lambda x: " · ".join(f"{s.city}: {STAY_OPTIONS[stay_level(x, next((i for i in x.items if i.kind == 'stay' and i.stop_id == s.id), None))][0]}"
                                          for s in x.ordered_stops())),
        row("Ready", lambda x: f"{readiness(x).pct}%"),
    ]
    for di in range(max(day_count(a), day_count(b))):
        rows.append((f"Day {di + 1}",
                     city_of_day(a, di) if di < day_count(a) else "—",
                     city_of_day(b, di) if di < day_count(b) else "—"))
    return rows
