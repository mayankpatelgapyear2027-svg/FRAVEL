"""Server copies of website trips (only when FRAVEL_WEB_CLOUD=1), in the app's SQLite database.

Each trip has a random id (the share link) and a revision number. A save names the revision it started from;
if someone saved in between, the save is refused and the newer copy is returned, so the page can keep both.
"""
from __future__ import annotations

import json
import secrets
from datetime import datetime
from typing import Any

from sqlmodel import Field, Session, SQLModel

from fravel import db
from fravel.models import now

_ready = False


class WebTrip(SQLModel, table=True):
    __tablename__ = "web_trip"
    id: str = Field(primary_key=True, max_length=64)
    rev: int = 1
    data: str = ""
    created_at: datetime = Field(default_factory=now)
    updated_at: datetime = Field(default_factory=now)


def _engine():
    global _ready
    eng = db.engine()
    if not _ready:
        WebTrip.__table__.create(eng, checkfirst=True)  # type: ignore[attr-defined]
        _ready = True
    return eng


def reset() -> None:
    """Forget the table check (tests that switch databases)."""
    global _ready
    _ready = False


class Conflict(Exception):
    def __init__(self, data: dict[str, Any], rev: int) -> None:
        super().__init__("conflict")
        self.data, self.rev = data, rev


def create(data: dict[str, Any]) -> tuple[str, int]:
    with Session(_engine()) as s:
        tid = secrets.token_urlsafe(12)
        s.add(WebTrip(id=tid, rev=1, data=json.dumps(data, ensure_ascii=False)))
        s.commit()
        return tid, 1


def get(tid: str) -> tuple[dict[str, Any], int] | None:
    with Session(_engine()) as s:
        row = s.get(WebTrip, tid)
        return (json.loads(row.data), row.rev) if row else None


def update(tid: str, data: dict[str, Any], base_rev: int | None) -> int:
    """Save over revision `base_rev`. Raises KeyError if the trip is gone, Conflict if it moved on."""
    with Session(_engine()) as s:
        row = s.get(WebTrip, tid)
        if row is None:
            raise KeyError(tid)
        if base_rev is not None and base_rev != row.rev:
            raise Conflict(json.loads(row.data), row.rev)
        row.rev += 1
        row.data = json.dumps(data, ensure_ascii=False)
        row.updated_at = now()
        s.add(row)
        s.commit()
        return row.rev
