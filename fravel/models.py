"""Data model (SQLModel + SQLite) with minimal personal data.

Fields marked [PERSONAL] hold personal data; [SENSITIVE] ones are optional and deleted with the trip.
Never stored: passport numbers, real names, birth dates or ages, email, phone, addresses, health conditions or medicines.
Calculated, never stored: trip end date, who owes whom, readiness, phase, budget totals.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, date, datetime

from sqlmodel import Field, SQLModel


def new_id() -> str:
    return uuid.uuid4().hex


def now() -> datetime:
    return datetime.now(UTC).replace(microsecond=0)


class Trip(SQLModel, table=True):
    id: str = Field(default_factory=new_id, primary_key=True)
    name: str = ""
    is_group: bool = False
    destination: str = "Japan"
    start_date: date | None = None
    budget_level: str = "balanced"  # save | balanced | comfort
    pace: str = "balanced"  # relaxed | balanced | packed
    interests: str = ""  # comma-separated codes
    long_flight: bool = True  # flight of 6 h or more (jet-lag rule); not personal
    food_need: str | None = None  # [PERSONAL · SENSITIVE · optional] vegetarian | halal | nuts | gluten
    step_free: bool = False  # [PERSONAL · SENSITIVE · optional]
    max_pp_eur: float | None = None
    agency_pp_eur: float | None = None
    currency: str = "EUR"
    share_token: str | None = Field(default=None, index=True)
    meeting_point: str | None = None  # free text, no names or numbers
    checkin_plan: str | None = None
    budget_overrides: str = "{}"  # JSON {category: eur per person}
    fx_overrides: str = "{}"  # JSON {currency: rate per EUR}
    extras: str = "[]"  # JSON list of optional extra ids
    rating: int | None = None  # 1–5, after the trip
    would_plan_again: bool | None = None
    created_at: datetime = Field(default_factory=now)
    updated_at: datetime = Field(default_factory=now)
    version: int = 1
    generated_with: str = "template"  # template | ai | import | demo


class Traveller(SQLModel, table=True):
    id: str = Field(default_factory=new_id, primary_key=True)
    trip_id: str = Field(foreign_key="trip.id", index=True)
    nickname: str = ""  # [PERSONAL] a nickname, never a real name
    passport_country: str = ""  # [PERSONAL] decides visa rules
    passport_expiry: date | None = None  # [PERSONAL · optional] validity check only
    role: str = "member"  # organiser | member
    visa_status: str = "not_started"  # not_started | applied | approved | not_needed | problem
    device_id: str | None = None  # which browser claimed this traveller (random id, not personal)


class Stop(SQLModel, table=True):
    id: str = Field(default_factory=new_id, primary_key=True)
    trip_id: str = Field(foreign_key="trip.id", index=True)
    order: int = 0
    city: str = ""
    nights: int = 1


class Item(SQLModel, table=True):
    """Anything on the plan or the to-do list."""

    id: str = Field(default_factory=new_id, primary_key=True)
    trip_id: str = Field(foreign_key="trip.id", index=True)
    stop_id: str | None = None
    day_index: int | None = None
    kind: str = "activity"  # activity | food | stay | travel | flight | insurance | todo | planb | logistics
    title: str = ""
    start: str | None = None  # "HH:MM"
    end: str | None = None
    trust: str = "ESTIMATED"  # VERIFIED | ESTIMATED | PENDING | CHECK
    source_id: str | None = None  # required when trust == VERIFIED
    status: str = "to_book"  # to_book | booked | done
    price: float | None = None
    currency: str | None = None
    owner_id: str | None = None
    option_key: str | None = None  # chosen leg/stay option, or the generated to-do key
    due: date | None = None
    note: str | None = None
    place: str | None = None  # query for maps
    step_free: bool | None = None
    indoor: bool | None = None
    reference: str | None = None  # booking reference typed by the user (bookings only)


class Expense(SQLModel, table=True):
    id: str = Field(default_factory=new_id, primary_key=True)
    trip_id: str = Field(foreign_key="trip.id", index=True)
    what: str = ""
    amount: float = 0.0
    currency: str = "EUR"
    category: str = "other"  # stay | food | transport | activities | flights | other
    paid_by: str = ""
    split_between: str = ""  # comma-separated traveller ids
    spent_on: date | None = None


class Vote(SQLModel, table=True):
    id: str = Field(default_factory=new_id, primary_key=True)
    trip_id: str = Field(foreign_key="trip.id", index=True)
    question: str = ""
    options: str = "[]"  # JSON list
    deadline: datetime = Field(default_factory=now)
    ballots: str = "{}"  # JSON {traveller_id: option_index}
    closed: bool = False
    result: str | None = None


class Decision(SQLModel, table=True):
    id: str = Field(default_factory=new_id, primary_key=True)
    trip_id: str = Field(foreign_key="trip.id", index=True)
    text: str = ""
    decided_at: datetime = Field(default_factory=now)
    by_traveller_id: str | None = None


class Activity(SQLModel, table=True):
    """Activity feed: who changed what (nickname only)."""

    id: int | None = Field(default=None, primary_key=True)
    trip_id: str = Field(index=True)
    at: datetime = Field(default_factory=now)
    who: str = ""
    text: str = ""


class Event(SQLModel, table=True):
    """Anonymous metrics. props never hold personal data."""

    id: int | None = Field(default=None, primary_key=True)
    name: str = ""
    trip_id: str | None = None
    at: datetime = Field(default_factory=now)
    props: str = "{}"


@dataclass
class TripBundle:
    """A trip with all of its rows: what the core logic works on."""

    trip: Trip
    travellers: list[Traveller] = field(default_factory=list)
    stops: list[Stop] = field(default_factory=list)
    items: list[Item] = field(default_factory=list)
    expenses: list[Expense] = field(default_factory=list)
    votes: list[Vote] = field(default_factory=list)
    decisions: list[Decision] = field(default_factory=list)

    @property
    def people(self) -> int:
        return max(1, len(self.travellers))

    def traveller(self, tid: str | None) -> Traveller | None:
        return next((t for t in self.travellers if t.id == tid), None)

    def ordered_stops(self) -> list[Stop]:
        return sorted(self.stops, key=lambda s: s.order)

    def day_items(self, day_index: int) -> list[Item]:
        from fravel.core.dates import to_min

        items = [i for i in self.items if i.day_index == day_index and i.kind in DAY_KINDS]
        return sorted(items, key=lambda i: (to_min(i.start) if i.start else 9999))


DAY_KINDS = ("activity", "food", "travel", "logistics", "flight")
PERSONAL_FIELDS = {"Traveller": ["nickname", "passport_country", "passport_expiry"], "Trip": ["food_need", "step_free"]}
