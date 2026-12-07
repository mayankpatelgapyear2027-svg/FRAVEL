from datetime import date, datetime

from fravel.core.phase import days_to_go, phase, today_view
from fravel.core.tasks import ENDOWED, my_tasks, next_task, readiness, set_done, set_owner, timeline
from fravel.core.validate import validate_import, validate_wizard


def test_visa_task_only_for_those_who_need_it(demo):
    keys = [t.key for t in timeline(demo)]
    ravi, ana = demo.travellers[0], demo.travellers[1]
    assert f"visa-{ravi.id}" in keys and f"visa-{ana.id}" not in keys


def test_visa_task_has_latest_safe_and_is_first(demo):
    first = timeline(demo)[0]
    assert first.key.startswith("visa-") and first.latest_safe and first.critical


def test_japan_only_tasks(demo, maker):
    keys = {t.key for t in timeline(demo)}
    assert {"vjw", "meds", "jrpass"} <= keys
    vn = {t.key for t in timeline(maker(dest="Vietnam", stops=[{"city": "Hanoi", "nights": 2}]))}
    assert not {"vjw", "meds", "jrpass"} & vn


def test_meeting_point_only_for_groups(demo, maker):
    assert "meet" in {t.key for t in timeline(demo)}
    assert "meet" not in {t.key for t in timeline(maker())}


def test_passport_fail_creates_renewal(maker):
    b = maker(travellers=[{"nickname": "Me", "passport": "Mexico", "expiry": "2027-05-01"}], dest="Vietnam", start="2027-03-03", stops=[{"city": "Hanoi", "nights": 3}])
    assert any(t.key.startswith("passport-") for t in timeline(b))


def test_booked_stay_task_is_done(demo):
    t = next(t for t in timeline(demo) if t.key == f"stay-{demo.stops[0].id}")
    assert t.done


def test_set_done_and_owner(demo):
    set_done(demo, "esim", True)
    set_owner(demo, "pack", demo.travellers[1].id)
    tl = {t.key: t for t in timeline(demo)}
    assert tl["esim"].done and tl["pack"].owner_id == demo.travellers[1].id


def test_my_tasks(demo):
    ravi = demo.travellers[0]
    mine = my_tasks(demo, ravi.id)
    assert mine and mine[0].key == f"visa-{ravi.id}"


def test_readiness_endowed(maker):
    r = readiness(maker())
    assert r.done >= ENDOWED and r.pct > 0


def test_readiness_rises(demo):
    before = readiness(demo).pct
    set_done(demo, "esim", True)
    assert readiness(demo).pct > before


def test_next_task_is_visa(demo):
    assert next_task(demo).key.startswith("visa-")


def test_phase_boundaries(maker):
    b = maker(start="2027-04-06", stops=[{"city": "Tokyo", "nights": 3}])
    assert phase(b, date(2027, 2, 1)) == "shaping"
    assert phase(b, date(2027, 2, 5)) == "booking"   # 60 days out
    assert phase(b, date(2027, 3, 23)) == "ready"   # 14 days out
    assert phase(b, date(2027, 4, 6)) == "on_trip"
    assert phase(b, date(2027, 4, 9)) == "on_trip"
    assert phase(b, date(2027, 4, 10)) == "after"
    assert days_to_go(b, date(2027, 4, 1)) == 5


def test_phase_without_dates(maker):
    b = maker()
    b.trip.start_date = None
    assert phase(b, date(2027, 1, 1)) == "shaping"


def test_today_view_current_and_next(demo):
    s = demo.trip.start_date
    tv = today_view(demo, datetime(s.year, s.month, s.day + 1, 10, 0))
    assert tv.day_index == 1 and tv.current and tv.current.start == "09:30" and tv.next.start == "12:30"
    assert today_view(demo, datetime(2027, 1, 1, 10, 0)) is None


GOOD = {"kind": "group", "travellers": [{"nickname": "Ravi", "passport": "India"}], "dest": "Japan", "stops": [{"city": "Tokyo", "nights": 3}], "start": "2027-04-06"}


def test_wizard_valid():
    assert validate_wizard(GOOD, date(2026, 12, 7)) == {}


def test_wizard_duplicate_city_blocked():
    d = {**GOOD, "stops": [{"city": "Tokyo", "nights": 2}, {"city": "tokyo", "nights": 1}]}
    assert "Same city" in validate_wizard(d, date(2026, 12, 7))["city1"]


def test_wizard_ranges_and_dates():
    d = {**GOOD, "stops": [{"city": "Tokyo", "nights": 31}], "start": "2026-01-01", "travellers": []}
    e = validate_wizard(d, date(2026, 12, 7))
    assert {"nights0", "start", "travellers"} <= set(e)
    assert "18 months" in validate_wizard({**GOOD, "start": "2029-01-01"}, date(2026, 12, 7))["start"]


def test_wizard_group_needs_nicknames_and_passport():
    d = {**GOOD, "travellers": [{"nickname": "", "passport": ""}]}
    e = validate_wizard(d, date(2026, 12, 7))
    assert "nickname0" in e and "passport0" in e


def test_wizard_other_destination_needs_name():
    assert "dest_name" in validate_wizard({**GOOD, "dest": "Other"}, date(2026, 12, 7))


def test_import_rejects_bad_files():
    assert not validate_import(b"not json")[0]
    assert not validate_import('{"app": "other"}')[0]
    assert "recognise" in validate_import('{"app":"fravel","trip":{},"evil":1}')[1]
    assert not validate_import(b"x" * (2 * 1024 * 1024 + 1))[0]
    assert not validate_import('{"app":"fravel","trip":{"name":"a","destination":"Japan","start_date":"2027-01-01"},"stops":[]}')[0]
