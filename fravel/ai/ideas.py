"""'Ideas (AI)' dialog on the day plan. Suggestions are added as ESTIMATED with a 'check before you go' note."""
from __future__ import annotations

from collections.abc import Callable
from typing import Any

from nicegui import run, ui

from fravel import db
from fravel.ai import client
from fravel.core.dates import city_of_day, from_min, to_min
from fravel.core.trust import downgrade_unsourced
from fravel.data_loader import ref
from fravel.models import Item, TripBundle


def dialog(b: TripBundle, di: int, refresh: Callable[[], Any]) -> None:
    from fravel.ui.components import btn, e, html
    from fravel.ui.pages.common import save

    city = city_of_day(b, di)
    names = dict(ref().interests)
    interests = [names.get(c, c) for c in (b.trip.interests or "").split(",") if c]
    prompt = client.build_prompt(city, b.trip.destination, interests, b.trip.pace, [i.title for i in b.items], b.trip.step_free)

    with ui.dialog() as dlg, ui.card().classes("card").style("min-width:min(92vw,540px)"):
        html(f"<h3>Ideas for {e(city)}</h3><p class='mut fs-s'>From Claude. Only the city and your travel style are sent — no names, passports or food needs. "
             "Everything comes in as an estimate: check it before you go.</p>")
        box = ui.element("div").classes("stack")
        with box:
            ui.spinner()

        async def load() -> None:
            try:
                res = await run.io_bound(client.ask, prompt)
            except Exception as ex:  # network, key or quota problems: never break the page
                box.clear()
                with box:
                    html(f"<p class='err'>Couldn't get ideas right now ({e(type(ex).__name__)}). The rest of the app works as usual.</p>")
                return
            db.log_event("ai_ideas", b.trip.id, n=len(res))
            box.clear()
            with box:
                if not res:
                    html("<p>No usable ideas came back.</p>")
                for r in res:
                    def add(r=r) -> None:
                        last = max((to_min(i.end) for i in b.day_items(di) if i.end and i.kind != "food"), default=to_min("09:00"))
                        start = last + 30
                        it = Item(trip_id=b.trip.id, day_index=di, kind="activity", title=r["name"], start=from_min(start), end=from_min(start + r["minutes"]),
                                  trust="ESTIMATED", note=(r["note"] + " Suggested by AI — check before you go.").strip(), place=f'{r["name"]}, {city}', indoor=r["indoor"])
                        downgrade_unsourced(it)
                        b.items.append(it)
                        save(b, f'Added {r["name"]} (AI idea)')
                        ui.notify(f'Added {r["name"]}')
                        refresh()
                    with ui.element("div").classes("soft row between"):
                        html(f"<div><b>{e(r['name'])}</b> <span class='chip O'>Estimate</span><br><span class='fs-s mut'>{e(r['note'])}</span></div>")
                        btn("Add", add, "ink", "sm")
        ui.timer(0.1, load, once=True)
        btn("Close", dlg.close, "link")
    dlg.open()
