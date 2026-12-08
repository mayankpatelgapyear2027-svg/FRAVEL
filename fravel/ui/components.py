"""Reusable UI pieces and the page shell (header, sidebar on desktop, tab bar on phones)."""
from __future__ import annotations

from collections.abc import Callable
from html import escape
from typing import Any

from nicegui import ui

from fravel import i18n
from fravel.core.client_env import in_app_browser
from fravel.core.money_input import AmountResult, amount_message, minor_units, parse_amount, to_major
from fravel.data_loader import ref
from fravel.ui import state
from fravel.ui.icons import icon
from fravel.ui.theme import CSS, FONTS

TRUST_CLASS = {"VERIFIED": "V", "ESTIMATED": "O", "PENDING": "P", "CHECK": "N"}


def head() -> None:
    ui.add_head_html(FONTS + f"<style>{CSS}</style>", shared=True)


def html(markup: str, tag: str = "div") -> ui.html:
    """Trusted markup built by this app (user text must already be escaped)."""
    return ui.html(markup, sanitize=False, tag=tag)


def e(text: Any) -> str:
    return escape("" if text is None else str(text))


def money(x: float | None, cur: str = "EUR") -> str:
    if x is None:
        return "—"
    sym = {"EUR": "€", "JPY": "¥", "USD": "US$", "GBP": "£", "VND": "₫", "INR": "₹"}.get(cur, cur + " ")
    if cur in ("JPY", "VND"):
        return f"{sym}{x:,.0f}"
    return f"{sym}{x:,.0f}" if abs(x) >= 100 else f"{sym}{x:,.2f}"


def trust_chip(trust: str, source_id: str | None = None) -> str:
    """A trust label; VERIFIED links to its source and its check date."""
    label = i18n.t(f"trust.{trust}", state.loc())
    chip = f'<span class="chip {TRUST_CLASS.get(trust, "N")}">{e(label)}</span>'
    if trust == "VERIFIED" and source_id:
        s = ref().sources.get(source_id)
        if s:
            chip += f' <span class="src">· <a href="{e(s.url)}" target="_blank" rel="noopener">{e(s.label)}</a>, checked {e(s.checked)}</span>'
    return chip


def fact_html(text: str, trust: str, source: str | None) -> str:
    return f'<p>{e(text)} {trust_chip(trust, source)}</p>'


def btn(text: str, on_click: Callable | None = None, kind: str = "ghost", size: str = "") -> ui.button:
    return ui.button(text, on_click=on_click, color=None).props("unelevated no-caps").classes(f"fb fb-{kind} {('fb-' + size) if size else ''}")


def opt_button(title: str, sub: str, pressed: bool, on_click: Callable, cls: str = "opt") -> ui.element:
    el = ui.element("button").classes(cls).props(f'type=button aria-pressed={"true" if pressed else "false"}')
    with el:
        html(f"<b>{e(title)}</b>" + (f"<span>{e(sub)}</span>" if sub else ""), tag="span").style("display:grid;gap:2px")
    el.on("click", lambda _=None: on_click())
    return el


def toggle_chip(text: str, pressed: bool, on_click: Callable, cls: str = "tg") -> ui.element:
    el = ui.element("button").classes(cls).props(f'type=button aria-pressed={"true" if pressed else "false"}')
    with el:
        ui.label(text)
    el.on("click", lambda _=None: on_click())
    return el


def progress(pct: int, label: str = "") -> None:
    html(f'<div class="pbar" role="progressbar" aria-valuenow="{pct}" aria-valuemin="0" aria-valuemax="100" aria-label="{e(label)}"><i style="width:{pct}%"></i></div>')


def apply_settings() -> None:
    s = state.store()
    body = ui.query("body")
    body.classes(remove="th-light th-dark sz-l sz-xl")
    if s["theme"] in ("light", "dark"):
        body.classes(f"th-{s['theme']}")
    if s["size"] in ("l", "xl"):
        body.classes(f"sz-{s['size']}")
    rtl = s["rtl"] or i18n.is_rtl(s["locale"])
    ui.query("html").props(f'lang={s["locale"]} dir={"rtl" if rtl else "ltr"}')


NAV = [  # (key, path suffix, icon, on phone tab bar)
    ("nav.home", "", "home", True),
    ("nav.plan", "/plan", "calendar", True),
    ("nav.route", "/route", "route", False),
    ("nav.stays", "/stays", "bed", False),
    ("nav.papers", "/papers", "passport", True),
    ("nav.money", "/money", "wallet", True),
    ("nav.group", "/group", "users", False),
    ("nav.guide", "/guide", "compass", False),
    ("nav.after", "/after", "check", False),
]


def brand() -> None:
    html('<a class="brand" href="/" aria-label="FRAVEL home"><i><b></b></i>FRAVEL</a>')


def shell(active: str = "", trip_id: str | None = None, title: str = "") -> ui.element:
    """Lay out the page and return the content container."""
    apply_settings()
    with ui.header().classes("top").props("elevated=false"):
        with ui.element("div").classes("in"):
            brand()
            if trip_id and title:
                html(f'<span class="mut fs-s hide-sm" style="max-width:340px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{e(title)}</span>')
            html(f'<a class="navb hide-sm" style="width:auto" href="/">{icon("home")}<span>{e(state.tr("nav.trips"))}</span></a>')
            html(f'<a class="navb" style="width:auto" href="/settings" aria-label="{e(state.tr("nav.settings"))}">{icon("settings")}</a>')
    if trip_id:
        with ui.left_drawer(fixed=True).classes("side").props("breakpoint=860 width=230 show-if-above"):
            for key, suffix, ico, _ in NAV:
                cur = ' aria-current="page"' if active == key else ""
                html(f'<a class="navb" href="/trip/{e(trip_id)}{suffix}"{cur}>{icon(ico)}<span>{e(state.tr(key))}</span></a>')
        with ui.footer().classes("tabbar"):
            for key, suffix, ico, tab in NAV:
                if tab:
                    cur = ' aria-current="page"' if active == key else ""
                    label = state.tr({"nav.papers": "tab.papers", "nav.plan": "tab.plan"}.get(key, key))
                    html(f'<a class="tabb" href="/trip/{e(trip_id)}{suffix}"{cur} aria-label="{e(label)}">{icon(ico, 24)}<span>{e(label)}</span></a>')
            cur = ' aria-current="page"' if active in ("nav.route", "nav.stays", "nav.group", "nav.guide", "nav.after") else ""
            html(f'<a class="tabb" href="/trip/{e(trip_id)}/more"{cur} aria-label="{e(state.tr("nav.more"))}">{icon("more", 24)}<span>{e(state.tr("nav.more"))}</span></a>')
    main = ui.element("main").classes("page").props('id=main')
    with main:
        in_app_notice()
    return main


def amount_input(label: str, value: float | None, currency: Callable[[], str], el_id: str = "") -> tuple[ui.input, Callable[[], AmountResult]]:
    """A price field that understands any keyboard: ４８，０００ · 48,000円 · 4.8万 · €12.50. Shows "= ¥48,000" while typing."""
    def err(v: Any) -> str | None:
        if not v:
            return None
        r = parse_amount(v, currency())
        return None if r.ok else amount_message(r.error, currency())

    start = "" if not value else (f"{value:.0f}" if float(value).is_integer() else f"{value:g}")
    inp = ui.input(label, value=start, validation=err).props(f"outlined inputmode=decimal autocomplete=off{' id=' + el_id if el_id else ''}")

    def preview(_: Any = None) -> None:
        r = parse_amount(inp.value, currency())
        d = minor_units(currency())
        hint = f"= {to_major(r.minor, currency()):,.{d}f} {currency()}" if (inp.value and r.ok) else ""
        inp.props(f'hint="{escape(hint)}"')
    inp.on_value_change(preview)
    preview()
    return inp, lambda: parse_amount(inp.value, currency())


def confirm(title: str, text: str, yes: str, no: str, on_yes: Callable[[], Any]) -> None:
    """Ask before something unusual. The safe answer is the default button."""
    with ui.dialog() as dlg, ui.card().classes("card").style("min-width:min(92vw,400px)"):
        html(f"<h3>{e(title)}</h3><p>{e(text)}</p>")
        with ui.element("div").classes("row"):
            btn(yes, lambda: (dlg.close(), on_yes()), "ghost")
            btn(no, dlg.close, "pri").props("autofocus")
    dlg.open()


def user_agent() -> str:
    try:
        req = ui.context.client.request
        return req.headers.get("user-agent", "") if req is not None else ""
    except Exception:  # no request (tests, background tasks)
        return ""


def copy_text_button(label: str, text_fn: Callable[[], str]) -> ui.button:
    """Opens the text in a box with a Copy button. Works where downloads don't (in-app browsers)."""
    def open_box() -> None:
        txt = text_fn()
        with ui.dialog() as dlg, ui.card().classes("card").style("min-width:min(94vw,560px)"):
            html("<h3>Copy this</h3><p class='mut fs-s'>Tap Copy, or press and hold in the box to copy.</p>")
            ui.textarea(value=txt).props("outlined readonly autogrow input-style='max-height:50vh'").classes("w-full").style("width:100%")
            with ui.element("div").classes("row"):
                btn("Copy", lambda: (ui.clipboard.write(txt), ui.notify("Copied. Paste it wherever you need it.")), "pri")
                btn("Close", dlg.close, "link")
        dlg.open()
    return btn(label, open_box, "ghost")


def in_app_notice() -> None:
    """LINE, Instagram and similar apps block downloads and pop-ups without saying so: tell people."""
    who = in_app_browser(user_agent())
    if who.in_app:
        html(f"<div class='pk sec' role='status'>You're inside {e(who.name or 'an app')}. Links and downloads work best in Safari or Chrome: "
             "open this page in your browser from the app's menu. You can also copy the offline pack as text.</div>")


def not_found() -> None:
    with shell():
        with ui.element("div").classes("card"):
            html("<h2>We can't open this trip</h2><p class='mut'>It may have been deleted, or it was made on another device. "
                 "Ask the organiser for the share link.</p>")
            btn("Back to my trips", lambda: ui.navigate.to("/"), "ink")


def section(title: str, sub: str = "") -> None:
    html(f'<div class="sec"><h2>{e(title)}</h2>' + (f'<p class="mut">{e(sub)}</p>' if sub else "") + "</div>")


def kv(rows: list[tuple[str, str]]) -> str:
    return '<div class="kv">' + "".join(f"<div><span>{e(k)}</span>{v}</div>" for k, v in rows) + "</div>"
