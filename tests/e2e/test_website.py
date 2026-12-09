"""The website (web/site) served by the app at /web (uses the shared `browser` fixture from conftest.py), talking to /api. Run: pytest -m e2e tests/e2e/test_website.py

A stand-in writer service plays the AI: the app is started with FRAVEL_WRITER=http pointing at it, so the whole
path is real (page -> /api/generate -> HttpWriter -> service -> streamed events -> page) without an Anthropic key.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

pw = pytest.importorskip("playwright.sync_api")
pytestmark = pytest.mark.e2e
ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "web" / "site"
MARKER = '(0,s0.createRoot)(document.getElementById("root"))'
DATES_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}): (?:noche en|último d)", re.M)


class Writer(BaseHTTPRequestHandler):
    """Answers like Claude would, from the engine's own plan (handed over by the test as `raw`)."""
    raw: dict = {}
    calls: list = []

    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        first, last = body["messages"][0]["content"], body["messages"][-1]["content"]
        if "Tu viaje tiene estos errores" in last:
            Writer.calls.append("fix")
            text = "sorry"
        elif "Solo estos d" in first:
            dates = DATES_RE.findall(first)
            Writer.calls.append("days:" + ",".join(dates))
            text = json.dumps({"dias": [d for d in Writer.raw["dias"] if d["fecha"] in dates]}, ensure_ascii=False)
        else:
            Writer.calls.append("route")
            text = json.dumps({k: v for k, v in Writer.raw.items() if k != "dias"}, ensure_ascii=False)
        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.end_headers()
        for i in range(0, len(text), 500):
            ev = {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": text[i:i + 500]}}
            self.wfile.write(f"event: content_block_delta\ndata: {json.dumps(ev)}\n\n".encode())
        self.wfile.write(b'event: message_delta\ndata: {"type":"message_delta","delta":{"stop_reason":"end_turn"}}\n\n')


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="module")
def site_server(tmp_path_factory):
    if not (SITE / "index.html").exists():
        pytest.skip("build the website first: python web/src/build.py")
    tmp = tmp_path_factory.mktemp("web")
    shutil.copytree(SITE, tmp / "site")
    html = (tmp / "site" / "index.html").read_text(encoding="utf-8")
    assert html.count(MARKER) == 1
    # test-only copy: expose the engine so the test can give the stand-in writer the matching plan
    (tmp / "site" / "index.html").write_text(html.replace(MARKER, "window.__T={_f:_f,wv:wv};" + MARKER), encoding="utf-8")
    writer = ThreadingHTTPServer(("127.0.0.1", free_port()), Writer)
    threading.Thread(target=writer.serve_forever, daemon=True).start()
    port = free_port()
    env = {**{k: v for k, v in os.environ.items() if not k.startswith(("PYTEST", "NICEGUI"))},
           "FRAVEL_DB": str(tmp / "web.db"), "FRAVEL_PORT": str(port), "ANTHROPIC_API_KEY": "", "FRAVEL_WEB_DIR": str(tmp / "site"),
           "FRAVEL_WRITER": "http", "FRAVEL_WRITER_URL": f"http://127.0.0.1:{writer.server_address[1]}/write",
           "FRAVEL_WEB_CLOUD": "1", "FRAVEL_WEB_RATE": "500"}
    proc = subprocess.Popen([sys.executable, "-m", "fravel.app"], env=env, cwd=ROOT, stdout=open(tmp / "app.log", "w"), stderr=subprocess.STDOUT)
    url = f"http://127.0.0.1:{port}"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for _ in range(160):
        try:
            opener.open(url + "/api/health", timeout=2)
            break
        except OSError:
            time.sleep(0.25)
    else:
        raise RuntimeError((tmp / "app.log").read_text()[-2000:])
    yield url, opener
    proc.terminate()
    proc.wait(10)
    writer.shutdown()


def open_page(browser, url, width=1280):
    ctx = browser.new_context(viewport={"width": width, "height": 860}, locale="en-GB")
    pg = ctx.new_page()
    pg.errors = []
    pg.on("pageerror", lambda e: pg.errors.append(str(e)))
    pg.route("https://cdn.jsdelivr.net/**", lambda r: r.abort())  # the in-page Python falls back to JavaScript; faster offline
    pg.add_init_script("localStorage.getItem('atp:v1:lang')||localStorage.setItem('atp:v1:lang','\"en\"')")
    pg.set_default_timeout(20000)
    return ctx, pg


def test_site_is_served_with_server_config(site_server, browser):
    url, opener = site_server
    health = json.loads(opener.open(url + "/api/health").read())
    assert health["ai"] is True and health["writer"] == "http" and health["cloud"] is True
    ctx, pg = open_page(browser, url)
    pg.goto(url + "/web/index.html#/privacy")
    pg.wait_for_timeout(800)
    assert pg.evaluate("window.ATP_CONFIG") == {"api": "/api", "cloud": True}
    body = pg.inner_text("body")
    assert "FRAVEL server" in body and "trips also on the FRAVEL server" in body  # privacy page says what the server receives
    assert not pg.errors
    ctx.close()


def test_ai_trip_through_the_api_and_cloud_save(site_server, browser):
    url, opener = site_server
    ctx, pg = open_page(browser, url)
    saved = []
    pg.on("response", lambda r: saved.append((r.request.method, r.status)) if r.url.endswith("/api/trips") else None)
    pg.goto(url + "/web/index.html#/")
    pg.wait_for_timeout(600)
    a = pg.evaluate("__T._f()")
    Writer.raw = pg.evaluate("a => __T.wv(a, 'en')", a)
    Writer.calls.clear()
    ctx.close()
    # a fresh page with the example's answers already saved as the draft, opened on the last step
    ctx, pg = open_page(browser, url)
    pg.on("response", lambda r: saved.append((r.request.method, r.status)) if r.url.endswith("/api/trips") else None)
    pg.add_init_script("localStorage.setItem('atp:v1:draft', " + json.dumps(json.dumps({**a, "step": 5, "xTier": "mid"})) + ")")
    pg.goto(url + "/web/index.html#/plan/profile")
    pg.wait_for_timeout(1000)
    assert "AI runs on the FRAVEL server" in pg.inner_text("body")
    pg.get_by_role("button", name=re.compile("Generate My Trip|Create my trip")).last.click()
    try:
        pg.wait_for_function("location.hash.startsWith('#/trip/')", timeout=90000)
    except Exception as e:
        raise AssertionError(f"no trip; writer calls={Writer.calls}; hash={pg.evaluate('location.hash')}; errors={pg.errors}; body={pg.inner_text('body')[:1500]}") from e
    pg.wait_for_timeout(2500)
    assert Writer.calls[0] == "route" and any(c.startswith("days:") for c in Writer.calls)
    assert ("POST", 201) in saved  # cloud save on: the new trip got a server copy
    tid = pg.evaluate("Object.values(JSON.parse(localStorage.getItem('atp:v1:cloud')||'{}')).map(x=>x.cid).filter(Boolean)[0]||null")
    assert tid, "the page kept no server id for the trip"
    got = json.loads(opener.open(f"{url}/api/trips/{tid}").read())
    assert got["rev"] >= 1 and got["data"]["trip"]["days"], "server copy has the trip's days"
    assert not pg.errors
    ctx.close()
