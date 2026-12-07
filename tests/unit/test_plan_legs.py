from fravel.core import budget
from fravel.core.dates import day_count
from fravel.core.legs import apply_leg, chosen_index, jr_pass_check, leg_options, sorted_options
from fravel.core.plan import apply_swap, diet_fit, overlaps, pace_warnings, plan_b, swap_alternatives, time_hint
from fravel.models import Item


def test_days_count_and_last_day(maker):
    b = maker(stops=[{"city": "Tokyo", "nights": 2}, {"city": "Kyoto", "nights": 2}])
    assert day_count(b) == 5
    assert b.day_items(4)[0].title.startswith("Check out")


def test_jet_lag_day_one_light(maker):
    b = maker(long_flight=True)
    acts = [i for i in b.day_items(0) if i.kind == "activity"]
    assert len(acts) == 1 and "light" in (acts[0].note or "")


def test_short_flight_day_one_has_dinner(maker):
    b = maker(long_flight=False)
    assert any(i.kind == "food" for i in b.day_items(0))


def test_pace_changes_activity_count(maker):
    relaxed = maker(pace="relaxed", stops=[{"city": "Kyoto", "nights": 3}])
    packed = maker(pace="packed", stops=[{"city": "Kyoto", "nights": 3}])
    count = lambda b: sum(1 for i in b.day_items(1) if i.kind == "activity")  # noqa: E731
    assert count(relaxed) < count(packed)


def test_buffers_between_activities(maker):
    b = maker(stops=[{"city": "Kyoto", "nights": 3}])
    assert pace_warnings(b.day_items(1)) == []


def test_morning_activities_in_morning(demo):
    for di in range(10):
        for it in demo.day_items(di):
            if time_hint(it.title) == -1:
                assert it.start < "12:00"


def test_transfer_day_starts_with_leg(demo):
    first = demo.day_items(4)[0]
    assert first.kind == "travel" and "Tokyo → Kyoto" in first.title and first.price == 85


def test_no_repeated_activities(demo):
    titles = [i.title for i in demo.items if i.kind == "activity"]
    assert len(titles) == len(set(titles))


def test_step_free_filters_activities(maker):
    b = maker(step_free=True, stops=[{"city": "Kyoto", "nights": 3}])
    assert all(i.step_free for i in b.items if i.kind == "activity")
    assert not any("Fushimi" in i.title for i in b.items)


def test_vegetarian_dinner_prefers_fit(maker):
    b = maker(food_need="vegetarian", stops=[{"city": "Kyoto", "nights": 1}], long_flight=False)
    food = [i for i in b.items if i.kind == "food"]
    assert food and diet_fit(food[0].option_key, "vegetarian")[0] in ("ok", "ask")


def test_diet_fit_labels():
    assert diet_fit("v", "vegetarian")[0] == "ok"
    assert diet_fit("kwa", "vegetarian")[0] == "ask"
    assert diet_fit("k", "halal")[0] == "no"
    assert diet_fit("p", "nuts")[0] == "no"
    assert diet_fit("w", "gluten")[0] == "no"
    assert diet_fit("v", None) is None


def test_pace_warning_tight_day():
    items = [Item(trip_id="t", kind="activity", title=f"A{i}", start=f"{8 + 3 * i:02d}:00", end=f"{10 + 3 * i:02d}:30", place=f"p{i}") for i in range(4)]
    w = pace_warnings(items)
    assert any("tight" in x for x in w)


def test_pace_warning_overlap_and_short_gap():
    a = Item(id="a", trip_id="t", kind="activity", title="A", start="09:00", end="11:00", place="x")
    b = Item(id="b", trip_id="t", kind="activity", title="B", start="10:30", end="12:00", place="y")
    c = Item(id="c", trip_id="t", kind="activity", title="C", start="12:10", end="13:00", place="z")
    w = pace_warnings([a, b, c])
    assert any("overlaps" in x for x in w) and any("Only 10 min" in x for x in w)
    assert overlaps([a, b, c]) == {"b"}


def test_plan_b_rain_is_indoor_only(demo):
    pb = plan_b(demo, 2)
    assert pb.rain and all(a.indoor for a in pb.rain)


def test_plan_b_cancelled_gives_other_options(demo):
    pb = plan_b(demo, 4)
    assert pb.cancelled and all(i != 0 for i, _ in pb.cancelled) and pb.cancelled_from == "Tokyo"


def test_plan_b_unwell_has_sos(demo):
    pb = plan_b(demo, 1)
    assert ("Police", "110") in pb.sos and len(pb.lighter) == 1


def test_swaps_exclude_used(demo):
    it = next(i for i in demo.day_items(1) if i.kind == "activity")
    alts = swap_alternatives(demo, it)
    used = {i.title for i in demo.items}
    assert alts and all(a.name not in used for a in alts) and len(alts) <= 6


def test_food_swap_offers_food(demo):
    it = next(i for i in demo.day_items(1) if i.kind == "food")
    alts = swap_alternatives(demo, it)
    assert alts and all(hasattr(a, "flags") for a in alts)


def test_apply_swap_replaces(demo):
    it = next(i for i in demo.day_items(1) if i.kind == "activity")
    alt = swap_alternatives(demo, it)[0]
    apply_swap(demo, it, alt)
    assert it.title == alt.name and it.trust == "ESTIMATED"


def test_leg_options_both_directions():
    assert leg_options("Japan", "Kyoto", "Tokyo")[0].name == leg_options("Japan", "Tokyo", "Kyoto")[0].name


def test_leg_fallback_single_option():
    opts = leg_options("Peru", "Lima", "Cusco")
    assert len(opts) == 1 and opts[0].recommended


def test_sort_orders():
    opts = leg_options("Japan", "Tokyo", "Kyoto")
    assert sorted_options(opts, "price")[0][1].name.startswith("Night")
    assert sorted_options(opts, "time")[0][1].name.startswith("Shinkansen")
    assert sorted_options(opts, "comfort")[0][1].comfort == 5
    assert sorted_options(opts, "recommended")[0][1].recommended


def test_apply_leg_rewrites_item_and_lowers_budget(demo):
    before = budget.plan(demo).pp
    it = apply_leg(demo, 1, 1)
    assert "Night highway bus" in it.title and it.price == 30 and it.end == "18:00" and chosen_index(demo, 1) == 1
    assert budget.plan(demo).pp < before


def test_jr_pass_tokyo_kyoto_single_tickets_cheaper(demo):
    v = jr_pass_check(demo)
    assert v and not v.worth_it and v.days == 7 and v.pass_yen == 50000 and v.agent_yen == 53000


def test_jr_pass_long_trip_can_pay_off(maker):
    b = maker(stops=[{"city": "Tokyo", "nights": 1}, {"city": "Kanazawa", "nights": 1}, {"city": "Kyoto", "nights": 1}, {"city": "Hiroshima", "nights": 1},
                     {"city": "Osaka", "nights": 1}, {"city": "Tokyo", "nights": 1}])
    v = jr_pass_check(b)
    assert v.worth_it and v.total_yen > 50000


def test_jr_pass_excludes_hakone(maker):
    b = maker(stops=[{"city": "Tokyo", "nights": 1}, {"city": "Hakone", "nights": 1}])
    assert jr_pass_check(b).legs == []


def test_jr_pass_not_for_vietnam(maker):
    assert jr_pass_check(maker(dest="Vietnam", stops=[{"city": "Hanoi", "nights": 2}])) is None


def test_set_time_moves_item_and_keeps_length():
    from fravel.core.plan import set_time
    it = Item(trip_id="t", kind="activity", title="A", start="09:00", end="10:30")
    set_time(it, "14:15", 45)
    assert (it.start, it.end) == ("14:15", "15:00")


def test_set_time_rejects_bad_input():
    import pytest

    from fravel.core.plan import set_time
    it = Item(trip_id="t", kind="activity", title="A", start="09:00", end="10:30")
    for start, mins in (("9", 60), ("25:00", 60), ("ab:cd", 60), ("10:00", 0), ("10:00", 800)):
        with pytest.raises(ValueError):
            set_time(it, start, mins)
    assert it.start == "09:00"


def test_set_time_clamps_to_end_of_day():
    from fravel.core.plan import set_time
    it = Item(trip_id="t", kind="activity", title="A")
    set_time(it, "23:30", 120)
    assert it.end == "23:59"


def test_set_time_overlap_shows_in_pace_check(demo):
    from fravel.core.plan import set_time
    items = [i for i in demo.day_items(1) if i.kind == "activity"]
    set_time(items[1], items[0].start, 60)
    assert overlaps(demo.day_items(1))
