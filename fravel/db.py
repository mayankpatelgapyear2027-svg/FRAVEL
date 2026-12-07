"""SQLite storage: engine, sessions, and saving/loading whole trips (cascade deletes)."""
from __future__ import annotations

import json
import secrets
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime
from typing import Any

from sqlmodel import Session, SQLModel, col, create_engine, delete, select

from fravel import config
from fravel.models import Activity, Decision, Event, Expense, Item, Stop, Traveller, Trip, TripBundle, Vote, now

_engine = None
CHILDREN = (Traveller, Stop, Item, Expense, Vote, Decision, Activity)


def engine():
    global _engine
    if _engine is None:
        _engine = create_engine(f"sqlite:///{config.DB_PATH}", connect_args={"check_same_thread": False})
        SQLModel.metadata.create_all(_engine)
    return _engine


def reset_engine(path: str | None = None) -> None:
    """Point at another database (tests)."""
    global _engine
    if path:
        config.DB_PATH = path
    _engine = None


@contextmanager
def session() -> Iterator[Session]:
    with Session(engine(), expire_on_commit=False) as s:
        yield s


def load(trip_id: str) -> TripBundle | None:
    with session() as s:
        trip = s.get(Trip, trip_id)
        if not trip:
            return None
        get = lambda m: list(s.exec(select(m).where(m.trip_id == trip_id)).all())  # noqa: E731
        return TripBundle(trip, get(Traveller), get(Stop), get(Item), get(Expense), get(Vote), get(Decision))


def save(b: TripBundle, who: str | None = None, what: str | None = None) -> None:
    """Replace the trip's rows with the bundle's (simple and consistent), bump updated_at and log the change."""
    b.trip.updated_at = now()
    with session() as s:
        for m in CHILDREN[:-1]:
            s.exec(delete(m).where(col(m.trip_id) == b.trip.id))  # type: ignore[call-overload]
        s.merge(b.trip)
        for rows in (b.travellers, b.stops, b.items, b.expenses, b.votes, b.decisions):
            for r in rows:
                r.trip_id = b.trip.id
                s.merge(r)
        if what:
            s.add(Activity(trip_id=b.trip.id, who=who or "Someone", text=what))
        s.commit()


def delete_trip(trip_id: str) -> None:
    with session() as s:
        for m in CHILDREN:
            s.exec(delete(m).where(col(m.trip_id) == trip_id))  # type: ignore[call-overload]
        s.exec(delete(Event).where(col(Event.trip_id) == trip_id))  # type: ignore[call-overload]
        t = s.get(Trip, trip_id)
        if t:
            s.delete(t)
        s.commit()


def delete_all(trip_ids: list[str]) -> None:
    for tid in trip_ids:
        delete_trip(tid)


def list_trips(ids: list[str]) -> list[Trip]:
    if not ids:
        return []
    with session() as s:
        rows = list(s.exec(select(Trip).where(col(Trip.id).in_(ids))).all())
    return sorted(rows, key=lambda t: t.updated_at, reverse=True)


def by_token(token: str) -> Trip | None:
    with session() as s:
        return s.exec(select(Trip).where(Trip.share_token == token)).first()


def ensure_token(b: TripBundle) -> str:
    if not b.trip.share_token:
        b.trip.share_token = secrets.token_urlsafe(16)  # 128 bits
    return b.trip.share_token


def rotate_token(b: TripBundle) -> str:
    b.trip.share_token = secrets.token_urlsafe(16)
    return b.trip.share_token


def activity_feed(trip_id: str, limit: int = 30) -> list[Activity]:
    with session() as s:
        return list(s.exec(select(Activity).where(Activity.trip_id == trip_id).order_by(col(Activity.at).desc()).limit(limit)).all())


def updated_at(trip_id: str) -> datetime | None:
    with session() as s:
        t = s.get(Trip, trip_id)
        return t.updated_at if t else None


def log_event(name: str, trip_id: str | None = None, **props: Any) -> None:
    """Anonymous metrics event (never personal data)."""
    with session() as s:
        s.add(Event(name=name, trip_id=trip_id, props=json.dumps(props)))
        s.commit()


def events() -> list[Event]:
    with session() as s:
        return list(s.exec(select(Event)).all())
