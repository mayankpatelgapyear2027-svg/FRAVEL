"""FRAVEL — routes and entry point. Run with `python -m fravel.app` (or `fravel`)."""
from __future__ import annotations

from fastapi import Request
from nicegui import app, ui

from fravel import config, db, webapi
from fravel.ui import components
from fravel.ui.pages import other, start, trip, trip2


@ui.page("/", title="FRAVEL")
def _home() -> None:
    start.home_page()


@ui.page("/new", title="Plan a trip · FRAVEL")
def _new() -> None:
    start.wizard_page()


@ui.page("/s/{token}", title="Join a trip · FRAVEL")
def _join(token: str) -> None:
    start.join_page(token)


@ui.page("/trip/{tid}", title="Trip · FRAVEL")
def _trip(tid: str) -> None:
    trip.home(tid)


@ui.page("/trip/{tid}/plan", title="Day plan · FRAVEL")
def _plan(tid: str, day: int = 0) -> None:
    trip.plan_page(tid, day)


@ui.page("/trip/{tid}/today", title="Today · FRAVEL")
def _today(tid: str) -> None:
    trip.today_page(tid)


@ui.page("/trip/{tid}/route", title="Route · FRAVEL")
def _route(tid: str) -> None:
    trip.route_page(tid)


@ui.page("/trip/{tid}/stays", title="Stays · FRAVEL")
def _stays(tid: str) -> None:
    trip.stays_page(tid)


@ui.page("/trip/{tid}/more", title="More · FRAVEL")
def _more(tid: str) -> None:
    trip.more_page(tid)


@ui.page("/trip/{tid}/papers", title="Papers & to-dos · FRAVEL")
def _papers(tid: str) -> None:
    trip2.papers_page(tid)


@ui.page("/trip/{tid}/money", title="Money · FRAVEL")
def _money(tid: str) -> None:
    trip2.money_page(tid)


@ui.page("/trip/{tid}/group", title="Group · FRAVEL")
def _group(tid: str, request: Request) -> None:
    trip2.group_page(tid, str(request.base_url))


@ui.page("/trip/{tid}/guide", title="Guide · FRAVEL")
def _guide(tid: str) -> None:
    trip2.guide_page(tid)


@ui.page("/trip/{tid}/after", title="After the trip · FRAVEL")
def _after(tid: str) -> None:
    trip2.after_page(tid)


@ui.page("/settings", title="Settings · FRAVEL")
def _settings() -> None:
    other.settings_page()


@ui.page("/privacy", title="Privacy · FRAVEL")
def _privacy() -> None:
    other.privacy_page()


@ui.page("/metrics", title="Metrics · FRAVEL")
def _metrics() -> None:
    other.metrics_page()


app.on_startup(db.engine)
components.head()
webapi.mount(app)  # /api for the website, and the website itself at /web (see web/README.md)


def main() -> None:
    ui.run(title="FRAVEL", port=config.PORT, storage_secret=config.STORAGE_SECRET, reload=False, show=False,
           favicon="🗾", language="en-GB")


if __name__ in {"__main__", "__mp_main__"}:
    main()
