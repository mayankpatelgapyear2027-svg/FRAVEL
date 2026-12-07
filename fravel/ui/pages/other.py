"""Settings, privacy and the anonymous metrics page."""
from __future__ import annotations

from collections import Counter

from nicegui import ui

from fravel import db, i18n
from fravel.models import PERSONAL_FIELDS
from fravel.ui import state
from fravel.ui.components import btn, e, html, section, shell, toggle_chip

WHY = {"nickname": ("A nickname per traveller", "so the group knows who is who; never a real name."),
       "passport_country": ("Passport country", "decides the visa and entry rules."),
       "passport_expiry": ("Passport expiry date (optional)", "only to check it is valid long enough."),
       "food_need": ("Food need (optional)", "to pick places and show a food card."),
       "step_free": ("Step-free preference (optional)", "to avoid places with stairs.")}


def settings_page() -> None:
    s = state.store()
    main = shell()

    def set_(k: str, v) -> None:
        s[k] = v
        ui.navigate.reload()

    def delete_all() -> None:
        with ui.dialog() as dlg, ui.card().classes("card"):
            html("<h3>Delete everything on this device?</h3><p>All trips this browser opened are deleted from the server, with their to-dos, costs and votes. "
                 "Shared trips are deleted for everyone. This can't be undone.</p>")

            def ok() -> None:
                db.delete_all(state.trips())
                s["trips"], s["me"] = [], {}
                dlg.close()
                ui.notify("Deleted")
                ui.navigate.to("/")
            with ui.element("div").classes("row"):
                btn("Delete everything", ok, "pri").props("id=confirm-delete-all")
                btn("Cancel", dlg.close, "link")
        dlg.open()

    with main:
        html(f"<h1 style='font-size:32px'>{e(state.tr('nav.settings'))}</h1>")
        with ui.element("div").classes("card"):
            html(f"<h3>{e(state.tr('s.lang'))}</h3>")
            with ui.element("div").classes("row"):
                for code, name in i18n.LOCALES.items():
                    toggle_chip(name, s["locale"] == code, lambda c=code: set_("locale", c), "fchip")
            html(f"<h3>{e(state.tr('s.theme'))}</h3>")
            with ui.element("div").classes("row"):
                for k, name in (("auto", "Match my device"), ("light", "Light"), ("dark", "Dark")):
                    toggle_chip(name, s["theme"] == k, lambda k=k: set_("theme", k), "fchip")
            html(f"<h3>{e(state.tr('s.size'))}</h3>")
            with ui.element("div").classes("row"):
                for k, name in (("m", "Normal"), ("l", "Large"), ("xl", "Extra large")):
                    toggle_chip(name, s["size"] == k, lambda k=k: set_("size", k), "fchip")
            ui.switch(state.tr("s.rtl"), value=s["rtl"], on_change=lambda v: set_("rtl", bool(v.value))).props("id=rtl")
        section(state.tr("s.privacy"))
        with ui.element("div").classes("card"):
            html("<p>See exactly what FRAVEL stores on the <a href='/privacy'>privacy page</a>.</p>")
            btn(state.tr("s.delete"), delete_all, "pri").props("id=delete-all")


def privacy_page() -> None:
    main = shell()
    with main:
        html("<h1 style='font-size:32px'>Privacy</h1><p class='mut'>Short version: we store only what the plan needs, and you can delete it any time.</p>")
        with ui.element("div").classes("card sec"):
            html("<h3>What we store</h3><ul>" + "".join(f"<li><b>{e(WHY[f][0])}</b> — {e(WHY[f][1])}</li>" for fields in PERSONAL_FIELDS.values() for f in fields) + "</ul>")
            html("<h3>What we never ask for</h3><p>Real names, birth dates or ages, email addresses, phone numbers, home addresses, passport numbers, card details.</p>")
            html("<h3>Who can see a trip</h3><p>Only browsers that created it or opened its share link. Anyone with the link can edit; make a new link to cut old ones off.</p>")
            html("<h3>AI</h3><p>Only if the server has an Anthropic key, and only when you press “Ideas (AI)”. We send the city and your travel style — "
                 "never nicknames, passports or food needs. AI suggestions are always labelled Estimate.</p>")
            html("<h3>Metrics</h3><p>Anonymous counts of actions (for example “trip created”) with no personal data, to see whether the app helps.</p>")
            html("<h3>Deleting</h3><p>Delete one trip in Group → Trip settings, or everything in Settings.</p>")


def metrics_page() -> None:
    main = shell()
    ev = db.events()
    c = Counter(x.name for x in ev)
    trips = {x.trip_id for x in ev if x.name in ("trip_created", "demo_opened", "trip_imported") and x.trip_id}
    activated = {x.trip_id for x in ev if x.name == "task_done" and x.trip_id in trips}
    with main:
        html("<h1 style='font-size:32px'>Metrics</h1><p class='mut'>Anonymous event counts on this server.</p>")
        with ui.element("div").classes("grid3 sec"):
            for label, val in (("Trips started", len(trips)), ("Did a first to-do", f"{len(activated)} ({(len(activated) / len(trips) * 100) if trips else 0:.0f}%)"),
                               ("Offline packs", c.get("offline_pack", 0)), ("Plan B opened", c.get("planb_opened", 0)), ("Votes started", c.get("vote_started", 0)),
                               ("Trips rated", c.get("rated", 0))):
                html(f"<div class='card'><span class='mut fs-s'>{e(label)}</span><span class='big'>{e(val)}</span></div>")
        html("<div class='card sec'><table class='t'><tr><th>Event</th><th class='num'>Count</th></tr>" +
             "".join(f"<tr><td>{e(k)}</td><td class='num'>{v}</td></tr>" for k, v in c.most_common()) + "</table></div>")
