"""To-dos with owners and due dates, my tasks, and readiness (with endowed progress)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from fravel.core.dates import add_days, end_date, nights
from fravel.core.entry import apply_by, entry_rule, latest_safe, passport_check
from fravel.models import Item, TripBundle

ENDOWED = 2  # "trip created" and "cities picked" count as done steps


@dataclass
class Task:
    key: str
    text: str
    due: date
    owner_id: str | None = None
    source: str | None = None
    kind: str = "prep"  # entry | health | book | prep
    latest_safe: date | None = None
    critical: bool = False
    done: bool = False
    url: str | None = None


def _state(b: TripBundle) -> dict[str, Item]:
    return {i.option_key: i for i in b.items if i.kind == "todo" and i.option_key}


def timeline(b: TripBundle) -> list[Task]:
    """Every to-do for the trip, sorted by due date, with done/owner state applied."""
    t = b.trip
    if not t.start_date:
        return []
    s = t.start_date
    stay_days = nights(b) + 1
    out: list[Task] = []
    for tr in b.travellers:
        rule = entry_rule(t.destination, tr.passport_country, stay_days)
        if rule.needs_action:
            kind = "e-visa" if rule.kind == "evisa" else "visa"
            src = next((f.source for f in rule.facts if f.source), None)
            out.append(Task(f"visa-{tr.id}", f"{tr.nickname}: apply for the {kind}", apply_by(s, rule) or add_days(s, -30), tr.id, src, "entry",
                            latest_safe(s, rule), True, tr.visa_status in ("approved", "not_needed"), rule.official_url))
        pc = passport_check(t.destination, tr.passport_expiry, s, end_date(b))
        if pc.state == "fail":
            out.append(Task(f"passport-{tr.id}", f"{tr.nickname}: renew the passport (it must be valid until {pc.need})", add_days(s, -90), tr.id, pc.source, "entry", add_days(s, -30), True))
        elif pc.state == "missing":
            out.append(Task(f"expiry-{tr.id}", f"{tr.nickname}: add the passport expiry date so we can check it", add_days(s, -100), tr.id, None, "entry"))
    out.append(Task("insurance", "Buy travel insurance that covers your plans", add_days(s, -50), None, "fcdo_check", "health"))
    out.append(Task("health", "Check health advice and vaccines", add_days(s, -56), None, "fcdo_check", "health"))
    if t.destination == "Japan":
        out.append(Task("meds", "Check the rules for any medicines you bring", add_days(s, -21), None, "jp_med", "health", add_days(s, -14), True))
        out.append(Task("vjw", "Fill in Visit Japan Web for immigration and customs", add_days(s, -3), None, "vjw", "entry"))
        if len(b.stops) > 1:
            out.append(Task("jrpass", "Decide: JR Pass or single train tickets", add_days(s, -30), None, "jrpass", "book"))
    out.append(Task("flights", "Book flights", add_days(s, -90), None, None, "book"))
    stays = {i.stop_id: i for i in b.items if i.kind == "stay"}
    for st in b.ordered_stops():
        it = stays.get(st.id)
        out.append(Task(f"stay-{st.id}", f"Book your stay in {st.city}", add_days(s, -60), it.owner_id if it else None, None, "book",
                        done=bool(it and it.status == "booked")))
    out.append(Task("esim", "Sort out mobile data (eSIM or local SIM)", add_days(s, -7)))
    out.append(Task("copies", "Save copies of passports, visas and insurance", add_days(s, -5)))
    out.append(Task("pack", "Pack (see the packing list)", add_days(s, -2)))
    if t.is_group:
        out.append(Task("meet", "Agree a meeting point in case you get separated", add_days(s, -3), done=bool(t.meeting_point)))
    state = _state(b)
    for task in out:
        it = state.get(task.key)
        if it:
            task.done = task.done or it.status == "done"
            task.owner_id = it.owner_id if it.owner_id is not None else task.owner_id
    return sorted(out, key=lambda x: (x.done, 0 if x.critical else 1 if x.kind == "entry" else 2, x.due))


def set_done(b: TripBundle, key: str, done: bool) -> None:
    it = _state(b).get(key)
    if not it:
        it = Item(trip_id=b.trip.id, kind="todo", option_key=key, title=key, trust="PENDING")
        b.items.append(it)
    it.status = "done" if done else "to_book"


def set_owner(b: TripBundle, key: str, owner_id: str | None) -> None:
    it = _state(b).get(key)
    if not it:
        it = Item(trip_id=b.trip.id, kind="todo", option_key=key, title=key, trust="PENDING", status="to_book")
        b.items.append(it)
    it.owner_id = owner_id


def my_tasks(b: TripBundle, traveller_id: str) -> list[Task]:
    return [x for x in timeline(b) if x.owner_id == traveller_id]


def next_task(b: TripBundle) -> Task | None:
    """The one task to show on the home screen (Zeigarnik): entry deadlines first, then the earliest due."""
    open_ = [x for x in timeline(b) if not x.done]
    return open_[0] if open_ else None


@dataclass
class Readiness:
    done: int
    total: int
    pct: int
    left: int


def readiness(b: TripBundle) -> Readiness:
    tasks = timeline(b)
    done = sum(1 for x in tasks if x.done) + ENDOWED
    total = len(tasks) + ENDOWED
    return Readiness(done, total, round(100 * done / total) if total else 0, total - done)
