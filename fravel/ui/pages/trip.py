"""Trip home (phase-aware), day plan, Today mode, route and stays."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from nicegui import ui

from fravel import config, db
from fravel.ai import ideas
from fravel.core import budget
from fravel.core.dates import day_count, day_date, duration_text, end_date, fmt, stop_start_index
from fravel.core.legs import apply_leg, chosen_index, hours_text, jr_pass_check, leg_options, sorted_options
from fravel.core.money_input import amount_message, to_major
from fravel.core.phase import days_to_go, phase, today_view
from fravel.core.plan import apply_swap, diet_fit, item_minutes, overlaps, pace_warnings, plan_b, set_time, swap_alternatives
from fravel.core.tasks import next_task, readiness, set_done
from fravel.data_loader import ref
from fravel.models import Item
from fravel.ui import state
from fravel.ui.components import amount_input, btn, confirm, e, html, kv, money, progress, section, shell, toggle_chip, trust_chip
from fravel.ui.icons import MODE_ICON, icon
from fravel.ui.illustrations import HERO
from fravel.ui.pages.common import day_label, load, save, today, watch

PHASE_HINT = {"shaping": "More than 60 days to go: decide the shape, start anything slow like visas.",
              "booking": "60 to 15 days to go: book stays and journeys while there is choice.",
              "ready": "Two weeks to go: offline copies, last to-dos, a Plan B.",
              "on_trip": "You're travelling: now, next, and help if something goes wrong.",
              "after": "Home again: settle up and keep what you learned."}
KIND_ICON = {"activity": "pin", "food": "food", "travel": "train", "logistics": "bed", "flight": "plane"}


def maps_link(place: str | None) -> str:
    if not place:
        return ""
    from urllib.parse import quote
    return f'<a href="https://www.google.com/maps/search/?api=1&query={quote(place)}" target="_blank" rel="noopener">Open in maps</a>'


# ------------------------------------------------------------------ home

def home(tid: str) -> None:
    b = load(tid)
    if not b:
        return
    tr = state.tr
    ph = phase(b, today())
    main = shell("nav.home", tid, b.trip.name)
    with main:
        watch(b)
        d2g = days_to_go(b, today())
        r = readiness(b)
        cities = " → ".join(s.city for s in b.ordered_stops())
        with ui.element("section").classes("hero rise"):
            ui.html(HERO, sanitize=False).classes("art")
            with ui.element("div").classes("in"):
                html(f'<span class="kicker">{e(tr("phase." + ph))}</span><h1 id="trip-title">{e(b.trip.name)}</h1>'
                     f'<p>{e(fmt(b.trip.start_date, state.loc()))} – {e(fmt(end_date(b), state.loc()))} · {e(cities)}</p>')
                cd: list[tuple[object, str]] = []
                if ph in ("shaping", "booking", "ready"):
                    cd.append((d2g, tr("t.togo")))
                cd += [(day_count(b), tr("t.days")), (f"{r.pct}%", tr("t.ready"))]
                html('<div class="cd">' + "".join(f"<div><b>{e(v)}</b><span>{e(k)}</span></div>" for v, k in cd) + "</div>")
                with ui.element("div").classes("row"):
                    if ph == "on_trip":
                        btn(tr("b.today"), lambda: ui.navigate.to(f"/trip/{tid}/today"), "pri", "xl").props("id=today")
                    elif ph == "after":
                        btn("See the trip summary", lambda: ui.navigate.to(f"/trip/{tid}/after"), "pri", "xl")
                    else:
                        btn("Open the day plan", lambda: ui.navigate.to(f"/trip/{tid}/plan"), "ink", "xl")
        with ui.element("div").classes("grid2 sec"):
            # next thing to do + readiness
            with ui.element("div").classes("card").props("id=next-card"):
                html(f'<h3>{e(tr("t.next"))}</h3>')
                progress(r.pct, tr("t.ready"))
                html(f'<p class="mut fs-s">{r.done} of {r.total} done · {r.left} left</p>')
                nt = next_task(b)
                if nt:
                    owner = b.traveller(nt.owner_id or "")
                    html(f'<div class="{"redbox" if nt.critical else "soft"}"><b>{e(nt.text)}</b><br><span class="fs-s mut">By {e(fmt(nt.due, state.loc()))}'
                         + (f' · latest safe {e(fmt(nt.latest_safe, state.loc()))}' if nt.latest_safe else "") + (f" · {e(owner.nickname)}" if owner else "") + "</span></div>")

                    def done(key: str = nt.key) -> None:
                        set_done(b, key, True)
                        save(b, "Marked a to-do done")
                        db.log_event("task_done", tid)
                        ui.navigate.reload()
                    with ui.element("div").classes("row"):
                        btn(tr("t.done"), done, "ink", "sm").props("id=next-done")
                        btn("All to-dos", lambda: ui.navigate.to(f"/trip/{tid}/papers"), "link")
                else:
                    html('<p>Everything on the list is done. 🎌</p>')
            with ui.element("div").classes("card"):
                p = budget.plan(b)
                html(f'<h3>{e(tr("t.budget"))}</h3><div class="row" style="align-items:baseline"><span class="big">{money(p.pp)}</span>'
                     f'<span class="mut">{e(tr("t.pp"))} {trust_chip("ESTIMATED")}</span></div>'
                     + kv([(tr("t.group"), money(p.group)), (tr("t.confirmed"), money(budget.confirmed(b))), (tr("t.topay"), money(budget.still_to_pay(b)))]))
                lc = budget.limit_check(b)
                if lc and lc.over:
                    html(f'<div class="warnbox">Over your limit by {money(lc.diff_pp)} per person. See cheaper swaps in Money.</div>')
                btn("Open money", lambda: ui.navigate.to(f"/trip/{tid}/money"), "link")
        section("What matters now", PHASE_HINT[ph])
        with ui.element("div").classes("grid3"):
            for title, sub, path in phase_actions(ph):
                html(f'<a class="card" href="/trip/{e(tid)}{path}" style="text-decoration:none;color:inherit"><h3>{e(title)}</h3><p class="mut fs-s">{e(sub)}</p></a>')
        section("Route")
        with ui.element("div").classes("card"):
            html(route_svg(b))
            rows = []
            for so, s in enumerate(b.ordered_stops()):
                start = day_date(b, stop_start_index(b, so))
                rows.append(f'<tr><td><b>{e(s.city)}</b></td><td>{s.nights} nights</td><td class="mut">{e(fmt(start, state.loc()))}</td></tr>')
            html('<table class="t">' + "".join(rows) + "</table>")


def phase_actions(ph: str) -> list[tuple[str, str, str]]:
    return {
        "shaping": [("Shape the route", "Cities, nights and how you travel between them.", "/route"), ("Check papers", "Visas and passports first: they take longest.", "/papers"),
                    ("Set a budget limit", "See where the money goes and cheaper swaps.", "/money")],
        "booking": [("Book the stays", "Each city, three levels, with the reference when booked.", "/stays"), ("To-dos with dates", "Flights, insurance, visas — who does what.", "/papers"),
                    ("Decide together", "Votes with a deadline and a decision log.", "/group")],
        "ready": [("Offline pack", "PDF and page with addresses, numbers and the plan.", "/guide"), ("Last to-dos", "Packing, copies, eSIM, Visit Japan Web.", "/papers"),
                  ("Plan B", "Rain, a cancelled train, or someone unwell.", "/plan")],
        "on_trip": [("Today mode", "Now and next, big and simple.", "/today"), ("Log a cost", "Who paid, split between whom.", "/money"), ("Emergency numbers", "And the phrases you need.", "/guide")],
        "after": [("Trip summary", "Spent against plan, settle up, rate the trip.", "/after"), ("Settle up", "The fewest transfers so everyone is even.", "/money"),
                  ("Export", "Keep the plan as a file.", "/guide")],
    }[ph]


def route_svg(b) -> str:
    """Schematic map from the cities' coordinates (no map tiles needed, works offline)."""
    stops = b.ordered_stops()
    pts = []
    for s in stops:
        c = ref().city(b.trip.destination, s.city)
        if c:
            pts.append((s.city, c.coords[0], c.coords[1]))
    if not pts:
        return ""
    lats, lngs = [p[1] for p in pts], [p[2] for p in pts]
    pad = 0.6
    la0, la1, lo0, lo1 = min(lats) - pad, max(lats) + pad, min(lngs) - pad, max(lngs) + pad
    w, h = 460, 230
    sx = lambda lng: 24 + (lng - lo0) / max(lo1 - lo0, 0.01) * (w - 120)  # noqa: E731
    sy = lambda lat: 20 + (la1 - lat) / max(la1 - la0, 0.01) * (h - 40)  # noqa: E731
    path = " ".join(f"{'M' if i == 0 else 'L'}{sx(p[2]):.0f},{sy(p[1]):.0f}" for i, p in enumerate(pts))
    dots = "".join(f'<circle cx="{sx(p[2]):.0f}" cy="{sy(p[1]):.0f}" r="11" fill="{"#B7282E" if i == 0 else "var(--ink)"}"/>'
                   f'<text class="mnum" x="{sx(p[2]):.0f}" y="{sy(p[1]) + 4:.0f}" text-anchor="middle">{i + 1}</text>'
                   f'<text class="mlabel" x="{sx(p[2]) + 16:.0f}" y="{sy(p[1]) + 5:.0f}">{e(p[0])}</text>' for i, p in enumerate(pts))
    return (f'<div class="svgmap soft" role="img" aria-label="Route: {e(" to ".join(p[0] for p in pts))}"><svg viewBox="0 0 {w} {h}">'
            f'<path d="{path}" fill="none" stroke="var(--mut)" stroke-width="2.5" stroke-dasharray="6 6"/>{dots}</svg></div>')


# ------------------------------------------------------------------ day plan

def plan_page(tid: str, day: int = 0) -> None:
    b = load(tid)
    if not b:
        return
    n = day_count(b)
    st = {"day": max(0, min(day, n - 1))}
    main = shell("nav.plan", tid, b.trip.name)

    def pick(di: int) -> None:
        st["day"] = di
        strip.refresh()
        body.refresh()

    @ui.refreshable
    def strip() -> None:
        with ui.element("div").classes("strip").props('role=group aria-label="Days"'):
            for di in range(n):
                date_s, city = day_label(b, di)
                el = ui.element("button").classes("dchip").props(f'type=button aria-pressed={"true" if di == st["day"] else "false"} id=day{di}')
                with el:
                    html(f"<span>{e(date_s)}</span><b>{di + 1}</b><span>{e(city)}</span>", tag="span")
                el.on("click", lambda _=None, di=di: pick(di))

    def swap_dialog(it: Item) -> None:
        alts = swap_alternatives(b, it)
        with ui.dialog() as dlg, ui.card().classes("card").style("min-width:min(92vw,520px)"):
            html(f"<h3>Swap “{e(it.title)}”</h3><p class='mut fs-s'>Unused places of the same kind in this city.</p>")
            if not alts:
                html("<p>No other places left in this city.</p>")
            for a in alts:
                sub = a.note or ""
                if hasattr(a, "flags"):
                    fit = diet_fit(a.flags, b.trip.food_need)
                    if fit:
                        sub = f"{fit[1]} · {sub}"
                else:
                    sub = f"{money(a.cost_eur) if a.cost_eur else 'Free'} · {'indoor · ' if a.indoor else ''}{sub}"

                def choose(a=a) -> None:
                    apply_swap(b, it, a)
                    save(b, f"Swapped in {a.name}")
                    db.log_event("swap", tid)
                    dlg.close()
                    body.refresh()
                with ui.element("div").classes("soft row between"):
                    html(f"<div><b>{e(a.name)}</b><br><span class='fs-s mut'>{e(sub)}</span></div>")
                    btn("Choose", choose, "ink", "sm")
            btn("Cancel", dlg.close, "link")
        dlg.open()

    def remove(it: Item) -> None:
        b.items.remove(it)
        save(b, f"Removed {it.title}")
        body.refresh()

    def add_dialog() -> None:
        f: dict[str, Any] = {"title": "", "start": "15:00", "minutes": 90}
        with ui.dialog() as dlg, ui.card().classes("card").style("min-width:min(92vw,420px)"):
            html("<h3>Add to this day</h3>")
            ui.input("What").bind_value(f, "title").props("outlined maxlength=80 autofocus")
            ui.input("Start").bind_value(f, "start").props("outlined type=time")
            ui.number("Minutes", min=15, max=600, step=15).bind_value(f, "minutes").props("outlined")

            def ok() -> None:
                if not f["title"].strip():
                    ui.notify("Type what you will do.", type="warning")
                    return
                from fravel.core.dates import from_min, to_min
                s = f["start"] or "15:00"
                b.items.append(Item(trip_id=b.trip.id, day_index=st["day"], kind="activity", title=f["title"].strip(), start=s,
                                    end=from_min(to_min(s) + int(f["minutes"] or 60)), trust="ESTIMATED", place=f'{f["title"].strip()}, {day_label(b, st["day"])[1]}'))
                save(b, f'Added {f["title"].strip()}')
                dlg.close()
                body.refresh()
            with ui.element("div").classes("row"):
                btn("Add", ok, "ink")
                btn("Cancel", dlg.close, "link")
        dlg.open()

    def time_dialog(it: Item) -> None:
        f: dict[str, Any] = {"start": it.start or "10:00", "minutes": item_minutes(it) or 60}
        with ui.dialog() as dlg, ui.card().classes("card").style("min-width:min(92vw,380px)"):
            html(f"<h3>Change the time</h3><p class='mut fs-s'>{e(it.title)}</p>")
            ui.input("Start").bind_value(f, "start").props("outlined type=time id=edit-start")
            ui.number("Minutes", min=5, max=720, step=15).bind_value(f, "minutes").props("outlined id=edit-minutes")
            msg = html("")

            def ok() -> None:
                try:
                    set_time(it, f["start"] or "", int(f["minutes"] or 0))
                except ValueError as ex:
                    msg.set_content(f"<p class='err' role='alert'>{e(ex)}</p>")
                    return
                save(b, f"Moved {it.title} to {it.start}")
                dlg.close()
                body.refresh()
            with ui.element("div").classes("row"):
                btn("Save time", ok, "ink").props("id=save-time")
                btn("Cancel", dlg.close, "link")
        dlg.open()

    def planb_dialog() -> None:
        pb = plan_b(b, st["day"])
        with ui.dialog() as dlg, ui.card().classes("card").style("min-width:min(92vw,560px)"):
            html("<h3>Plan B for this day</h3>")
            html(f'<h4>{icon("rain")} If it rains</h4>')
            if pb.rain:
                html("<ul>" + "".join(f"<li><b>{e(a.name)}</b> <span class='mut fs-s'>{e(a.note)}</span></li>" for a in pb.rain) + "</ul>")
            else:
                html("<p class='mut'>No indoor places left in this city — museums and cafés near your stay are a safe bet.</p>")
            if pb.cancelled:
                html(f"<h4>{icon('train')} If the journey from {e(pb.cancelled_from)} is cancelled</h4><ul>"
                     + "".join(f"<li>{e(o.name)} · {e(hours_text(o.hours))} · {money(o.eur)} {trust_chip('ESTIMATED')}</li>" for _, o in pb.cancelled) + "</ul>")
            html(f"<h4>{icon('shield')} If someone is unwell</h4><p class='fs-s'>Drop to one easy thing"
                 + (f" (keep “{e(pb.lighter[0].title)}”)" if pb.lighter else "") + ". Emergency numbers:</p>")
            html("<p>" + " · ".join(f"<b>{e(k)}</b> {e(v)}" for k, v in pb.sos) + "</p>")
            btn("Close", dlg.close, "ink")
        dlg.open()
        db.log_event("planb_opened", tid)

    @ui.refreshable
    def body() -> None:
        di = st["day"]
        items = b.day_items(di)
        date_s, city = day_label(b, di)
        with ui.element("div").classes("row between"):
            html(f"<h2>Day {di + 1} · {e(city)}</h2><span class='mut'>{e(date_s)}</span>")
            with ui.element("div").classes("row"):
                btn(state.tr("b.planb"), planb_dialog, "ghost", "sm").props("id=planb")
                btn("Add", add_dialog, "ghost", "sm")
                if config.anthropic_key():
                    btn("Ideas (AI)", lambda: ideas.dialog(b, di, body.refresh), "ghost", "sm")
        warns = pace_warnings(items)
        if warns:
            html('<div class="warnbox" role="status"><b>Pace check</b><ul style="margin:4px 0 0">' + "".join(f"<li>{e(w)}</li>" for w in warns) + "</ul></div>")
        bad = overlaps(items)
        with ui.element("div").classes("tl"):
            for it in items:
                end = f"<small>{e(it.end)}</small>" if it.end else ""
                row = ui.element("div").classes("tl-row").props(f"data-k={it.kind}")
                with row:
                    html(f'<div class="tl-time">{e(it.start or "")}{end}</div>')
                    with ui.element("div").classes("tl-body"):
                        with ui.element("div").classes("act"):
                            cap = []
                            if it.start and it.end:
                                cap.append(duration_text(item_minutes(it)))
                            if it.price:
                                cap.append(money(budget.to_eur(it.price, it.currency, b)))
                            if it.id in bad:
                                cap.append("⚠ overlaps")
                            with ui.expansion(it.title, caption=" · ".join(cap)).props("dense-toggle"):
                                facts = [("Kind", e(it.kind)), ("Label", trust_chip(it.trust, it.source_id))]
                                if it.kind == "food" and b.trip.food_need and it.option_key:
                                    fit = diet_fit(it.option_key, b.trip.food_need)
                                    if fit:
                                        facts.append(("Food need", e(fit[1])))
                                if it.indoor is not None:
                                    facts.append(("Rain", "Indoor" if it.indoor else "Outdoor"))
                                if it.step_free is not None:
                                    facts.append(("Step-free", "Yes" if it.step_free else "No — stairs or slopes"))
                                html(kv(facts))
                                if it.note:
                                    html(f"<p class='fs-s'>{e(it.note)}</p>")
                                html(f"<p class='fs-s'>{maps_link(it.place)}</p>")
                                with ui.element("div").classes("row"):
                                    if it.kind in ("activity", "food", "logistics"):
                                        btn("Change time", lambda it=it: time_dialog(it), "ghost", "sm")
                                    if it.kind in ("activity", "food"):
                                        btn(state.tr("b.swap"), lambda it=it: swap_dialog(it), "ghost", "sm")
                                        btn("Remove", lambda it=it: remove(it), "link")
                                    if it.kind == "travel":
                                        btn("Change how you travel", lambda: ui.navigate.to(f"/trip/{tid}/route"), "ghost", "sm")
        if not items:
            html("<p class='mut'>Nothing planned. Add something, or enjoy a free day.</p>")

    with main:
        watch(b)
        html("<h1 style='font-size:32px'>Day plan</h1>")
        strip()
        body()


# ------------------------------------------------------------------ Today mode

def today_page(tid: str) -> None:
    b = load(tid)
    if not b:
        return
    main = shell("nav.plan", tid, b.trip.name)
    db.log_event("today_opened", tid)
    with main:
        tv = today_view(b, datetime.now())
        if not tv:
            di = 0
            html("<div class='warnbox'>Your trip hasn't started — this is how Today mode will look on day 1.</div>")
            items = b.day_items(0)
            cur, nxt = (items[0] if items else None), (items[1] if len(items) > 1 else None)
        else:
            di, cur, nxt = tv.day_index, tv.current, tv.next
        date_s, city = day_label(b, di)
        html(f"<span class='kicker'>Day {di + 1} · {e(city)} · {e(date_s)}</span>")
        for label, it in (("Now", cur), ("Next", nxt)):
            with ui.element("div").classes("card").style("margin-top:12px"):
                if it:
                    html(f"<span class='mut'>{label} · {e(it.start or '')}–{e(it.end or '')}</span><p class='big'>{e(it.title)}</p>"
                         f"<p>{maps_link(it.place)}</p>")
                    if it.place:
                        def show(place: str = it.place) -> None:
                            with ui.dialog().props("maximized") as dlg, ui.element("div").classes("driver"):
                                html(f"<p>{e(place)}</p>")
                                btn("Close", dlg.close, "ink", "xl")
                            dlg.open()
                        btn("Show to a driver", show, "ghost", "sm")
                else:
                    html(f"<span class='mut'>{label}</span><p>Nothing else today.</p>")
        d = ref().dest(b.trip.destination)
        if d:
            html("<div class='redbox sec'><b>Emergency</b><br>" + " · ".join(f"{e(k)} <b>{e(v)}</b>" for k, v in d.sos.lines) + "</div>")
        with ui.element("div").classes("row sec"):
            btn("Download offline pack (PDF)", lambda: ui.download.content(_pdf(b), "fravel-offline.pdf"), "ink")
            btn("Plan B", lambda: ui.navigate.to(f"/trip/{tid}/plan?day={di}"), "ghost")


def _pdf(b) -> bytes:
    from fravel.core.export import offline_pdf
    db.log_event("offline_pack", b.trip.id)
    return offline_pdf(b, state.loc())


# ------------------------------------------------------------------ route

def route_page(tid: str) -> None:
    b = load(tid)
    if not b:
        return
    st = {"sort": "recommended"}
    main = shell("nav.route", tid, b.trip.name)

    def choose(so: int, idx: int) -> None:
        apply_leg(b, so, idx)
        save(b, "Changed a journey")
        db.log_event("leg_changed", tid)
        body.refresh()

    @ui.refreshable
    def body() -> None:
        html(route_svg(b))
        with ui.element("div").classes("row"):
            html("<span class='mut fs-s'>Sort options by</span>")
            for k, label in (("recommended", "Recommended"), ("price", "Price"), ("time", "Time"), ("comfort", "Comfort")):
                toggle_chip(label, st["sort"] == k, lambda k=k: (st.update(sort=k), body.refresh()), "fchip")
        stops = b.ordered_stops()
        if len(stops) < 2:
            html("<p class='mut'>One city only — no journeys between cities.</p>")
        for so in range(1, len(stops)):
            a, z = stops[so - 1].city, stops[so].city
            opts = leg_options(b.trip.destination, a, z)
            ch = chosen_index(b, so)
            with ui.element("div").classes("card sec"):
                html(f"<h3>{e(a)} → {e(z)}</h3><p class='mut fs-s'>Day {stop_start_index(b, so) + 1} · prices per person {trust_chip('ESTIMATED')}</p>")
                with ui.element("div").classes("grid3"):
                    for idx, o in sorted_options(opts, st["sort"]):
                        with ui.element("div").classes("legopt" + (" sel" if idx == ch else "")):
                            badges = ("<span class='chip K'>Chosen</span> " if idx == ch else "") + ("<span class='chip V'>Recommended</span>" if o.recommended else "")
                            html(f"<div class='row between'>{icon(MODE_ICON.get(o.mode, 'train'))}<span>{badges}</span></div><b>{e(o.name)}</b>"
                                 f"<span class='fs-s'>{e(hours_text(o.hours))} · {o.changes} change{'s' if o.changes != 1 else ''} · {money(o.eur)} · comfort {o.comfort}/5</span>"
                                 + (f"<span class='fs-s mut'>{e(o.note)}</span>" if o.note else "")
                                 + ("" if o.step_free else "<span class='fs-s'>Not step-free</span>"))
                            if idx != ch:
                                btn("Choose", lambda so=so, idx=idx: choose(so, idx), "ghost", "sm")
        v = jr_pass_check(b)
        if v:
            with ui.element("div").classes("card sec"):
                html(f"<h3>Is a {v.days}-day JR Pass worth it?</h3>")
                rows = "".join(f"<tr><td>{e(f)} → {e(t)}</td><td class='num'>¥{y:,}</td></tr>" for f, t, y in v.legs)
                html(f"<table class='t'>{rows}<tr><td><b>Single tickets</b></td><td class='num'><b>¥{v.total_yen:,}</b></td></tr>"
                     f"<tr><td>Pass, bought online</td><td class='num'>¥{v.pass_yen:,}</td></tr><tr><td>Pass, from an overseas agent</td><td class='num'>¥{v.agent_yen:,}</td></tr></table>")
                verdict = "The pass pays off on these journeys." if v.worth_it else "Single tickets are cheaper for these journeys."
                html(f"<p class='{'pk' if v.worth_it else 'soft'}'><b>{e(verdict)}</b> {trust_chip('VERIFIED', 'jrpass')}</p>"
                     "<p class='mut fs-s'>Single-ticket prices are estimates; pass prices from the official site.</p>")

    with main:
        watch(b)
        html("<h1 style='font-size:32px'>Route</h1>")
        body()


# ------------------------------------------------------------------ stays (the Booking screen)
# Eye path (Activity 2): 1 where and when -> 2 the recommended option and its group price -> 3 "I booked it".
# Supporting info (deadline, areas, other levels) sits in quieter boxes.

def stays_page(tid: str) -> None:
    b = load(tid)
    if not b:
        return
    main = shell("nav.stays", tid, b.trip.name)

    def stay_item(stop_id: str) -> Item:
        return next(i for i in b.items if i.kind == "stay" and i.stop_id == stop_id)

    def set_level(it: Item, lv: str) -> None:
        it.option_key = lv
        save(b, "Changed a stay level")
        body.refresh()

    def book(it: Item, city: str, n_nights: int) -> None:
        f: dict[str, Any] = {"price": it.price or round(budget.stay_cost(b, n_nights, budget.stay_level(b, it))), "ref": it.reference or "", "name": it.note or ""}
        with ui.dialog() as dlg, ui.card().classes("card").style("min-width:min(92vw,440px)"):
            html(f"<h3>Booked in {e(city)}?</h3><p class='mut fs-s'>Type what the booking says, so the group sees it's done. We never ask for card details.</p>")
            ui.input("Where you're staying (optional)").bind_value(f, "name").props("outlined maxlength=80")
            _, price = amount_input("Total price for the group (€)", f["price"], lambda: "EUR", "stay-price")
            ui.input("Booking reference (optional)").bind_value(f, "ref").props("outlined maxlength=40")

            def ok() -> None:
                r = price()
                if not r.ok:
                    ui.notify(amount_message(r.error, "EUR"), type="warning")
                    return
                if r.big:
                    return confirm("Check the price", f"That's €{to_major(r.minor, 'EUR'):,.0f}. Is that right?", "Yes, save it", "Fix it", lambda: done(r.minor))
                done(r.minor)

            def done(minor: int) -> None:
                it.status, it.price, it.currency = "booked", to_major(minor, "EUR"), "EUR"
                it.reference, it.note = (f["ref"] or "").strip() or None, (f["name"] or "").strip() or None
                it.trust = "PENDING"
                set_done(b, f"stay-{it.stop_id}", True)
                save(b, f"Booked the stay in {city}")
                db.log_event("stay_booked", tid)
                dlg.close()
                body.refresh()
            with ui.element("div").classes("row"):
                btn("Save booking", ok, "pri").props("id=save-booking")
                btn("Cancel", dlg.close, "link")
        dlg.open()

    def unbook(it: Item) -> None:
        it.status, it.price, it.reference, it.trust = "to_book", None, None, "ESTIMATED"
        set_done(b, f"stay-{it.stop_id}", False)
        save(b, "Marked a stay not booked")
        body.refresh()

    @ui.refreshable
    def body() -> None:
        done, total = budget.stays_booked(b)
        html(f"<div class='stack' style='gap:6px'><span class='fs-s mut' id='stays-progress'>{done} of {total} cities booked</span>")
        from fravel.ui.components import progress as bar
        bar(round(done / total * 100) if total else 0, "Cities booked")
        for so, s in enumerate(b.ordered_stops()):
            it = stay_item(s.id)
            c = ref().city(b.trip.destination, s.city)
            start = day_date(b, stop_start_index(b, so))
            end_ = day_date(b, stop_start_index(b, so) + s.nights)
            with ui.element("section").classes("card sec").props(f'aria-label="Stay in {e(s.city)}"'):
                # 1 · where and when
                html(f"<h2>Book your stay in {e(s.city)}</h2><p class='mut'>{s.nights} nights · {e(fmt(start, state.loc()))} – {e(fmt(end_, state.loc()))} · "
                     f"{b.people} {'people' if b.people > 1 else 'person'}, {budget.rooms(b)} room{'s' if budget.rooms(b) > 1 else ''}</p>")
                if it.status == "booked":
                    html(f"<div class='pk'><span class='badge'>BOOKED</span><br><b>{e(it.note or 'Stay')}</b> · {money(it.price)} for the group"
                         + (f" · ref {e(it.reference)}" if it.reference else "") + f" {trust_chip('PENDING')}</div>")
                    with ui.element("div").classes("row"):
                        btn("Edit booking", lambda it=it, s=s: book(it, s.city, s.nights), "ghost", "sm")
                        btn("Not booked after all", lambda it=it: unbook(it), "link")
                    continue
                # 2 · the options, the recommended one stands out
                lv = budget.stay_level(b, it)
                with ui.element("div").classes("grid3"):
                    for o in budget.stay_options(b, s.id):
                        badge = ""
                        if o.recommended:
                            badge = "<span class='chip V'>Recommended" + (" · fits your limit" if o.fits else "") + "</span>"
                        elif o.fits is False:
                            badge = "<span class='chip P'>Over your limit</span>"
                        el = ui.element("button").classes("opt" + (" rec" if o.recommended else "")).props(
                            f'type=button aria-pressed={"true" if o.level == lv else "false"} id=stay{so}-{o.level}')
                        with el:
                            html(f"{badge}<b>{e(o.title)}</b><span>{e(o.sub)}</span><span class='price'>{money(o.group_eur)} <small>for the group</small></span>",
                                 tag="span").style("display:grid;gap:4px")
                        el.on("click", lambda _=None, it=it, k=o.level: set_level(it, k))
                # 4 · supporting information
                by = _book_by(b, so)
                if by:
                    late = by < today()
                    html(f"<div class='warnbox fs-s'>{'Book soon: good choice was until' if late else 'Book by'} <b>{e(fmt(by, state.loc()))}</b> for good choice.</div>")
                if c and c.stay_areas:
                    html("<div class='soft fs-s'><b>Where to stay</b><br>" + " · ".join(f"{e(a.area)} <span class='mut'>({e(a.suits)})</span>" for a in c.stay_areas) + "</div>")
                html(f"<p class='mut fs-s'>Prices are estimates {trust_chip('ESTIMATED')}. Book on any site you like, then come back.</p>")
                # 3 · the one primary action
                btn("I booked it", lambda it=it, s=s: book(it, s.city, s.nights), "pri", "xl").props(f"id=book{so}")

    with main:
        watch(b)
        html("<h1 style='font-size:32px'>Stays</h1><p class='mut'>We say what to look for, never a specific hotel we haven't checked.</p>")
        body()


def _book_by(b, so: int):
    from fravel.core.dates import add_days
    start = day_date(b, stop_start_index(b, so))
    return add_days(start, -60) if start else None


# ------------------------------------------------------------------ more (phones)

def more_page(tid: str) -> None:
    b = load(tid)
    if not b:
        return
    main = shell("nav.more", tid, b.trip.name)
    with main:
        html("<h1 style='font-size:32px'>More</h1>")
        from fravel.ui.components import NAV
        with ui.element("div").classes("stack"):
            for key, suffix, ico, tab in NAV:
                if not tab:
                    html(f'<a class="card row" href="/trip/{e(tid)}{suffix}" style="text-decoration:none;color:inherit">{icon(ico)}<b>{e(state.tr(key))}</b></a>')
            html(f'<a class="card row" href="/settings" style="text-decoration:none;color:inherit">{icon("settings")}<b>{e(state.tr("nav.settings"))}</b></a>')
