"""Mobile edge cases from the build prompt v2.1 §15, checked in the real app (phone sizes, LINE, big text, back button)."""
from __future__ import annotations

import re

import pytest
from conftest import demo

pytestmark = pytest.mark.e2e

LINE_UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Safari Line/13.20.0"
PAGES = ["", "/plan", "/route", "/stays", "/papers", "/money", "/group", "/guide", "/after", "/today", "/more"]


def phone(browser, w=390, h=844, **kw):
    ctx = browser.new_context(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True, **kw)
    pg = ctx.new_page()
    pg.set_default_timeout(10000)
    return ctx, pg


def test_amount_typed_on_japanese_keyboard(browser, server):
    ctx, page = phone(browser)
    tid = demo(page, server)
    page.goto(f"{server}/trip/{tid}/money")
    page.click("#add-expense")
    dlg = page.get_by_role("dialog")
    dlg.get_by_label("What").fill("Ramen")
    amount = dlg.get_by_label("Amount")
    amount.fill("abc")
    page.click("#exp-save")
    page.wait_for_timeout(300)
    assert page.get_by_role("dialog").is_visible(), "an unreadable amount must not be saved"
    amount.fill("４，８００")
    page.wait_for_timeout(300)
    assert "4,800" in page.get_by_role("dialog").inner_text(), "live preview missing"
    page.click("#exp-save")
    page.wait_for_timeout(800)
    assert not page.get_by_role("dialog").is_visible()
    assert "Ramen" in page.content()
    ctx.close()


def test_back_button_steps_between_screens(browser, server):
    ctx, page = phone(browser)
    tid = demo(page, server)
    page.goto(f"{server}/trip/{tid}/plan")
    page.goto(f"{server}/trip/{tid}/money")
    page.go_back()
    page.wait_for_url(re.compile(r".*/plan$"))
    page.go_back()
    page.wait_for_url(re.compile(rf".*/trip/{tid}$"))
    ctx.close()


def test_line_browser_notice_and_copy_text(browser, server):
    ctx, page = phone(browser, user_agent=LINE_UA)
    tid = demo(page, server)
    page.goto(f"{server}/trip/{tid}/guide")
    page.wait_for_timeout(500)
    assert "You're inside LINE" in page.content()
    page.click("#copy-text")
    page.wait_for_timeout(400)
    box = page.get_by_role("dialog").locator("textarea")
    assert box.count() == 1 and len(box.input_value()) > 50
    ctx.close()


@pytest.mark.parametrize("w,h,big", [(280, 653, False), (320, 568, False), (844, 390, False), (390, 844, True)], ids=["280px", "320px", "landscape", "text200"])
def test_no_sideways_scroll(browser, server, w, h, big):
    ctx, page = phone(browser, w, h)
    tid = demo(page, server)
    bad = []
    for p in PAGES:
        page.goto(f"{server}/trip/{tid}{p}")
        if big:
            page.add_style_tag(content="html{font-size:200%!important}")
        page.wait_for_timeout(500)
        sw = page.evaluate("document.documentElement.scrollWidth")
        if sw > w + 1:
            bad.append(f"{p or '/'}:{sw}")
    ctx.close()
    assert not bad, bad
