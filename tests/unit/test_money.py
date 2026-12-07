import json

import pytest

from fravel.core import budget
from fravel.core.settle import balances, settle, settle_text
from fravel.models import Expense, Traveller, Trip, TripBundle


def test_plan_levels_increase(demo):
    lv = budget.levels_compared(demo)
    assert [k for k, *_ in lv] == ["save", "balanced", "comfort"]
    assert lv[0][2] < lv[1][2] < lv[2][2]


def test_plan_group_is_pp_times_people(demo):
    p = budget.plan(demo)
    assert p.group == pytest.approx(p.pp * 4, rel=1e-6) and p.people == 4


def test_confirmed_counts_bookings_and_expenses(demo):
    rates = budget.fx_rates(demo)
    exp = sum(e.amount for e in demo.expenses) / rates["JPY"]
    assert budget.confirmed(demo) == pytest.approx(600 + exp, abs=0.05)


def test_still_to_pay_never_negative(demo):
    demo.expenses[0].amount = 99_999_999
    assert budget.still_to_pay(demo) == 0


def test_limit_check_over_and_under(demo):
    demo.trip.max_pp_eur = 500
    assert budget.limit_check(demo).over
    demo.trip.max_pp_eur = 50_000
    lc = budget.limit_check(demo)
    assert not lc.over and lc.diff_pp < 0
    demo.trip.max_pp_eur = None
    assert budget.limit_check(demo) is None


def test_cheaper_swaps_group_saving(demo):
    swaps = budget.cheaper_swaps(demo)
    leg = next(s for s in swaps if s.kind == "leg")
    assert leg.save_group == pytest.approx((85 - 30) * 4)
    assert any(s.kind == "stay" for s in swaps)


def test_booked_stay_is_not_offered_as_swap(demo):
    assert not any(s.kind == "stay" and s.stop_order == 0 for s in budget.cheaper_swaps(demo))


def test_overrides_and_reset(demo):
    demo.trip.budget_overrides = json.dumps({"food": 100})
    assert budget.plan(demo).per["food"] == 100
    demo.trip.budget_overrides = "{}"
    assert budget.plan(demo).per["food"] != 100


def test_extras_add_to_other(demo):
    base = budget.plan(demo).per["other"]
    demo.trip.extras = json.dumps(["insurance"])
    assert budget.plan(demo).per["other"] == pytest.approx(base + 40, abs=0.01)


def test_luggage_extra_only_japan(demo, maker):
    assert any(e[0] == "luggage" for e in budget.available_extras(demo))
    assert not any(e[0] == "luggage" for e in budget.available_extras(maker(dest="Vietnam", stops=[{"city": "Hanoi", "nights": 2}])))


def test_convert_and_fx_override(demo):
    r = budget.fx_rates(demo)
    assert budget.convert(100, "EUR", "JPY", r) == pytest.approx(100 * r["JPY"])
    demo.trip.fx_overrides = json.dumps({"JPY": 200})
    assert budget.fx_rates(demo)["JPY"] == 200


def test_rooms_round_up(demo, maker):
    assert budget.rooms(demo) == 2
    assert budget.rooms(maker()) == 1


def _bundle(*expenses):
    t = Trip(id="t")
    a, b, c = Traveller(id="a", trip_id="t", nickname="A"), Traveller(id="b", trip_id="t", nickname="B"), Traveller(id="c", trip_id="t", nickname="C")
    return TripBundle(t, [a, b, c], expenses=[Expense(trip_id="t", **e) for e in expenses])


def test_balances_sum_to_zero():
    b = _bundle({"amount": 90, "currency": "EUR", "paid_by": "a", "split_between": "a,b,c"}, {"amount": 30, "currency": "EUR", "paid_by": "b", "split_between": "a,b"})
    bal = balances(b)
    assert sum(bal.values()) == pytest.approx(0, abs=0.02) and bal["a"] == pytest.approx(45)


def test_settle_minimum_transfers():
    b = _bundle({"amount": 90, "currency": "EUR", "paid_by": "a", "split_between": "a,b,c"})
    moves = settle(balances(b))
    assert len(moves) == 2 and all(to == "a" and amt == pytest.approx(30) for _, to, amt in moves)


def test_settle_nothing_owed():
    assert settle({"a": 0.0, "b": 0.0}) == []
    assert "All settled" in settle_text(_bundle(), [], str)


def test_empty_split_means_everyone():
    b = _bundle({"amount": 30, "currency": "EUR", "paid_by": "a", "split_between": ""})
    assert balances(b)["b"] == pytest.approx(-10)


def test_per_traveller(demo):
    rows = budget.per_traveller(demo)
    assert len(rows) == 4 and rows[0][0] == "Ravi" and rows[0][1] > 0
