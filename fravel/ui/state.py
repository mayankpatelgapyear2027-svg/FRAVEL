"""Per-browser state (NiceGUI user storage): which trips this browser can open, settings, claimed traveller.

Nothing personal is stored here: trip ids, a random device id, and display settings.
"""
from __future__ import annotations

import secrets
from typing import Any

from nicegui import app

from fravel import i18n


def store() -> dict[str, Any]:
    s = app.storage.user
    s.setdefault("trips", [])
    s.setdefault("device", secrets.token_hex(8))
    s.setdefault("locale", "en")
    s.setdefault("theme", "auto")
    s.setdefault("size", "m")
    s.setdefault("rtl", False)
    s.setdefault("me", {})  # trip_id -> traveller_id claimed on this device
    return s


def trips() -> list[str]:
    return list(store()["trips"])


def add_trip(tid: str) -> None:
    s = store()
    if tid not in s["trips"]:
        s["trips"] = [tid, *s["trips"]]


def remove_trip(tid: str) -> None:
    s = store()
    s["trips"] = [x for x in s["trips"] if x != tid]
    me = dict(s["me"])
    me.pop(tid, None)
    s["me"] = me


def can_open(tid: str) -> bool:
    return tid in store()["trips"]


def me(tid: str) -> str | None:
    return store()["me"].get(tid)


def set_me(tid: str, traveller_id: str | None) -> None:
    s = store()
    m = dict(s["me"])
    if traveller_id:
        m[tid] = traveller_id
    else:
        m.pop(tid, None)
    s["me"] = m


def loc() -> str:
    return store()["locale"]


def tr(key: str) -> str:
    return i18n.t(key, loc())


def device() -> str:
    return store()["device"]
