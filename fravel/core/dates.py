"""Date and time helpers (pure)."""
from __future__ import annotations

from datetime import date, datetime, timedelta

from babel.dates import format_date
from dateutil.relativedelta import relativedelta

from fravel.models import TripBundle


def parse(value: str | date | None) -> date | None:
    """ISO string or date → date (None if empty or invalid)."""
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def add_days(d: date, n: int) -> date:
    return d + timedelta(days=n)


def add_months(d: date, n: int) -> date:
    return d + relativedelta(months=n)


def nights(b: TripBundle) -> int:
    return sum(max(0, s.nights) for s in b.stops)


def end_date(b: TripBundle) -> date | None:
    if not b.trip.start_date:
        return None
    return add_days(b.trip.start_date, nights(b))


def day_count(b: TripBundle) -> int:
    """Days in the plan: one per night, plus the departure day."""
    return nights(b) + 1 if b.stops else 0


def day_date(b: TripBundle, index: int) -> date | None:
    return add_days(b.trip.start_date, index) if b.trip.start_date else None


def stop_start_index(b: TripBundle, stop_order: int) -> int:
    """Day index of the first night in a stop."""
    return sum(s.nights for s in b.ordered_stops()[:stop_order])


def city_of_day(b: TripBundle, index: int) -> str:
    acc = 0
    stops = b.ordered_stops()
    for s in stops:
        if index < acc + s.nights:
            return s.city
        acc += s.nights
    return stops[-1].city if stops else ""


def span_days(a: date, b: date) -> int:
    return (b - a).days


def to_min(hhmm: str | None) -> int:
    if not hhmm or ":" not in hhmm:
        return -1
    h, m = hhmm.split(":")[:2]
    return int(h) * 60 + int(m)


def from_min(m: int) -> str:
    m = max(0, min(m, 23 * 60 + 59))
    return f"{m // 60:02d}:{m % 60:02d}"


def duration_text(minutes: int) -> str:
    h, m = divmod(max(0, minutes), 60)
    if h and m:
        return f"{h} h {m} min"
    return f"{h} h" if h else f"{m} min"


def fmt(d: date | None, locale: str = "en", style: str = "medium") -> str:
    """Locale-aware date, e.g. '3 Mar 2027' (en) or '3 mar 2027' (es)."""
    if not d:
        return ""
    try:
        return format_date(d, format=style, locale=locale)
    except Exception:  # unknown locale
        return d.isoformat()


def fmt_short(d: date | None, locale: str = "en") -> str:
    if not d:
        return ""
    try:
        return format_date(d, format="EEE d MMM", locale=locale)
    except Exception:
        return d.isoformat()
