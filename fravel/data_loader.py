"""Load and validate FRAVEL's reference data (fravel/data/*.json) with pydantic.

Validation rules that protect trust:
- every fact labelled VERIFIED must reference a known source id;
- trust labels are one of VERIFIED, ESTIMATED, PENDING, CHECK.
"""
from __future__ import annotations

import json
from functools import lru_cache
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from fravel.config import DATA_DIR

TrustLabel = Literal["VERIFIED", "ESTIMATED", "PENDING", "CHECK"]


class Source(BaseModel):
    dest: str
    label: str
    url: str
    checked: str  # ISO date


class Fact(BaseModel):
    text: str
    trust: TrustLabel = "ESTIMATED"
    source: str | None = None


class ActivityRef(BaseModel):
    name: str
    tags: str = ""
    cost_eur: float = 0
    note: str = ""
    indoor: bool = False
    step_free: bool = True
    trust: TrustLabel = "ESTIMATED"


class FoodRef(BaseModel):
    name: str
    flags: str = ""
    note: str = ""


class StayArea(BaseModel):
    area: str
    suits: str


class CityRef(BaseModel):
    zone: str
    airport: str | None = None
    coords: tuple[float, float]
    activities: list[ActivityRef]
    food: list[FoodRef] = Field(default_factory=list)
    stay_areas: list[StayArea] = Field(default_factory=list)
    look_forward: str = ""


class AirportRef(BaseModel):
    name: str
    lat: float
    lng: float


class LegOption(BaseModel):
    name: str
    mode: Literal["train", "bus", "plane", "car", "ferry"]
    hours: float
    changes: int = 0
    eur: float
    comfort: int = Field(ge=1, le=5)
    recommended: bool = False
    note: str = ""
    step_free: bool = True


class PassportRule(BaseModel):
    months_after_arrival: int
    blank_pages: int
    text: str
    source: str


class Sos(BaseModel):
    lines: list[tuple[str, str]]
    note: str
    source: str


class Health(BaseModel):
    text: str
    facts: list[Fact] = Field(default_factory=list)


class ClimateRow(BaseModel):
    months: list[int]
    text: str


class Phrases(BaseModel):
    language: str
    rows: list[tuple[str, str]]
    diet: dict[str, str]


class Costs(BaseModel):
    room: float
    food: float
    local: float
    act: float


class Destination(BaseModel):
    name: str
    currency: str
    flight_pp_eur: float
    passport: PassportRule
    power: Fact
    money: list[Fact]
    sos: Sos
    health: Health
    climate: dict[str, list[ClimateRow]]
    cities: dict[str, CityRef]
    airports: dict[str, AirportRef]
    legs: dict[str, list[LegOption]]
    transfers: dict[str, list[Fact]]
    guide: dict[str, list[Fact]]
    diet_notes: dict[str, str]
    phrases: Phrases
    costs: dict[str, Costs]

    def all_facts(self) -> list[Fact]:
        out = [self.power, *self.money, *self.health.facts]
        for lst in (*self.transfers.values(), *self.guide.values()):
            out.extend(lst)
        return out


class Rates(BaseModel):
    base: str
    date: str
    source: str
    estimated: list[str]
    rates: dict[str, float]


class Other(BaseModel):
    costs: dict[str, Costs]
    flight_pp_eur: float


class Ref(BaseModel):
    """All reference data, validated."""

    sources: dict[str, Source]
    rates: Rates
    destinations: dict[str, Destination]
    other: Other
    interests: list[tuple[str, str]]

    @model_validator(mode="after")
    def _verified_needs_source(self) -> Ref:
        for d in self.destinations.values():
            for f in d.all_facts():
                if f.trust == "VERIFIED" and (not f.source or f.source not in self.sources):
                    raise ValueError(f"VERIFIED fact without a known source: {f.text[:60]}")
            for sid in (d.passport.source, d.sos.source):
                if sid not in self.sources:
                    raise ValueError(f"unknown source id {sid}")
        return self

    def dest(self, name: str) -> Destination | None:
        return self.destinations.get(name)

    def city(self, dest: str, city: str) -> CityRef | None:
        d = self.dest(dest)
        return d.cities.get(city) if d else None

    def costs(self, dest: str, level: str) -> Costs:
        d = self.dest(dest)
        table = d.costs if d else self.other.costs
        return table.get(level) or table["balanced"]


@lru_cache(maxsize=1)
def ref() -> Ref:
    """Load the reference data once (validated)."""
    load = lambda p: json.loads((DATA_DIR / p).read_text(encoding="utf-8"))  # noqa: E731
    dests = {}
    for f in sorted((DATA_DIR / "destinations").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        dests[d["name"]] = d
    return Ref.model_validate({"sources": load("sources.json"), "rates": load("rates.json"), "destinations": dests,
                               "other": load("other.json"), "interests": load("interests.json")})
