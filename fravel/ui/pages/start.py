"""Home (my trips), the 5-step wizard, import, and joining by share link."""
from __future__ import annotations

from datetime import date
from typing import Any

from nicegui import events, ui

from fravel import db
from fravel.core.dates import add_days, fmt, nights
from fravel.core.entry import PASSPORTS
from fravel.core.export import from_dict
from fravel.core.factory import create_bundle, demo_bundle
from fravel.core.validate import validate_import, validate_wizard
from fravel.data_loader import ref
from fravel.ui import state
from fravel.ui.components import btn, e, html, opt_button, shell, toggle_chip
from fravel.ui.illustrations import HERO

DIETS = [("", "None"), ("vegetarian", "Vegetarian"), ("halal", "Halal"), ("nuts", "No nuts"), ("gluten", "No gluten")]


def open_demo() -> None:
    b = demo_bundle(date.today())
    db.save(b, "FRAVEL", "Example trip created")
    state.add_trip(b.trip.id)
    state.set_me(b.trip.id, b.travellers[0].id)
    db.log_event("demo_opened", b.trip.id)
    ui.navigate.to(f"/trip/{b.trip.id}")


async def handle_import(ev: events.UploadEventArguments) -> None:
    raw = await ev.file.read()
    ok, data = validate_import(raw)
    if not ok or not isinstance(data, dict):
        ui.notify(str(data), type="negative")
        return
    b = from_dict(data)
    db.save(b, "You", "Imported from a file")
    state.add_trip(b.trip.id)
    db.log_event("trip_imported", b.trip.id)
    ui.navigate.to(f"/trip/{b.trip.id}")


def home_page() -> None:
    tr = state.tr
    main = shell()
    with main:
        with ui.element("section").classes("hero rise"):
            ui.html(HERO, sanitize=False).classes("art")
            with ui.element("div").classes("in"):
                html(f'<span class="kicker">{e(tr("home.kicker"))}</span><h1>{e(tr("home.title"))}</h1><p>{e(tr("home.lead"))}</p>')
                with ui.element("div").classes("row"):
                    btn(tr("home.start"), lambda: ui.navigate.to("/new"), "pri", "xl").props("id=start")
                    btn(tr("home.example"), open_demo, "glass", "xl").props("id=demo")
        html(f'<div class="sec row between"><h2>{e(tr("home.mytrips"))}</h2></div>')
        rows = db.list_trips(state.trips())
        if not rows:
            html(f'<p class="mut">{e(tr("home.none"))}</p>')
        with ui.element("div").classes("grid2"):
            for t in rows:
                cities = ""
                b = db.load(t.id)
                if b:
                    cities = " → ".join(s.city for s in b.ordered_stops())
                n = nights(b) if b else 0
                html(f'''<a class="card" href="/trip/{e(t.id)}" style="text-decoration:none;color:inherit">
                  <span class="mut fs-s">{e(t.destination)} · {e(fmt(t.start_date, state.loc()))} · {n} nights</span>
                  <h3>{e(t.name)}</h3><span class="mut fs-s">{e(cities)}</span></a>''')
        with ui.element("div").classes("sec card"):
            html(f'<h3>{e(tr("home.import"))}</h3><p class="mut fs-s">A .json file exported from FRAVEL (2 MB at most). It gets fresh ids; share links are never inside it.</p>')
            ui.upload(on_upload=handle_import, auto_upload=True, max_file_size=2 * 1024 * 1024).props('accept=".json,application/json" flat bordered label="Choose file"')


STEPS = ["w.who", "w.where", "w.when", "w.style", "w.check"]


def wizard_page() -> None:
    tr = state.tr
    today = date.today()
    d: dict = {"kind": "solo", "travellers": [{"nickname": "", "passport": "", "expiry": ""}], "dest": "Japan", "dest_name": "",
               "stops": [{"city": "Tokyo", "nights": 4}, {"city": "Kyoto", "nights": 3}], "start": add_days(today, 120).isoformat(),
               "long_flight": True, "level": "balanced", "pace": "balanced", "interests": ["c", "f"], "food_need": "", "step_free": False}
    st: dict[str, Any] = {"step": 0, "errors": {}}
    main = shell()

    def step_fields(i: int) -> set[str]:
        return [{"travellers", "nickname", "passport", "expiry"}, {"dest_name", "stops", "city", "nights"}, {"start"}, set(), set()][i]

    def errors_for(i: int) -> dict[str, str]:
        errs = validate_wizard(d, today)
        prefixes = step_fields(i)
        return {k: v for k, v in errs.items() if any(k.startswith(p) for p in prefixes)} if i < 4 else errs

    def go(delta: int) -> None:
        if delta > 0:
            st["errors"] = errors_for(st["step"])
            if st["errors"]:
                body.refresh()
                return
        st["step"] = max(0, min(4, st["step"] + delta))
        st["errors"] = {}
        body.refresh()

    def create() -> None:
        errs = validate_wizard(d, today)
        if errs:
            st["errors"] = errs
            body.refresh()
            return
        b = create_bundle(d)
        db.save(b, b.travellers[0].nickname, "Trip created")
        state.add_trip(b.trip.id)
        state.set_me(b.trip.id, b.travellers[0].id)
        db.log_event("trip_created", b.trip.id, group=b.trip.is_group, dest=b.trip.destination, cities=len(b.stops))
        ui.navigate.to(f"/trip/{b.trip.id}")

    def err(key: str) -> None:
        if key in st["errors"]:
            html(f'<p class="err" role="alert">{e(st["errors"][key])}</p>')

    @ui.refreshable
    def body() -> None:
        i = st["step"]
        html('<div class="steps" aria-label="Steps">' + "".join(
            f'<div class="st {"done" if k < i else "on" if k == i else ""}"><i>{"✓" if k < i else k + 1}</i>{e(tr(s))}</div>' for k, s in enumerate(STEPS)) + "</div>")
        with ui.element("div").classes("card slide"):
            [who, where, when, style, check][i]()

    def set_kind(k: str) -> None:
        d["kind"] = k
        if k == "solo":
            d["travellers"] = d["travellers"][:1]
        body.refresh()

    def who() -> None:
        html(f"<h2>{e(tr('w.who.q'))}</h2>")
        with ui.element("div").classes("grid2"):
            opt_button(tr("w.solo"), tr("w.solo.s"), d["kind"] == "solo", lambda: set_kind("solo"))
            opt_button(tr("w.group"), tr("w.group.s"), d["kind"] == "group", lambda: set_kind("group"))
        html(f'<p class="mut fs-s">{e(tr("w.privacy"))}</p>')
        for n, t in enumerate(d["travellers"]):
            with ui.element("div").classes("soft stack").style("gap:8px"):
                with ui.element("div").classes("grid3"):
                    ui.input(tr("w.nickname"), placeholder="e.g. Ravi").bind_value(t, "nickname").props(f"outlined maxlength=40 id=nick{n}")
                    ui.select(PASSPORTS + ["Other"], label=tr("w.passport"), with_input=True).bind_value(t, "passport").props(f"outlined id=pass{n}")
                    ui.input(tr("w.expiry")).bind_value(t, "expiry").props("outlined type=date")
                err(f"nickname{n}")
                err(f"passport{n}")
                err(f"expiry{n}")
                if n:
                    btn("Remove", lambda n=n: (d["travellers"].pop(n), body.refresh()), "link")
        if d["kind"] == "group" and len(d["travellers"]) < 12:
            btn(tr("w.add"), lambda: (d["travellers"].append({"nickname": "", "passport": "", "expiry": ""}), body.refresh()), "ghost").props("id=addtrav")
        err("travellers")

    def set_dest(name: str) -> None:
        d["dest"] = name
        dest = ref().dest(name)
        d["stops"] = [{"city": list(dest.cities)[0], "nights": 3}] if dest else [{"city": "", "nights": 3}]
        body.refresh()

    def where() -> None:
        html(f"<h2>{e(tr('w.where.q'))}</h2>")
        with ui.element("div").classes("grid3"):
            for name, sub in (("Japan", "Full guide, legs and rules"), ("Vietnam", "Full guide, legs and rules"), ("Other", "Basic plan; rules marked Check")):
                opt_button(name, sub, d["dest"] == name, lambda n=name: set_dest(n))
        if d["dest"] == "Other":
            ui.input("Country or region").bind_value(d, "dest_name").props("outlined")
            err("dest_name")
        dest = ref().dest(d["dest"])
        for n, s in enumerate(d["stops"]):
            with ui.element("div").classes("row"):
                if dest:
                    ui.select(list(dest.cities), label=f"{tr('w.city')} {n + 1}").bind_value(s, "city").props("outlined").style("flex:1 1 200px")
                else:
                    ui.input(f"{tr('w.city')} {n + 1}").bind_value(s, "city").props("outlined").style("flex:1 1 200px")
                ui.number(tr("w.nights"), min=1, max=30, step=1, format="%d").bind_value(s, "nights", forward=lambda v: int(v or 1)).props("outlined").style("width:120px")
                if n:
                    btn("Remove", lambda n=n: (d["stops"].pop(n), body.refresh()), "link")
            err(f"city{n}")
            err(f"nights{n}")
        if len(d["stops"]) < 8:
            btn(tr("w.addcity"), lambda: (d["stops"].append({"city": "", "nights": 2}), body.refresh()), "ghost")
        err("stops")
        total = sum(int(s.get("nights") or 0) for s in d["stops"])
        html(f'<p class="mut fs-s">{total} nights in total.</p>')

    def when() -> None:
        html(f"<h2>{e(tr('w.when.q'))}</h2>")
        ui.input(tr("w.start")).bind_value(d, "start").props("outlined type=date id=start-date").style("max-width:260px")
        err("start")
        ui.checkbox(tr("w.longflight")).bind_value(d, "long_flight")
        html('<p class="mut fs-s">We only ask how long the flight is, not where you fly from.</p>')

    def flip(lst: list, code: str) -> None:
        lst.remove(code) if code in lst else lst.append(code)
        body.refresh()

    def style() -> None:
        html(f"<h2>{e(tr('w.style.q'))}</h2><h3>{e(tr('w.level'))}</h3>")
        with ui.element("div").classes("grid3"):
            for k, t, sub in (("save", "Save money", "Hostels, buses, street food"), ("balanced", "Balanced", "3-star hotels, trains"), ("comfort", "Comfort first", "4–5 stars, fast trains")):
                opt_button(t, sub, d["level"] == k, lambda k=k: (d.update(level=k), body.refresh()))
        html(f"<h3>{e(tr('w.pace'))}</h3>")
        with ui.element("div").classes("row"):
            for k in ("relaxed", "balanced", "packed"):
                toggle_chip(tr(f"p.{k}"), d["pace"] == k, lambda k=k: (d.update(pace=k), body.refresh()))
        html(f"<h3>{e(tr('w.interests'))}</h3>")
        with ui.element("div").classes("row"):
            for code, label in ref().interests:
                toggle_chip(label, code in d["interests"], lambda c=code: flip(d["interests"], c))
        html(f"<h3>{e(tr('w.food'))}</h3>")
        with ui.element("div").classes("row"):
            for k, label in DIETS:
                toggle_chip(label, d["food_need"] == k, lambda k=k: (d.update(food_need=k), body.refresh()))
        ui.checkbox(tr("w.stepfree")).bind_value(d, "step_free")
        html('<p class="mut fs-s">Food needs and step-free are optional and used only to pick places. You can delete them any time.</p>')

    def check() -> None:
        html(f"<h2>{e(tr('w.check.q'))}</h2>")
        dest = d["dest_name"] if d["dest"] == "Other" else d["dest"]
        trav = ", ".join(f'{t["nickname"] or "Me"} ({t["passport"]})' for t in d["travellers"])
        route = " → ".join(f'{s["city"]} {s["nights"]}n' for s in d["stops"])
        rows = [("Who", trav), ("Where", f"{dest}: {route}"), ("Arrive", d["start"]), ("Style", f'{d["level"]}, {d["pace"]} pace')]
        html('<table class="t">' + "".join(f"<tr><th>{e(k)}</th><td>{e(v)}</td></tr>" for k, v in rows) + "</table>")
        for v in st["errors"].values():
            html(f'<p class="err" role="alert">{e(v)}</p>')
        html('<p class="mut fs-s">Every fact in your plan is labelled: <b>Verified</b> (with a source and a check date), <b>Estimate</b>, <b>Pending</b> or <b>Check</b>.</p>')

    with main:
        html('<h1 style="font-size:32px">Plan a trip</h1>')
        body()
        with ui.element("div").classes("row between").style("margin-top:14px"):
            btn(tr("w.back"), lambda: go(-1), "ghost").props("id=back")
            nxt = ui.element("div")
            with nxt:
                btn(tr("w.next"), lambda: go(1), "ink", "xl").props("id=next").bind_visibility_from(st, "step", backward=lambda s: s < 4)
                btn(tr("w.create"), create, "pri", "xl").props("id=create").bind_visibility_from(st, "step", backward=lambda s: s == 4)


def join_page(token: str) -> None:
    trip = db.by_token(token)
    if not trip:
        from fravel.ui.components import not_found
        not_found()
        return
    b = db.load(trip.id)
    if not b:
        from fravel.ui.components import not_found
        not_found()
        return
    main = shell()
    with main:
        with ui.element("div").classes("card").style("max-width:640px;margin:0 auto"):
            html(f'<span class="kicker">You are invited</span><h2>{e(trip.name)}</h2><p class="mut">Which traveller are you? '
                 "We remember it on this device only, so the app can show your to-dos.</p>")
            for t in b.travellers:
                def claim(t=t) -> None:
                    state.add_trip(trip.id)
                    state.set_me(trip.id, t.id)
                    b2 = db.load(trip.id)
                    if not b2:
                        return
                    trav = b2.traveller(t.id)
                    if trav:
                        trav.device_id = state.device()
                    db.save(b2, t.nickname, f"{t.nickname} joined")
                    db.log_event("joined", trip.id)
                    ui.navigate.to(f"/trip/{trip.id}")
                btn(f"I'm {t.nickname}", claim, "ghost")
            def view_only() -> None:
                state.add_trip(trip.id)
                ui.navigate.to(f"/trip/{trip.id}")
            btn("Just look", view_only, "link")
