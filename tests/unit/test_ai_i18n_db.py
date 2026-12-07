import json
from datetime import date

from fravel import db, i18n
from fravel.ai.client import build_prompt, parse_ideas
from fravel.core.factory import demo_bundle


def test_parse_ideas_defensive():
    text = 'Sure! [{"name":"Ueno Park","minutes":"90","note":"Big park.","indoor":false},{"name":""},{"bad":1},{"name":"X","minutes":"lots"}]'
    out = parse_ideas(text)
    assert [o["name"] for o in out] == ["Ueno Park", "X"] and out[1]["minutes"] == 90
    assert parse_ideas("no json here") == [] and parse_ideas("[not json") == []


def test_parse_ideas_clamps():
    out = parse_ideas(json.dumps([{"name": "A" * 200, "minutes": 9999}]))
    assert len(out[0]["name"]) == 80 and out[0]["minutes"] == 300


def test_prompt_has_no_personal_data(demo):
    p = build_prompt("Kyoto", "Japan", ["Culture"], "balanced", [i.title for i in demo.items], demo.trip.step_free)
    for t in demo.travellers:
        assert t.nickname not in p and t.passport_country not in p
    assert "vegetarian" not in p.lower()


def test_i18n_fallback_and_rtl():
    assert i18n.t("nav.money", "es") == "Dinero"
    assert i18n.t("nav.money", "fr") == "Money"
    assert i18n.t("no.such.key") == "no.such.key"
    assert i18n.is_rtl("ar") and not i18n.is_rtl("es")
    assert set(i18n.table("en")) == set(i18n.table("es"))


def test_db_round_trip_and_cascade(tmp_path):
    db.reset_engine(str(tmp_path / "t.db"))
    b = demo_bundle(date(2026, 12, 7))
    db.save(b, "Ravi", "created")
    token = db.ensure_token(b)
    db.save(b)
    assert db.by_token(token).id == b.trip.id
    b2 = db.load(b.trip.id)
    assert len(b2.items) == len(b.items) and len(b2.expenses) == 3
    assert [a.text for a in db.activity_feed(b.trip.id)] == ["created"]
    old = token
    db.rotate_token(b2)
    db.save(b2)
    assert db.by_token(old) is None
    db.log_event("x", b.trip.id)
    db.delete_trip(b.trip.id)
    assert db.load(b.trip.id) is None and db.events() == []
    db.reset_engine()
