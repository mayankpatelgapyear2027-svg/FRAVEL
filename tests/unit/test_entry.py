from datetime import date

import pytest

from fravel.core.entry import JP_15, JP_90, JP_90_EPASS, JP_VISA, VN_30, VN_45_ANY, VN_45_TOURISM, apply_by, entry_rule, latest_safe, passport_check


@pytest.mark.parametrize("p", JP_90)
def test_japan_90_day_exempt(p):
    r = entry_rule("Japan", p, 10)
    assert r.kind == "free" and "90 days" in r.facts[0].text and r.facts[0].source == "jp_ex" and r.facts[0].trust == "VERIFIED"


@pytest.mark.parametrize("p", JP_90_EPASS)
def test_japan_epassport_note(p):
    r = entry_rule("Japan", p, 10)
    assert r.kind == "free" and "ePassport" in r.extra


def test_japan_over_90_days_is_check():
    assert entry_rule("Japan", "Spain", 91).kind == "check"


@pytest.mark.parametrize("p", JP_15)
def test_japan_15_days(p):
    assert entry_rule("Japan", p, 15).kind == "free"
    assert entry_rule("Japan", p, 16).kind == "check"


def test_indonesia_needs_registered_epassport():
    assert "Register your ePassport" in entry_rule("Japan", "Indonesia", 7).extra


def test_india_japan_visa_with_fee_fact():
    r = entry_rule("Japan", "India", 10)
    assert r.kind == "visa" and any("Rs. 500" in f.text and f.source == "jp_in" for f in r.facts)
    assert r.recommended_days_before == 30 and r.latest_days_before == 10 and r.documents and r.backup


@pytest.mark.parametrize("p", JP_VISA)
def test_japan_visa_list(p):
    r = entry_rule("Japan", p, 10)
    assert r.kind == "visa" and r.latest_days_before == 14 and r.official_url


@pytest.mark.parametrize("p", ["Atlantis", "Other", ""])
def test_unknown_passport_never_free(p):
    assert entry_rule("Japan", p, 5).kind == "check"
    assert entry_rule("Vietnam", p, 5).kind in ("check", "evisa")


def test_home_country():
    assert entry_rule("Japan", "Japan", 5).kind == "home"
    assert entry_rule("Vietnam", "Vietnam", 5).kind == "home"


@pytest.mark.parametrize("p", VN_45_ANY)
def test_vietnam_45_any_purpose(p):
    r = entry_rule("Vietnam", p, 45, "business")
    assert r.kind == "free" and r.facts[0].source == "vn_ex45"


@pytest.mark.parametrize("p", VN_45_TOURISM)
def test_vietnam_45_tourism_only(p):
    assert entry_rule("Vietnam", p, 20).kind == "free"
    assert entry_rule("Vietnam", p, 20, "business").kind == "evisa"


@pytest.mark.parametrize("p", VN_30)
def test_vietnam_30_days(p):
    assert entry_rule("Vietnam", p, 30).kind == "free" and entry_rule("Vietnam", p, 31).kind == "evisa"


def test_vietnam_philippines_21_with_onward_ticket():
    r = entry_rule("Vietnam", "Philippines", 21)
    assert r.kind == "free" and "onward" in r.extra
    assert "longer than the 21" in entry_rule("Vietnam", "Philippines", 22).extra


def test_vietnam_evisa_facts_sourced():
    r = entry_rule("Vietnam", "Mexico", 10)
    assert r.kind == "evisa" and any("US$25" in f.text and f.source == "vn_fee" for f in r.facts)
    assert r.official_url == "https://evisa.gov.vn/" and r.recommended_days_before == 21 and r.latest_days_before == 7


def test_other_destination_is_check():
    r = entry_rule("Peru", "Spain", 10)
    assert r.kind == "check" and r.facts[0].trust == "CHECK"


def test_passport_vietnam_six_months():
    arrive, leave = date(2027, 3, 3), date(2027, 3, 10)
    assert passport_check("Vietnam", date(2027, 8, 1), arrive, leave).state == "fail"
    assert passport_check("Vietnam", date(2027, 9, 4), arrive, leave).state == "ok"


def test_passport_japan_whole_stay():
    arrive, leave = date(2027, 4, 6), date(2027, 4, 15)
    assert passport_check("Japan", date(2027, 4, 15), arrive, leave).state == "ok"
    assert passport_check("Japan", date(2027, 4, 14), arrive, leave).state == "fail"


def test_passport_missing_and_unknown():
    assert passport_check("Japan", None, date(2027, 1, 1), date(2027, 1, 5)).state == "missing"
    assert passport_check("Peru", date(2030, 1, 1), date(2027, 1, 1), date(2027, 1, 5)).state == "check"


def test_apply_by_and_latest_safe():
    r = entry_rule("Japan", "India", 10)
    s = date(2027, 4, 6)
    assert apply_by(s, r) == date(2027, 3, 7) and latest_safe(s, r) == date(2027, 3, 27)
    assert apply_by(s, entry_rule("Japan", "Spain", 10)) is None
