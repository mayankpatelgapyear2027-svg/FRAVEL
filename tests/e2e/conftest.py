"""Shared fixtures for the browser tests: start the app once, one Chrome, desktop and phone pages."""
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


@pytest.fixture
def demo_trip():
    """Returns a function that opens the demo trip and gives back its id."""
    return demo


def demo(page, server) -> str:
    page.goto(server + "/")
    page.click("#demo")
    page.wait_for_url(re.compile(r".*/trip/[0-9a-f]+$"))
    return page.url.rsplit("/", 1)[1]
