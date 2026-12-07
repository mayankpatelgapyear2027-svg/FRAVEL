from datetime import date

from icalendar import Calendar

from fravel.core.compare import compare
from fravel.core.dates import add_months, duration_text, fmt, from_min, to_min
from fravel.core.export import from_dict, offline_html, offline_pdf, to_ics, to_json
from fravel.core.trust import TrustError, downgrade_unsourced, require_source, stale_sources, verified_without_source
from fravel.core.validate import validate_import
from fravel.data_loader import ref
from fravel.models import Expense, Item, Traveller, Trip


def test_ics_has_alarms(demo):
    cal = Calendar.from_ical(to_ics(demo))
    events = [c for c in cal.walk("VEVENT")]
    assert events and all(any(s.name == "VALARM" for s in e.subcomponents) for e in events if "trip@" not in str(e.get("uid")))


def test_ics_for_one_traveller(demo):
    ravi = demo.travellers[0]
    cal = Calendar.from_ical(to_ics(demo, ravi.id))
    summaries = [str(e.get("summary")) for e in cal.walk("VEVENT")]
    assert any("Ravi: apply for the visa" in s for s in summaries)


def test_json_round_trip_through_import(demo):
    raw = to_json(demo)
    ok, data = validate_import(raw)
    assert ok
    b2 = from_dict(data)
    assert b2.trip.id != demo.trip.id and b2.trip.generated_with == "import"
    assert len(b2.items) == len(demo.items) and len(b2.travellers) == 4
    ids = {t.id for t in b2.travellers}
    assert all(e.paid_by in ids for e in b2.expenses) and all(set(e.split_between.split(",")) <= ids for e in b2.expenses)


def test_json_has_no_share_token_or_device(demo):
    demo.trip.share_token = "secret-token"
    demo.travellers[0].device_id = "dev-123"
    raw = to_json(demo)
    assert "secret-token" not in raw and "dev-123" not in raw


def test_offline_html_has_emergency_numbers(demo):
    h = offline_html(demo)
    assert "050-3816-2787" in h and "Day 1" in h and "Ravi (India): visa needed" in h


def test_offline_html_escapes(demo):
    demo.trip.meeting_point = "<script>alert(1)</script>"
    assert "<script>alert" not in offline_html(demo)


def test_offline_pdf_builds(demo):
    pdf = offline_pdf(demo)
    assert pdf.startswith(b"%PDF") and len(pdf) > 2000


def test_compare_rows(demo, maker):
    rows = compare(demo, maker())
    labels = [r[0] for r in rows]
    assert {"Dates", "Cities", "Per person", "Whole group", "Day 1"} <= set(labels)


def test_require_source():
    require_source(Item(trip_id="t", trust="VERIFIED", source_id="jp_ex", title="ok"))
    try:
        require_source(Item(trip_id="t", trust="VERIFIED", title="bad"))
        raise AssertionError("should raise")
    except TrustError:
        pass


def test_downgrade_unsourced():
    it = Item(trip_id="t", trust="VERIFIED", title="AI says so")
    assert downgrade_unsourced(it) and it.trust == "ESTIMATED"


def test_no_verified_without_source_in_seed_and_demo(demo):
    r = ref()
    for d in r.destinations.values():
        for f in d.all_facts():
            assert f.trust != "VERIFIED" or f.source in r.sources
    assert verified_without_source(demo.items) == []


def test_stale_sources_after_90_days():
    assert stale_sources(date(2026, 12, 7)) == set()
    assert "jp_ex" in stale_sources(date(2027, 3, 10))


def test_every_city_has_6_to_10_activities():
    for d in ref().destinations.values():
        for c in d.cities.values():
            assert 6 <= len(c.activities) <= 10


def test_dates_helpers():
    assert to_min("09:30") == 570 and from_min(570) == "09:30" and duration_text(135) == "2 h 15 min"
    assert add_months(date(2027, 1, 31), 1) == date(2027, 2, 28)
    assert fmt(date(2027, 3, 3), "es")


FORBIDDEN = ("passport_number", "birth", "age", "email", "phone", "address")


def test_schema_has_no_forbidden_personal_fields():
    for model in (Trip, Traveller, Item, Expense):
        for f in model.model_fields:
            assert not any(f == bad or f.startswith(bad + "_") or f.endswith("_" + bad) for bad in FORBIDDEN), f
