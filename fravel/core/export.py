"""Exports: trip files (JSON), calendar reminders (ICS), and the offline pack (HTML and PDF)."""
from __future__ import annotations

import html
import io
import json
from datetime import date, datetime, timedelta
from typing import Any

from icalendar import Alarm, Calendar, Event

from fravel.core.dates import city_of_day, day_count, day_date, end_date, fmt
from fravel.core.entry import entry_rule
from fravel.core.tasks import timeline
from fravel.data_loader import ref
from fravel.models import Decision, Expense, Item, Stop, Traveller, Trip, TripBundle, Vote, new_id

PRIVATE_TRIP_FIELDS = {"share_token"}
PRIVATE_TRAVELLER_FIELDS = {"device_id"}


def _dump(obj: Any, drop: frozenset[str] | set[str] = frozenset()) -> dict[str, Any]:
    d = obj.model_dump(mode="json")
    return {k: v for k, v in d.items() if k not in drop}


def to_dict(b: TripBundle) -> dict[str, Any]:
    return {"app": "fravel", "v": 1, "trip": _dump(b.trip, PRIVATE_TRIP_FIELDS),
            "travellers": [_dump(t, PRIVATE_TRAVELLER_FIELDS) for t in b.travellers], "stops": [_dump(s) for s in b.stops],
            "items": [_dump(i) for i in b.items], "expenses": [_dump(e) for e in b.expenses],
            "votes": [_dump(v) for v in b.votes], "decisions": [_dump(d) for d in b.decisions]}


def to_json(b: TripBundle) -> str:
    """A trip file, without sharing tokens or device ids."""
    return json.dumps(to_dict(b), ensure_ascii=False, indent=1)


def from_dict(d: dict[str, Any]) -> TripBundle:
    """Rebuild a bundle with fresh ids (so an imported trip never clashes with an existing one)."""
    trip_d = {k: v for k, v in d["trip"].items() if k in Trip.model_fields and k not in PRIVATE_TRIP_FIELDS}
    trip = Trip.model_validate({**trip_d, "id": new_id(), "generated_with": "import"})
    idmap: dict[str, str] = {}

    def remap(old: str | None) -> str | None:
        if not old:
            return old
        idmap.setdefault(old, new_id())
        return idmap[old]

    def build(model, rows, fk_fields=()):
        out = []
        for r in rows or []:
            r = {k: v for k, v in r.items() if k in model.model_fields and k not in PRIVATE_TRAVELLER_FIELDS}
            r["id"] = remap(r.get("id")) if model is not Vote and model is not Decision else new_id()
            r["trip_id"] = trip.id
            for f in fk_fields:
                if f in r:
                    r[f] = remap(r[f])
            out.append(model.model_validate(r))
        return out

    travellers = build(Traveller, d.get("travellers"))
    stops = build(Stop, d.get("stops"))
    items = build(Item, d.get("items"), ("stop_id", "owner_id"))
    expenses = []
    for e in build(Expense, d.get("expenses"), ("paid_by",)):
        e.split_between = ",".join(remap(x) or "" for x in (e.split_between or "").split(",") if x)
        expenses.append(e)
    return TripBundle(trip, travellers, stops, items, expenses, build(Vote, d.get("votes")), build(Decision, d.get("decisions")))


def to_ics(b: TripBundle, traveller_id: str | None = None) -> bytes:
    """Calendar reminders for every open task (or one traveller's), each with an alarm one day before."""
    cal = Calendar()
    cal.add("prodid", "-//FRAVEL//trip reminders//EN")
    cal.add("version", "2.0")
    for t in timeline(b):
        if t.done or (traveller_id and t.owner_id != traveller_id):
            continue
        ev = Event()
        ev.add("uid", f"{b.trip.id}-{t.key}@fravel")
        ev.add("summary", f"FRAVEL · {t.text}")
        ev.add("dtstart", t.due)
        ev.add("dtend", t.due + timedelta(days=1))
        ev.add("dtstamp", datetime(2026, 1, 1))
        desc = f"Trip: {b.trip.name}."
        if t.latest_safe:
            desc += f" Latest safe date: {t.latest_safe.isoformat()}."
        ev.add("description", desc)
        al = Alarm()
        al.add("action", "DISPLAY")
        al.add("description", t.text)
        al.add("trigger", timedelta(days=-1))
        ev.add_component(al)
        cal.add_component(ev)
    if b.trip.start_date:
        ev = Event()
        ev.add("uid", f"{b.trip.id}-trip@fravel")
        ev.add("summary", f"✈ {b.trip.name}")
        ev.add("dtstart", b.trip.start_date)
        ev.add("dtend", (end_date(b) or b.trip.start_date) + timedelta(days=1))
        ev.add("dtstamp", datetime(2026, 1, 1))
        cal.add_component(ev)
    return cal.to_ical()


def _offline_sections(b: TripBundle, locale: str = "en") -> list[tuple[str, list[str]]]:
    d = ref().dest(b.trip.destination)
    out: list[tuple[str, list[str]]] = []
    if d:
        out.append(("Emergency numbers", [f"{label}: {num}" for label, num in d.sos.lines] + [d.sos.note]))
    if b.trip.meeting_point:
        out.append(("Meeting point", [b.trip.meeting_point]))
    for di in range(day_count(b)):
        lines = []
        for it in b.day_items(di):
            when = f"{it.start}–{it.end}" if it.start and it.end else (it.start or "")
            lines.append(f"{when}  {it.title}" + (f" ({it.place})" if it.place and it.kind != "travel" else ""))
        out.append((f"Day {di + 1} · {fmt(day_date(b, di), locale)} · {city_of_day(b, di)}", lines or ["Free day"]))
    stay_days = sum(s.nights for s in b.stops) + 1
    entry = []
    for t in b.travellers:
        r = entry_rule(b.trip.destination, t.passport_country, stay_days)
        entry.append(f"{t.nickname} ({t.passport_country}): {r.short}")
        entry.extend(f"  • {doc}" for doc in r.documents)
    out.append(("Entry and documents", entry))
    if d and b.trip.food_need and b.trip.food_need in d.phrases.diet:
        out.append(("Food card (show this when ordering)", [d.phrases.diet[b.trip.food_need], d.diet_notes.get(b.trip.food_need, "")]))
    return out


def offline_html(b: TripBundle, locale: str = "en") -> str:
    """One self-contained HTML file: readable with no connection."""
    parts = [f"<section><h2>{html.escape(h)}</h2><ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in lines if x) + "</ul></section>"
             for h, lines in _offline_sections(b, locale)]
    css = "body{font:16px/1.5 system-ui,sans-serif;max-width:760px;margin:24px auto;padding:0 16px;color:#1A1A1A;background:#FBF9F5}h1{font-size:28px}h2{font-size:18px;margin-top:24px;border-bottom:1px solid #E4DED3}li{margin:4px 0}"
    return (f"<!doctype html><html lang=\"{locale}\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            f"<title>{html.escape(b.trip.name)} · offline</title><style>{css}</style></head><body><h1>{html.escape(b.trip.name)}</h1>"
            f"<p>Offline copy made {date.today().isoformat()}. Check the app for changes when you are online.</p>{''.join(parts)}</body></html>")


def offline_text(b: TripBundle, locale: str = "en") -> str:
    """The offline pack as plain text, for copying where downloads don't work (LINE, Instagram…)."""
    out = [b.trip.name, f"Offline copy made {date.today().isoformat()}. Check the app for changes when you are online."]
    for h, lines in _offline_sections(b, locale):
        out += ["", h] + [f"- {x}" for x in lines if x]
    return "\n".join(out)


def offline_pdf(b: TripBundle, locale: str = "en") -> bytes:
    """The same offline pack as a PDF (reportlab)."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

    font = "Helvetica"
    try:
        pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5"))  # renders Japanese text in the food card
        font = "HeiseiKakuGo-W5"
    except Exception:
        pass
    ss = getSampleStyleSheet()
    body = ss["BodyText"].clone("b", fontName=font, fontSize=10, leading=14)
    h1 = ss["Title"].clone("t", fontName=font)
    h2 = ss["Heading2"].clone("h", fontName=font)
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm, title=b.trip.name)
    story = [Paragraph(html.escape(b.trip.name), h1), Paragraph(f"Offline copy made {date.today().isoformat()}.", body), Spacer(1, 6)]
    for h, lines in _offline_sections(b, locale):
        story.append(Paragraph(html.escape(h), h2))
        story.extend(Paragraph(html.escape(x), body) for x in lines if x)
    doc.build(story)
    return buf.getvalue()
