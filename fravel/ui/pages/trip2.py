"""Papers & to-dos, money, group, guide (with the offline pack) and after the trip."""
from __future__ import annotations

import json
from datetime import timedelta
from typing import Any

from nicegui import ui

from fravel import db
from fravel.core import budget
from fravel.core.dates import day_count, day_date, end_date, fmt, parse
from fravel.core.entry import PASSPORTS, apply_by, entry_rule, latest_safe, passport_check
from fravel.core.export import offline_html, offline_pdf, offline_text, to_ics, to_json
from fravel.core.legs import apply_leg
from fravel.core.money_input import amount_message, parse_amount, to_major
from fravel.core.plan import build_days
from fravel.core.settle import balances, settle, settle_text
from fravel.core.tasks import my_tasks, set_done, set_owner, timeline
from fravel.core.trust import stale_sources
from fravel.data_loader import ref
from fravel.models import Decision, Expense, Traveller, Vote, now
from fravel.ui import state
from fravel.ui.components import amount_input, btn, confirm, copy_text_button, e, fact_html, html, kv, money, section, shell, toggle_chip, trust_chip
from fravel.ui.pages.common import load, save, today, watch

VISA_STATUS = {"not_started": "Not started", "applied": "Applied", "approved": "Approved", "not_needed": "Not needed", "problem": "Problem"}
KIND_CHIP = {"visa": "P", "evisa": "P", "check": "N", "free": "V", "home": "V"}


# ------------------------------------------------------------------ papers & to-dos

def papers_page(tid: str) -> None:
    b = load(tid)
    if not b:
        return
    me = state.me(tid)
    st = {"mine": False}
    main = shell("nav.papers", tid, b.trip.name)
    stay = day_count(b)
    arrive, leave = b.trip.start_date, end_date(b)

    def set_visa(t: Traveller, v: str) -> None:
        t.visa_status = v
        save(b, f"{t.nickname}'s visa: {VISA_STATUS[v].lower()}")

    @ui.refreshable
    def tasks() -> None:
        with ui.element("div").classes("row between"):
            html("<h2>To-dos with dates</h2>")
            if me:
                with ui.element("div").classes("row"):
                    toggle_chip(state.tr("t.all"), not st["mine"], lambda: (st.update(mine=False), tasks.refresh()), "fchip")
                    toggle_chip(state.tr("t.mine"), st["mine"], lambda: (st.update(mine=True), tasks.refresh()), "fchip")
        lst = my_tasks(b, me) if st["mine"] and me else timeline(b)
        people = {t.id: t.nickname for t in b.travellers}
        for tk in lst:
            cls = "card" + (" redbox" if tk.critical and not tk.done else "")
            with ui.element("div").classes(cls).style("padding:12px 14px;opacity:" + (".6" if tk.done else "1")):
                with ui.element("div").classes("row between"):
                    def flip(v, key=tk.key) -> None:
                        set_done(b, key, bool(v.value))
                        save(b, "Updated a to-do")
                        if v.value:
                            db.log_event("task_done", tid)
                        tasks.refresh()
                    ui.checkbox(tk.text, value=tk.done, on_change=flip).props(f"id=task-{tk.key}")
                    if b.trip.is_group:
                        ui.select({"": "Anyone", **people}, value=tk.owner_id or "", label="Who",
                                  on_change=lambda v, key=tk.key: (set_owner(b, key, v.value or None), save(b, "Changed who does a to-do"))).props("outlined dense").style("min-width:130px")
                extra = f"By <b>{e(fmt(tk.due, state.loc()))}</b>"
                if tk.latest_safe:
                    extra += f" · latest safe {e(fmt(tk.latest_safe, state.loc()))}"
                if tk.source:
                    extra += " " + trust_chip("VERIFIED", tk.source)
                if tk.url:
                    extra += f' · <a href="{e(tk.url)}" target="_blank" rel="noopener">official page</a>'
                html(f"<p class='fs-s mut'>{extra}</p>")
        if not lst:
            html("<p class='mut'>Nothing assigned to you.</p>")

    with main:
        watch(b)
        html("<h1 style='font-size:32px'>Papers & to-dos</h1><p class='mut'>Entry rules come from official sources and show when they were checked.</p>")
        stale = stale_sources(today())
        if stale:
            html(f"<div class='warnbox'>{len(stale)} sources were checked more than 90 days ago. Open the official pages before you rely on them.</div>")
        section("Entry for each traveller")
        with ui.element("div").classes("grid2"):
            for t in b.travellers:
                r = entry_rule(b.trip.destination, t.passport_country, stay)
                pc = passport_check(b.trip.destination, t.passport_expiry, arrive, leave)
                with ui.element("div").classes("card"):
                    html(f"<div class='row between'><h3>{e(t.nickname)}</h3><span class='chip {KIND_CHIP.get(r.kind, 'N')}'>{e(r.short)}</span></div>"
                         f"<p class='mut fs-s'>{e(t.passport_country)} passport · {stay} days</p>")
                    html("".join(fact_html(f.text, f.trust, f.source) for f in r.facts) + (f"<p class='fs-s'>{e(r.extra)}</p>" if r.extra else ""))
                    if r.documents:
                        html("<b class='fs-s'>Documents</b><ul class='fs-s' style='margin:2px 0'>" + "".join(f"<li>{e(d)}</li>" for d in r.documents) + "</ul>")
                    if r.needs_action and arrive:
                        html(kv([("Apply by", e(fmt(apply_by(arrive, r), state.loc()))), ("Latest safe", e(fmt(latest_safe(arrive, r), state.loc())))]))
                    if r.official_url:
                        html(f'<p class="fs-s"><a href="{e(r.official_url)}" target="_blank" rel="noopener">{e(r.official_label or "Official page")}</a></p>')
                    if r.backup:
                        html("<details class='fs-s'><summary>If something goes wrong</summary><ul>" + "".join(f"<li>{e(f.text)}</li>" for f in r.backup) + "</ul></details>")
                    pcls = {"ok": "pk", "fail": "redbox", "missing": "soft", "check": "soft"}[pc.state]
                    html(f"<div class='{pcls} fs-s'><b>Passport:</b> {e(pc.text)}" + (f" {trust_chip('VERIFIED', pc.source)}" if pc.source else "") + "</div>")
                    if r.needs_action:
                        ui.select(VISA_STATUS, value=t.visa_status, label="Visa status", on_change=lambda v, t=t: set_visa(t, v.value)).props("outlined dense").style("max-width:220px")
        d = ref().dest(b.trip.destination)
        if d:
            section("Health")
            with ui.element("div").classes("card"):
                html(f"<p>{e(d.health.text)}</p>" + "".join(fact_html(f.text, f.trust, f.source) for f in d.health.facts))
        with ui.element("div").classes("sec"):
            tasks()
        with ui.element("div").classes("row sec"):
            btn("Add all to my calendar (.ics)", lambda: (db.log_event("ics", tid), ui.download.content(to_ics(b), "fravel-trip.ics")), "ink")
            if me:
                btn("Only my to-dos (.ics)", lambda: (db.log_event("ics_mine", tid), ui.download.content(to_ics(b, me), "fravel-my-todos.ics")), "ghost")
        html("<p class='mut fs-s'>Calendar files include a reminder one day before each date.</p>")


# ------------------------------------------------------------------ money

CURRENCIES = ["EUR", "USD", "GBP", "INR", "JPY", "VND"]


def money_page(tid: str) -> None:
    b = load(tid)
    if not b:
        return
    main = shell("nav.money", tid, b.trip.name)
    d = ref().dest(b.trip.destination)
    local = d.currency if d else "EUR"
    people = {t.id: t.nickname for t in b.travellers}

    def set_level(k: str) -> None:
        b.trip.budget_level = k
        for it in b.items:
            if it.kind == "stay" and it.status != "booked":
                it.option_key = k
        save(b, f"Budget level: {k}")
        body.refresh()

    def set_limit(v) -> None:
        b.trip.max_pp_eur = float(v) if v else None
        save(b)
        body.refresh()

    def set_agency(v) -> None:
        b.trip.agency_pp_eur = float(v) if v else None
        save(b)
        body.refresh()

    def set_limit_text(v: str | None) -> None:
        """Typed text → limit. Empty clears it; anything unreadable is left alone (the field shows why)."""
        if not (v or "").strip():
            return set_limit(None)
        r = parse_amount(v, "EUR")
        if r.ok and to_major(r.minor, "EUR") != b.trip.max_pp_eur:
            set_limit(to_major(r.minor, "EUR"))

    def set_agency_text(v: str | None) -> None:
        if not (v or "").strip():
            return set_agency(None) if b.trip.agency_pp_eur else None
        r = parse_amount(v, "EUR")
        if r.ok and to_major(r.minor, "EUR") != b.trip.agency_pp_eur:
            set_agency(to_major(r.minor, "EUR"))

    def toggle_extra(xid: str) -> None:
        cur = set(json.loads(b.trip.extras or "[]"))
        cur.symmetric_difference_update({xid})
        b.trip.extras = json.dumps(sorted(cur))
        save(b, "Changed extras")
        body.refresh()

    def apply_swap(s: budget.Swap) -> None:
        if s.kind == "leg":
            apply_leg(b, s.stop_order, int(s.option))
        else:
            stop = b.ordered_stops()[s.stop_order]
            it = next(i for i in b.items if i.kind == "stay" and i.stop_id == stop.id)
            it.option_key = s.option
        save(b, f"Cheaper swap: {s.text}")
        db.log_event("budget_swap", tid)
        body.refresh()

    def add_expense() -> None:
        me = state.me(tid) or (b.travellers[0].id if b.travellers else "")
        f: dict[str, Any] = {"what": "", "amount": None, "currency": local, "category": "food", "paid_by": me, "split": [t.id for t in b.travellers], "date": today().isoformat()}
        with ui.dialog() as dlg, ui.card().classes("card").style("min-width:min(92vw,460px)"):
            html("<h3>Log a cost</h3>")
            ui.input("What").bind_value(f, "what").props("outlined maxlength=60 autofocus id=exp-what")
            with ui.element("div").classes("row"):
                amt_in, amt = amount_input("Amount", None, lambda: f["currency"], "exp-amount")
                amt_in.style("flex:1")
                ui.select(sorted({local, "EUR", *CURRENCIES}), label="Currency").bind_value(f, "currency").props("outlined").style("width:110px")
            ui.select(dict(budget.CATEGORIES), label="Category").bind_value(f, "category").props("outlined")
            if b.trip.is_group:
                ui.select(people, label="Paid by").bind_value(f, "paid_by").props("outlined")
                ui.select(people, label="Split between", multiple=True).bind_value(f, "split").props("outlined use-chips")
            ui.input("Date").bind_value(f, "date").props("outlined type=date")

            def ok() -> None:
                r = amt()
                if not (f["what"] or "").strip():
                    ui.notify("Say what it was, like “Ramen lunch”.", type="warning")
                    return
                if not r.ok:
                    ui.notify(amount_message(r.error, f["currency"]), type="warning")
                    return
                if not f["split"]:
                    ui.notify("Choose at least one person to split with.", type="warning")
                    return

                def add() -> None:
                    b.expenses.append(Expense(trip_id=b.trip.id, what=f["what"].strip(), amount=to_major(r.minor, f["currency"]), currency=f["currency"], category=f["category"],
                                              paid_by=f["paid_by"], split_between=",".join(f["split"]), spent_on=parse(f["date"])))
                    save(b, f'Logged {f["what"].strip()}')
                    db.log_event("expense_added", tid)
                    dlg.close()
                    body.refresh()
                if r.big:
                    confirm("Check the amount", f"That's {to_major(r.minor, f['currency']):,.0f} {f['currency']}. Is that right?", "Yes, add it", "Fix it", add)
                else:
                    add()
            with ui.element("div").classes("row"):
                btn("Save", ok, "ink").props("id=exp-save")
                btn("Cancel", dlg.close, "link")
        dlg.open()

    def remove_expense(x: Expense) -> None:
        b.expenses.remove(x)
        save(b, f"Removed {x.what}")
        body.refresh()

    @ui.refreshable
    def body() -> None:
        p = budget.plan(b)
        html(f"<div class='row' style='align-items:baseline'><span class='big' id='pp'>{money(p.pp)}</span><span class='mut'>{e(state.tr('t.pp'))} · "
             f"{money(p.group)} {e(state.tr('t.group'))} {trust_chip('ESTIMATED')}</span></div>")
        with ui.element("div").classes("row"):
            for k, label, pp, _ in budget.levels_compared(b):
                toggle_chip(f"{label} · {money(pp)}", b.trip.budget_level == k, lambda k=k: set_level(k), "fchip")
        mx = max(p.per.values() or [1])
        rows = "".join(f"<div class='bar'><span>{e(label)}</span><div class='track'><i style='width:{(p.per.get(k, 0) / mx * 100) if mx else 0:.0f}%'></i></div>"
                       f"<b>{money(p.per.get(k, 0))}</b></div>" for k, label in budget.CATEGORIES)
        html(f"<div class='card stack' style='gap:8px'><h3>Per person, by category</h3>{rows}</div>")
        with ui.element("div").classes("grid2 sec"):
            with ui.element("div").classes("card"):
                html("<h3>Your limit</h3>")
                lim_in, lim = amount_input("Most you want to spend per person (€)", b.trip.max_pp_eur, lambda: "EUR", "limit")
                lim_in.props("debounce=600").on("blur", lambda: set_limit_text(lim_in.value))
                lc = budget.limit_check(b)
                if lc:
                    html(f"<div class='{'warnbox' if lc.over else 'pk'}'>" + (f"Over by <b>{money(lc.diff_pp)}</b> per person." if lc.over else f"<b>{money(-lc.diff_pp)}</b> to spare per person.") + "</div>")
                html(kv([(state.tr("t.confirmed"), money(budget.confirmed(b))), (state.tr("t.topay"), money(budget.still_to_pay(b)))]))
                ag_in, _ = amount_input("A package tour would cost (€ per person, optional)", b.trip.agency_pp_eur, lambda: "EUR")
                ag_in.on("blur", lambda: set_agency_text(ag_in.value))
                if b.trip.agency_pp_eur:
                    diff = b.trip.agency_pp_eur - p.pp
                    html(f"<p class='fs-s'>Planning it yourselves {'saves' if diff >= 0 else 'costs'} about <b>{money(abs(diff))}</b> per person compared with the package.</p>")
            with ui.element("div").classes("card"):
                html("<h3>Extras</h3><p class='mut fs-s'>Optional, per person, estimates.</p>")
                chosen = {x[0] for x in budget.chosen_extras(b)}
                for xid, label, eur, _ in budget.available_extras(b):
                    ui.checkbox(f"{label} · {money(eur)}", value=xid in chosen, on_change=lambda _, xid=xid: toggle_extra(xid))
        swaps = budget.cheaper_swaps(b)
        if swaps:
            section("Cheaper swaps", "Savings for the whole group.")
            with ui.element("div").classes("stack"):
                for s in swaps[:6]:
                    with ui.element("div").classes("card row between").style("padding:12px 14px"):
                        html(f"<span>{e(s.text)}</span><b>save {money(s.save_group)}</b>")
                        btn("Apply", lambda s=s: apply_swap(s), "ghost", "sm")
        section("Costs logged")
        with ui.element("div").classes("card"):
            btn("Log a cost", add_expense, "ink").props("id=add-expense")
            if b.expenses:
                exp_rows = sorted(b.expenses, key=lambda ex: ex.spent_on or today(), reverse=True)
                with ui.element("div").classes("scroll"):
                    with ui.element("table").classes("t"):
                        html("<tr><th>What</th><th>Paid by</th><th class='num'>Amount</th><th class='num'>€</th><th></th></tr>", tag="thead")
                        with ui.element("tbody"):
                            for x in exp_rows:
                                with ui.element("tr"):
                                    html(f"<b>{e(x.what)}</b><br><span class='fs-xs mut'>{e(fmt(x.spent_on, state.loc()))}</span>", tag="td")
                                    html(e(people.get(x.paid_by, "?")), tag="td")
                                    html(money(x.amount, x.currency), tag="td").classes("num")
                                    html(money(budget.to_eur(x.amount, x.currency, b)), tag="td").classes("num")
                                    with ui.element("td"):
                                        btn("Remove", lambda x=x: remove_expense(x), "link")
            else:
                html("<p class='mut'>Nothing logged yet.</p>")
        if b.trip.is_group and b.expenses:
            section("Settle up", "The fewest transfers so everyone is even.")
            with ui.element("div").classes("card"):
                moves = settle(balances(b))
                text = settle_text(b, moves, money)
                html("<pre style='white-space:pre-wrap;font:inherit;margin:0' id='settle'>" + e(text) + "</pre>")
                btn("Copy for the group chat", lambda: (ui.clipboard.write(text), ui.notify("Copied")), "ghost", "sm")
                html('<table class="t"><tr><th>Who</th><th class="num">Paid</th><th class="num">Share</th></tr>' + "".join(
                    f"<tr><td>{e(n)}</td><td class='num'>{money(pd)}</td><td class='num'>{money(sh)}</td></tr>" for n, pd, sh in budget.per_traveller(b)) + "</table>")
        r = budget.fx_rates(b)
        est = " (estimate)" if local in ref().rates.estimated else ""
        html(f"<p class='mut fs-s sec'>1 € = {r.get(local, 1):,.2f} {e(local)}{est} · rates from {e(ref().rates.source.upper())}, {e(ref().rates.date)}.</p>")

    with main:
        watch(b)
        html("<h1 style='font-size:32px'>Money</h1>")
        body()


# ------------------------------------------------------------------ group

def group_page(tid: str, base_url: str = "") -> None:
    b = load(tid)
    if not b:
        return
    main = shell("nav.group", tid, b.trip.name)
    st = {"base": base_url.rstrip("/")}

    @ui.refreshable
    def people_box() -> None:
        for t in b.travellers:
            with ui.element("div").classes("soft row between"):
                you = " <span class='chip K'>You</span>" if t.id == state.me(tid) else ""
                html(f"<div><b>{e(t.nickname)}</b>{you}<br><span class='fs-s mut'>{e(t.passport_country)} · {e(t.role)} · visa: {e(VISA_STATUS.get(t.visa_status, t.visa_status))}</span></div>")
                with ui.element("div").classes("row"):
                    if t.id != state.me(tid):
                        btn("This is me", lambda t=t: (state.set_me(tid, t.id), people_box.refresh()), "link")
                    if len(b.travellers) > 1 and t.role != "organiser":
                        btn("Remove", lambda t=t: remove_person(t), "link")

    def remove_person(t: Traveller) -> None:
        if any(x.paid_by == t.id or t.id in x.split_between.split(",") for x in b.expenses):
            ui.notify(f"{t.nickname} is part of logged costs. Remove or change those costs first, so nobody's balance is lost.", type="warning")
            return
        b.travellers.remove(t)
        save(b, f"{t.nickname} left the trip")
        people_box.refresh()

    def add_person() -> None:
        f: dict[str, Any] = {"nickname": "", "passport": ""}
        with ui.dialog() as dlg, ui.card().classes("card").style("min-width:min(92vw,420px)"):
            html("<h3>Add a traveller</h3><p class='mut fs-s'>A nickname and passport country only.</p>")
            ui.input("Nickname").bind_value(f, "nickname").props("outlined maxlength=40")
            ui.select(PASSPORTS + ["Other"], label="Passport country", with_input=True).bind_value(f, "passport").props("outlined")

            def ok() -> None:
                if not f["nickname"].strip() or not f["passport"]:
                    ui.notify("Add a nickname and a passport country.", type="warning")
                    return
                if len(b.travellers) >= 12:
                    ui.notify("12 travellers at most.", type="warning")
                    return
                b.trip.is_group = True
                b.travellers.append(Traveller(trip_id=b.trip.id, nickname=f["nickname"].strip(), passport_country=f["passport"]))
                save(b, f'{f["nickname"].strip()} was added')
                dlg.close()
                ui.navigate.reload()
            with ui.element("div").classes("row"):
                btn("Add", ok, "ink")
                btn("Cancel", dlg.close, "link")
        dlg.open()

    @ui.refreshable
    def share_box() -> None:
        if b.trip.share_token:
            url = f"{st['base']}/s/{b.trip.share_token}"
            html(f"<p class='fs-s'>Anyone with this link can open and edit the trip:</p><div class='soft' style='word-break:break-all' id='share-url'>{e(url)}</div>")
            with ui.element("div").classes("row"):
                btn(state.tr("b.copy"), lambda: (ui.clipboard.write(url), ui.notify("Copied")), "ink", "sm")
                btn("Make a new link (old one stops working)", rotate, "link")
        else:
            btn("Create a share link", create_link, "ink").props("id=make-link")

    def create_link() -> None:
        db.ensure_token(b)
        save(b, "Share link created")
        db.log_event("share_link", tid)
        share_box.refresh()

    def rotate() -> None:
        db.rotate_token(b)
        save(b, "Share link changed")
        share_box.refresh()

    @ui.refreshable
    def votes_box() -> None:
        for v in b.votes:
            opts = json.loads(v.options or "[]")
            ballots = json.loads(v.ballots or "{}")
            dl = v.deadline if v.deadline.tzinfo else v.deadline.replace(tzinfo=now().tzinfo)
            if not v.closed and dl <= now():
                close_vote(v, auto=True)
            counts = [sum(1 for x in ballots.values() if x == i) for i in range(len(opts))]
            with ui.element("div").classes("card"):
                html(f"<h3>{e(v.question)}</h3><p class='fs-s mut'>{'Closed · ' + e(v.result or '') if v.closed else 'Open until ' + e(fmt(dl.date(), state.loc()))} · {len(ballots)} of {len(b.travellers)} voted</p>")
                for i, o in enumerate(opts):
                    mine = state.me(tid) and ballots.get(state.me(tid)) == i
                    with ui.element("div").classes("row between soft"):
                        html(f"<span>{e(o)}</span><b>{counts[i]}</b>")
                        if not v.closed and state.me(tid):
                            btn("Your vote" if mine else "Vote", lambda v=v, i=i: cast(v, i), "ink" if mine else "ghost", "sm")
                if not v.closed:
                    btn("Close the vote now", lambda v=v: close_vote(v), "link")
        if not b.votes:
            html("<p class='mut'>No votes yet. Start one when the group can't decide.</p>")
        if not state.me(tid):
            html("<p class='fs-s mut'>Choose “This is me” above to vote.</p>")

    def cast(v: Vote, i: int) -> None:
        ballots = json.loads(v.ballots or "{}")
        ballots[state.me(tid)] = i
        v.ballots = json.dumps(ballots)
        save(b, "Voted")
        votes_box.refresh()

    def close_vote(v: Vote, auto: bool = False) -> None:
        opts = json.loads(v.options or "[]")
        ballots = json.loads(v.ballots or "{}")
        counts = [sum(1 for x in ballots.values() if x == i) for i in range(len(opts))]
        top = max(counts or [0])
        winners = [opts[i] for i, c in enumerate(counts) if c == top and top > 0]
        v.closed = True
        v.result = winners[0] if len(winners) == 1 else ("Tie: " + " / ".join(winners) if winners else "No votes")
        b.decisions.append(Decision(trip_id=b.trip.id, text=f"{v.question} → {v.result}", by_traveller_id=None if auto else state.me(tid)))
        save(b, "Vote closed")
        if not auto:
            votes_box.refresh()
            decisions_box.refresh()

    def new_vote() -> None:
        f: dict[str, Any] = {"q": "", "opts": "", "days": 3}
        with ui.dialog() as dlg, ui.card().classes("card").style("min-width:min(92vw,440px)"):
            html("<h3>Start a vote</h3>")
            ui.input("Question").bind_value(f, "q").props("outlined maxlength=100")
            ui.textarea("Options, one per line").bind_value(f, "opts").props("outlined")
            ui.number("Days to vote", min=1, max=14, step=1).bind_value(f, "days").props("outlined")

            def ok() -> None:
                opts = [o.strip()[:60] for o in (f["opts"] or "").splitlines() if o.strip()][:6]
                if not f["q"].strip() or len(opts) < 2:
                    ui.notify("Add a question and at least two options.", type="warning")
                    return
                b.votes.append(Vote(trip_id=b.trip.id, question=f["q"].strip(), options=json.dumps(opts), deadline=now() + timedelta(days=int(f["days"] or 3))))
                save(b, "Vote started")
                db.log_event("vote_started", tid)
                dlg.close()
                votes_box.refresh()
            with ui.element("div").classes("row"):
                btn("Start", ok, "ink")
                btn("Cancel", dlg.close, "link")
        dlg.open()

    @ui.refreshable
    def decisions_box() -> None:
        names = {t.id: t.nickname for t in b.travellers}
        rows = sorted(b.decisions, key=lambda x: x.decided_at, reverse=True)
        html("<ul class='fs-s'>" + "".join(f"<li><b>{e(x.text)}</b> <span class='mut'>· {e(fmt(x.decided_at.date(), state.loc()))}"
                                          + (f" · {e(names.get(x.by_traveller_id, ''))}" if x.by_traveller_id else "") + "</span></li>" for x in rows) + "</ul>"
             if rows else "<p class='mut'>Decisions the group makes show up here, so nobody has to scroll the chat.</p>")

    def add_decision() -> None:
        f: dict[str, Any] = {"t": ""}
        with ui.dialog() as dlg, ui.card().classes("card").style("min-width:min(92vw,420px)"):
            html("<h3>Note a decision</h3>")
            ui.input("What did you decide?").bind_value(f, "t").props("outlined maxlength=140")

            def ok() -> None:
                if f["t"].strip():
                    b.decisions.append(Decision(trip_id=b.trip.id, text=f["t"].strip(), by_traveller_id=state.me(tid)))
                    save(b, "Noted a decision")
                dlg.close()
                decisions_box.refresh()
            btn("Save", ok, "ink")
        dlg.open()

    def save_settings() -> None:
        save(b, "Changed trip settings")
        ui.notify("Saved")

    def rebuild() -> None:
        b.items = [i for i in b.items if i.kind in ("todo", "stay")]
        build_days(b)
        save(b, "Rebuilt the day plan")
        ui.notify("Day plan rebuilt")

    def delete_trip() -> None:
        with ui.dialog() as dlg, ui.card().classes("card"):
            html("<h3>Delete this trip?</h3><p>This removes it for everyone, with all to-dos, costs and votes. It can't be undone.</p>")
            with ui.element("div").classes("row"):
                def ok() -> None:
                    db.delete_trip(tid)
                    state.remove_trip(tid)
                    ui.navigate.to("/")
                btn("Delete for everyone", ok, "pri").props("id=confirm-delete")
                btn("Cancel", dlg.close, "link")
        dlg.open()

    with main:
        watch(b)
        html("<h1 style='font-size:32px'>Group</h1>")
        with ui.element("div").classes("grid2"):
            with ui.element("div").classes("card"):
                html("<h3>Travellers</h3>")
                people_box()
                btn("Add a traveller", add_person, "ghost", "sm")
            with ui.element("div").classes("card"):
                html("<h3>Share</h3>")
                share_box()
        section("Votes")
        with ui.element("div").classes("stack"):
            votes_box()
            btn("Start a vote", new_vote, "ghost").props("id=new-vote")
        section("Decision log")
        with ui.element("div").classes("card"):
            decisions_box()
            btn("Note a decision", add_decision, "link")
        section("Meeting point and check-in")
        with ui.element("div").classes("card"):
            html("<p class='mut fs-s'>A place, not a person: no names or phone numbers.</p>")
            ui.input("If we get separated, meet at…").bind_value(b.trip, "meeting_point").props("outlined maxlength=120")
            ui.input("Daily check-in plan").bind_value(b.trip, "checkin_plan").props("outlined maxlength=120")
            btn("Save", save_settings, "ink", "sm")
        section("Activity")
        html("<ul class='fs-s'>" + "".join(f"<li><b>{e(a.who)}</b> {e(a.text)} <span class='mut'>· {e(a.at.strftime('%d %b %H:%M'))}</span></li>" for a in db.activity_feed(tid)) + "</ul>")
        section("Trip settings")
        with ui.element("div").classes("card"):
            with ui.element("div").classes("grid3"):
                ui.select({"relaxed": "Relaxed", "balanced": "Balanced", "packed": "Packed"}, label="Pace").bind_value(b.trip, "pace").props("outlined")
                ui.select({None: "None", "vegetarian": "Vegetarian", "halal": "Halal", "nuts": "No nuts", "gluten": "No gluten"}, label="Food needs").bind_value(b.trip, "food_need").props("outlined")
            ui.switch("Step-free routes only").bind_value(b.trip, "step_free").props("id=stepfree")
            ui.switch("Long flight (keep day 1 light)").bind_value(b.trip, "long_flight")
            with ui.element("div").classes("row"):
                btn("Save settings", save_settings, "ink", "sm")
                btn("Rebuild the day plan with these settings", rebuild, "ghost", "sm").props("id=rebuild")
            html("<p class='mut fs-s'>Rebuilding replaces activities and meals; bookings, stays and to-dos stay.</p>")
            btn("Delete this trip", delete_trip, "link").props("id=delete-trip")


# ------------------------------------------------------------------ guide + offline pack

def guide_page(tid: str) -> None:
    b = load(tid)
    if not b:
        return
    main = shell("nav.guide", tid, b.trip.name)
    d = ref().dest(b.trip.destination)
    with main:
        html("<h1 style='font-size:32px'>Guide</h1>")
        section("Offline pack", "Everything you need with no signal: plan, addresses, entry notes, emergency numbers.")
        with ui.element("div").classes("row"):
            btn("PDF", lambda: (db.log_event("offline_pack", tid), ui.download.content(offline_pdf(b, state.loc()), "fravel-offline.pdf")), "ink").props("id=dl-pdf")
            btn("Web page (.html)", lambda: (db.log_event("offline_pack", tid), ui.download.content(offline_html(b, state.loc()).encode(), "fravel-offline.html")), "ghost")
            btn("Calendar (.ics)", lambda: ui.download.content(to_ics(b), "fravel-trip.ics"), "ghost")
            btn("Trip file (.json)", lambda: (db.log_event("exported", tid), ui.download.content(to_json(b).encode(), "fravel-trip.json")), "ghost").props("id=dl-json")
            copy_text_button("Copy as text", lambda: offline_text(b, state.loc())).props("id=copy-text")
        if not d:
            html(f"<div class='card sec'><p>We don't have a checked guide for {e(b.trip.destination)} yet. Rules and tips are marked <span class='chip N'>Check</span>: "
                 "use the government's official travel advice.</p></div>")
            return
        html("<div class='redbox sec'><b>Emergency numbers</b><br>" + " · ".join(f"{e(k)} <b>{e(v)}</b>" for k, v in d.sos.lines)
             + f"<br><span class='fs-s'>{e(d.sos.note)}</span> {trust_chip('VERIFIED', d.sos.source)}</div>")
        titles = {"arrive": "Arriving", "around": "Getting around", "money": "Money", "connect": "Phone and internet", "manners": "Manners", "safety": "Safety"}
        with ui.element("div").classes("grid2 sec"):
            for k, facts in d.guide.items():
                with ui.element("div").classes("card"):
                    html(f"<h3>{e(titles.get(k, k.title()))}</h3>" + "".join(fact_html(f.text, f.trust, f.source) for f in facts))
            with ui.element("div").classes("card"):
                html("<h3>Money and power</h3>" + "".join(fact_html(f.text, f.trust, f.source) for f in [*d.money, d.power]))
        airports = []
        for s in b.ordered_stops():
            c = ref().city(b.trip.destination, s.city)
            if c and c.airport and c.airport in d.transfers and c.airport not in airports:
                airports.append(c.airport)
        if airports:
            section("From the airport")
            with ui.element("div").classes("grid2"):
                for code in airports[:2]:
                    ap = d.airports.get(code)
                    with ui.element("div").classes("card"):
                        html(f"<h3>{e(ap.name if ap else code)}</h3>" + "".join(fact_html(f.text, f.trust, f.source) for f in d.transfers[code]))
        if b.trip.start_date:
            months = {dd.month for i in range(day_count(b)) if (dd := day_date(b, i))}
            zones = []
            for s in b.ordered_stops():
                c = ref().city(b.trip.destination, s.city)
                if c and c.zone not in zones:
                    zones.append(c.zone)
            lines = []
            for z in zones:
                for row in d.climate.get(z, []):
                    if months & set(row.months):
                        lines.append(f"<li><b>{e(z.title())}:</b> {e(row.text)}</li>")
            if lines:
                section("Weather to expect", "Typical for the season, not a forecast.")
                html(f"<div class='card'><ul>{''.join(lines)}</ul>{trust_chip('ESTIMATED')}</div>")
        section(f"Phrases in {d.phrases.language}")
        html("<div class='card scroll'><table class='t'>" + "".join(f"<tr><td>{e(a)}</td><td lang='{'ja' if b.trip.destination == 'Japan' else 'vi'}'><b>{e(z)}</b></td></tr>" for a, z in d.phrases.rows) + "</table></div>")
        if b.trip.food_need and b.trip.food_need in d.phrases.diet:
            html(f"<div class='pk sec'><span class='badge'>FOOD CARD</span><p class='big' style='font-size:24px' lang='{'ja' if b.trip.destination == 'Japan' else 'vi'}'>{e(d.phrases.diet[b.trip.food_need])}</p>"
                 f"<p class='fs-s'>{e(d.diet_notes.get(b.trip.food_need, ''))}</p></div>")
        used = sorted({f.source for f in d.all_facts() if f.source} | {d.sos.source, d.passport.source})
        section("Sources")
        html("<ul class='fs-s'>" + "".join(f"<li><a href='{e(ref().sources[s].url)}' target='_blank' rel='noopener'>{e(ref().sources[s].label)}</a> · checked {e(ref().sources[s].checked)}</li>"
                                         for s in used if s in ref().sources) + "</ul>")


# ------------------------------------------------------------------ after the trip

def after_page(tid: str) -> None:
    b = load(tid)
    if not b:
        return
    main = shell("nav.after", tid, b.trip.name)
    p = budget.plan(b)
    spent = sum(budget.to_eur(x.amount, x.currency, b) for x in b.expenses)
    booked = budget.confirmed(b) - spent

    @ui.refreshable
    def rating() -> None:
        with ui.element("div").classes("row"):
            for n in range(1, 6):
                toggle_chip("★" * n, b.trip.rating == n, lambda n=n: rate(n), "fchip")
        with ui.element("div").classes("row"):
            html("<span>Would you plan with FRAVEL again?</span>")
            toggle_chip("Yes", b.trip.would_plan_again is True, lambda: again(True), "fchip")
            toggle_chip("No", b.trip.would_plan_again is False, lambda: again(False), "fchip")

    def rate(n: int) -> None:
        b.trip.rating = n
        save(b, "Rated the trip")
        db.log_event("rated", tid, stars=n)
        rating.refresh()

    def again(v: bool) -> None:
        b.trip.would_plan_again = v
        save(b)
        db.log_event("plan_again", tid, yes=v)
        rating.refresh()

    with main:
        html(f"<h1 style='font-size:32px'>After the trip</h1><p class='mut'>{e(b.trip.name)} · {day_count(b)} days · {len(b.stops)} cities</p>")
        with ui.element("div").classes("grid3 sec"):
            for label, val in (("Planned for the group", money(p.group)), ("Booked", money(booked)), ("Spent on the trip", money(spent))):
                html(f"<div class='card'><span class='mut fs-s'>{e(label)}</span><span class='big'>{val}</span></div>")
        diff = budget.confirmed(b) - p.group
        html(f"<p class='{'warnbox' if diff > 0 else 'pk'}'>" + (f"You spent {money(diff)} more than planned." if diff > 0 else f"You came in {money(-diff)} under the plan.") + "</p>")
        if b.trip.is_group and b.expenses:
            section("Settle up")
            html("<pre class='card' style='white-space:pre-wrap;font:inherit'>" + e(settle_text(b, settle(balances(b)), money)) + "</pre>")
        section("How was it?")
        with ui.element("div").classes("card"):
            rating()
        if b.decisions:
            section("What you decided")
            html("<ul class='fs-s'>" + "".join(f"<li>{e(x.text)}</li>" for x in b.decisions) + "</ul>")
        with ui.element("div").classes("row sec"):
            btn("Keep the trip as a file (.json)", lambda: ui.download.content(to_json(b).encode(), "fravel-trip.json"), "ghost")
