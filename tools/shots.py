"""Walk every screen at desktop and phone width, save screenshots, report console errors and horizontal overflow.

Usage: python tools/shots.py http://localhost:8090 docs/screens
"""
from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080"
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "docs/screens")
OUT.mkdir(parents=True, exist_ok=True)
PAGES = ["", "/plan", "/route", "/stays", "/papers", "/money", "/group", "/guide", "/after", "/today", "/more"]

problems: list[str] = []
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for name, w, h in (("desktop", 1280, 860), ("phone", 390, 844)):
        ctx = br.new_context(viewport={"width": w, "height": h})
        page = ctx.new_page()
        page.on("console", lambda m, name=name: m.type == "error" and "ERR_TUNNEL" not in m.text and "fonts" not in m.text and problems.append(f"{name} console: {m.text[:200]}"))
        page.on("pageerror", lambda ex, name=name: problems.append(f"{name} pageerror: {ex}"))
        page.goto(BASE + "/")
        page.wait_for_timeout(800)
        page.screenshot(path=str(OUT / f"{name}-00-home.png"), full_page=True)
        page.click("#demo")
        page.wait_for_url("**/trip/*")
        tid = page.url.rstrip("/").split("/trip/")[1].split("/")[0]
        for i, p in enumerate(PAGES, 1):
            page.goto(f"{BASE}/trip/{tid}{p}")
            page.wait_for_timeout(700)
            over = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            if over > 1:
                problems.append(f"{name} {p or '/'}: horizontal overflow {over}px")
            if "can't open" in page.content():
                problems.append(f"{name} {p}: not found")
            page.screenshot(path=str(OUT / f"{name}-{i:02d}-{(p.strip('/') or 'trip')}.png"), full_page=(name == "phone"))
        page.goto(BASE + "/new")
        page.wait_for_timeout(600)
        page.screenshot(path=str(OUT / f"{name}-20-wizard.png"))
        page.goto(BASE + "/settings")
        page.wait_for_timeout(500)
        page.screenshot(path=str(OUT / f"{name}-21-settings.png"))
        ctx.close()
    br.close()
print("\n".join(problems) or "no problems")
