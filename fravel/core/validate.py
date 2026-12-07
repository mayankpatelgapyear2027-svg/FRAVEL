"""Validation for the wizard and for imported trip files (poka-yoke)."""
from __future__ import annotations

import json
from datetime import date
from typing import Any

from fravel.core.dates import add_months, parse

MAX_IMPORT_BYTES = 2 * 1024 * 1024
LEVELS = {"save", "balanced", "comfort"}
PACES = {"relaxed", "balanced", "packed"}
DIETS = {None, "", "vegetarian", "halal", "nuts", "gluten"}


def validate_wizard(d: dict[str, Any], today: date) -> dict[str, str]:
    """Field-level errors keyed by field name (empty dict = valid).

    d = {kind, travellers:[{nickname, passport, expiry}], dest, dest_name, stops:[{city, nights}], start, level, pace, food_need}
    """
    e: dict[str, str] = {}
    trav = d.get("travellers") or []
    if not 1 <= len(trav) <= 12:
        e["travellers"] = "Add between 1 and 12 travellers."
    for i, t in enumerate(trav):
        nick = (t.get("nickname") or "").strip()
        if d.get("kind") == "group" and not nick:
            e[f"nickname{i}"] = "Add a nickname so everyone knows who is who."
        if len(nick) > 40:
            e[f"nickname{i}"] = "Keep nicknames under 40 characters."
        if not t.get("passport"):
            e[f"passport{i}"] = "Choose the passport country; it decides the visa rules."
        exp = t.get("expiry")
        if exp and not parse(exp):
            e[f"expiry{i}"] = "Use a real date."
    if d.get("dest") == "Other" and not (d.get("dest_name") or "").strip():
        e["dest_name"] = "Type the country or region."
    stops = d.get("stops") or []
    if not stops:
        e["stops"] = "Add at least one city."
    for i, s in enumerate(stops):
        city = (s.get("city") or "").strip()
        if not city:
            e[f"city{i}"] = "Choose a city."
        try:
            n = int(s.get("nights"))
        except (TypeError, ValueError):
            n = 0
        if not 1 <= n <= 30:
            e[f"nights{i}"] = "Nights must be between 1 and 30."
        if i > 0 and city and city.lower() == (stops[i - 1].get("city") or "").strip().lower():
            e[f"city{i}"] = "Same city as the stop before. Add the nights there instead."
    st = parse(d.get("start"))
    if not st:
        e["start"] = "Choose the first night."
    elif st < today:
        e["start"] = "That date is in the past."
    elif st > add_months(today, 18):
        e["start"] = "Plan up to 18 months ahead."
    if d.get("level", "balanced") not in LEVELS:
        e["level"] = "Choose a budget level."
    if d.get("pace", "balanced") not in PACES:
        e["pace"] = "Choose a pace."
    if d.get("food_need") not in DIETS:
        e["food_need"] = "Choose a food need from the list."
    return e


ALLOWED_TOP = {"app", "v", "trip", "travellers", "stops", "items", "expenses", "votes", "decisions"}
REQUIRED_TRIP = {"name", "destination", "start_date"}


def validate_import(raw: bytes | str) -> tuple[bool, dict[str, Any] | str]:
    """Check a trip file before saving it: size, JSON, app tag, schema, unknown keys."""
    data = raw.encode() if isinstance(raw, str) else raw
    if len(data) > MAX_IMPORT_BYTES:
        return False, "That file is too big for a trip (over 2 MB)."
    try:
        obj = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return False, "That file is not a FRAVEL trip (it isn’t valid JSON)."
    if not isinstance(obj, dict) or obj.get("app") != "fravel":
        return False, "That file is not a FRAVEL trip."
    unknown = set(obj) - ALLOWED_TOP
    if unknown:
        return False, f"That file has fields we don’t recognise: {', '.join(sorted(unknown))}."
    trip = obj.get("trip")
    if not isinstance(trip, dict) or not REQUIRED_TRIP <= set(trip):
        return False, "The trip in that file is missing its name, destination or start date."
    for key in ("travellers", "stops", "items", "expenses"):
        if not isinstance(obj.get(key, []), list):
            return False, f"“{key}” in that file should be a list."
    if not obj.get("stops"):
        return False, "The trip in that file has no cities."
    for s in obj["stops"]:
        if not isinstance(s, dict) or not s.get("city") or not isinstance(s.get("nights"), int) or not 1 <= s["nights"] <= 30:
            return False, "A city in that file is missing its name or nights."
    return True, obj
