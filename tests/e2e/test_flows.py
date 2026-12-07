"""Six end-to-end flows, each at desktop (1280) and phone (390) width. Run: pytest -m e2e"""
from __future__ import annotations

import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

pw = pytest.importorskip("playwright.sync_api")
pytestmark = pytest.mark.e2e
CHROME = os.environ.get("FRAVEL_CHROME", "/usr/bin/google-chrome")
WIDTHS = [1280, 390]


@pytest.fixture(scope="session")
def server(tmp_path_factory):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    db = tmp_path_factory.mktemp("db") / "e2e.db"
    env = {**{k: v for k, v in os.environ.items() if not k.startswith(("PYTEST", "NICEGUI"))}, "FRAVEL_DB": str(db), "FRAVEL_PORT": str(port), "ANTHROPIC_API_KEY": ""}
    proc = subprocess.Popen([sys.executable, "-m", "fravel.app"], env=env, cwd=Path(__file__).resolve().parents[2],
                            stdout=open(db.with_suffix(".log"), "w"), stderr=subprocess.STDOUT)
    url = f"http://127.0.0.1:{port}"
    import urllib.request
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for _ in range(160):
        try:
            opener.open(url + "/privacy", timeout=2)
            break
        except OSError:
            time.sleep(0.25)
    else:
        raise RuntimeError(db.with_suffix(".log").read_text()[-2000:])
    yield url
    proc.terminate()
    proc.wait(10)


@pytest.fixture(scope="session")
def browser():
    with pw.sync_playwright() as p:
        kw = {"executable_path": CHROME} if Path(CHROME).exists() else {}
        b = p.chromium.launch(args=["--no-sandbox"], **kw)
        yield b
        b.close()


@pytest.fixture(params=WIDTHS, ids=["desktop", "phone"])
def page(request, browser):
    ctx = browser.new_context(viewport={"width": request.param, "height": 860})
    pg = ctx.new_page()
    pg.set_default_timeout(10000)
    yield pg
    ctx.close()


def demo(page, server) -> str:
    page.goto(server + "/")
    page.click("#demo")
    page.wait_for_url(re.compile(r".*/trip/[0-9a-f]+$"))
    return page.url.rsplit("/", 1)[1]


def test_wizard_creates_trip(page, server):
    page.goto(server + "/new")
    page.get_by_label("Nickname").fill("Mo")
    page.get_by_label("Passport country").click()
    page.get_by_role("option", name="Spain", exact=True).click()
    for _ in range(4):
        page.click("#next")
        page.wait_for_timeout(250)
    page.click("#create")
    page.wait_for_url(re.compile(r".*/trip/[0-9a-f]+$"))
    assert "Japan" in page.locator("#trip-title").inner_text()
    assert page.evaluate("document.documentElement.scrollWidth - window.innerWidth") <= 1


def test_wizard_blocks_missing_passport(page, server):
    page.goto(server + "/new")
    page.click("#next")
    page.get_by_role("alert").first.wait_for()
    assert "passport" in page.get_by_role("alert").first.inner_text().lower()


def test_next_task_done_raises_readiness(page, server):
    demo(page, server)
    before = int(re.search(r"(\d+) of", page.locator("#next-card").inner_text()).group(1))
    page.click("#next-done")
    page.wait_for_timeout(800)
    after = int(re.search(r"(\d+) of", page.locator("#next-card").inner_text()).group(1))
    assert after == before + 1


def test_plan_b_and_days(page, server):
    tid = demo(page, server)
    page.goto(f"{server}/trip/{tid}/plan")
    page.wait_for_timeout(500)
    page.click("#day4")
    page.get_by_role("heading", name=re.compile("Day 5 ·")).wait_for()
    page.click("#planb")
    dlg = page.get_by_role("dialog")
    assert "If it rains" in dlg.inner_text() and "110" in dlg.inner_text()


def test_log_cost_and_settle(page, server):
    tid = demo(page, server)
    page.goto(f"{server}/trip/{tid}/money")
    page.click("#add-expense")
    dlg = page.get_by_role("dialog")
    dlg.get_by_label("What").fill("Ramen")
    dlg.get_by_label("Amount").fill("8000")
    page.click("#exp-save")
    page.wait_for_timeout(600)
    assert "Ramen" in page.locator("#main").inner_text()
    assert "→" in page.locator("#settle").inner_text()


def test_share_link_join(page, server, browser):
    tid = demo(page, server)
    page.goto(f"{server}/trip/{tid}/group")
    page.click("#make-link")
    url = page.locator("#share-url").inner_text().strip()
    assert "/s/" in url
    other = browser.new_context(viewport=page.viewport_size)
    p2 = other.new_page()
    p2.goto(server + "/s/" + url.split("/s/")[1])
    p2.get_by_role("button", name="I'm Lu").click()
    p2.wait_for_url(re.compile(rf".*/trip/{tid}$"))
    assert "four friends" in p2.locator("#trip-title").inner_text()
    p2.goto(f"{server}/trip/{tid}/papers")
    assert p2.get_by_text("Only my to-dos", exact=True).count() == 1
    other.close()


def test_booking_screen_books_a_city(page, server):
    tid = demo(page, server)
    page.goto(f"{server}/trip/{tid}/stays")
    assert "1 of 3 cities booked" in page.locator("#stays-progress").inner_text()
    assert page.get_by_text("Recommended", exact=False).first.is_visible()
    page.click("#book1")
    dlg = page.get_by_role("dialog")
    dlg.get_by_label("Booking reference (optional)").fill("KY-123")
    page.click("#save-booking")
    page.get_by_text("2 of 3 cities booked").wait_for()
    assert "KY-123" in page.locator("#main").inner_text()


def test_change_time_in_place(page, server):
    tid = demo(page, server)
    page.goto(f"{server}/trip/{tid}/plan?day=1")
    page.wait_for_timeout(500)
    page.locator(".q-expansion-item").last.click()
    page.get_by_role("button", name="Change time").last.click()
    dlg = page.get_by_role("dialog")
    dlg.get_by_label("Start").fill("21:30")
    page.click("#save-time")
    page.wait_for_timeout(800)
    assert not page.get_by_role("dialog").is_visible()
    assert "21:30" in page.locator(".tl").inner_text()
