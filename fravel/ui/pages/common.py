"""Helpers shared by the trip pages: load with access check, save with feed entry, live-change notice."""
from __future__ import annotations

from datetime import date

from nicegui import ui

from fravel import db
from fravel.core.dates import city_of_day, day_date, fmt_short
from fravel.models import TripBundle
from fravel.ui import state
from fravel.ui.components import not_found


def load(tid: str) -> TripBundle | None:
    if not state.can_open(tid):
        not_found()
        return None
    b = db.load(tid)
    if not b:
        state.remove_trip(tid)
        not_found()
        return None
    return b


def who(b: TripBundle) -> str:
    t = b.traveller(state.me(b.trip.id) or "")
    return t.nickname if t else "Someone"


def save(b: TripBundle, what: str | None = None) -> None:
    db.save(b, who(b), what)
    mark_seen(b)  # our own change must not raise the "someone changed the trip" banner


def watch(b: TripBundle) -> None:
    """Tell the user when someone else changed the trip (simple polling; no websockets needed beyond NiceGUI's own)."""
    from fravel.ui.components import btn, html

    seen = {"at": db.updated_at(b.trip.id)}
    banner = ui.element("div").classes("warnbox row between").props('role=status')
    with banner:
        html("<span>Someone in the group changed the trip.</span>")
        btn("Show the changes", ui.navigate.reload, "ink", "sm")
    banner.visible = False

    def check() -> None:
        now = db.updated_at(b.trip.id)
        if now and seen["at"] and now > seen["at"]:
            seen["at"] = now
            banner.visible = True

    ui.timer(8, check)
    b._watch = seen  # type: ignore[attr-defined]


def mark_seen(b: TripBundle) -> None:
    if hasattr(b, "_watch"):
        b._watch["at"] = db.updated_at(b.trip.id)


def day_label(b: TripBundle, di: int) -> tuple[str, str]:
    d = day_date(b, di)
    return (fmt_short(d, state.loc()) if d else f"Day {di + 1}", city_of_day(b, di))


def today() -> date:
    return date.today()
