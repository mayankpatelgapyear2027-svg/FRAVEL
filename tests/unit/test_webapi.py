"""The website API (fravel/webapi): contract, limits, privacy defaults, writer slot."""
from __future__ import annotations

import json
from collections.abc import AsyncIterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from fravel import db
from fravel.webapi import config_js, create_router, mount, store
from fravel.webapi.routes import RateLimit, _limit
from fravel.webapi.settings import settings
from fravel.webapi.writer import HttpWriter, OffWriter, WriterRateLimited, get_writer, set_writer, sse

TRIP = {"trip": {"title": "Trip to Japan", "days": []}, "ui": {}, "answers": {"cc": "JP"}}


class FakeWriter:
    name = "fake"

    def __init__(self, mode: str = "ok") -> None:
        self.mode = mode
        self.seen: list = []

    def available(self) -> bool:
        return True

    async def open(self, messages, max_tokens) -> AsyncIterator[bytes]:
        self.seen.append((messages, max_tokens))
        if self.mode == "rate":
            raise WriterRateLimited()

        async def gen() -> AsyncIterator[bytes]:
            yield sse("content_block_delta", {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": '{"title":'}})
            yield sse("content_block_delta", {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": '"Trip"}'}})
            yield sse("message_delta", {"type": "message_delta", "delta": {"stop_reason": "end_turn"}})
        return gen()


@pytest.fixture
def client(tmp_path, monkeypatch):
    for k in ("FRAVEL_WEB_CLOUD", "FRAVEL_WRITER", "FRAVEL_WRITER_URL", "FRAVEL_GEOAPIFY_KEY", "FRAVEL_WEB_RATE", "ANTHROPIC_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    db.reset_engine(str(tmp_path / "t.db"))
    store.reset()
    _limit.hits.clear()
    app = FastAPI()
    app.include_router(create_router())
    yield TestClient(app)
    set_writer(None)


def events(text: str) -> list[dict]:
    return [json.loads(line[5:]) for line in text.splitlines() if line.startswith("data:")]


def test_health_defaults_are_private_and_ai_off(client):
    h = client.get("/api/health").json()
    assert h == {"ok": True, "ai": False, "writer": "anthropic", "cloud": False, "geo": False, "email": False}


def test_probe_without_ai_is_not_400(client):
    # the page treats exactly 400 on an empty body as "AI available"
    assert client.post("/api/generate", content="{}").status_code == 503


def test_probe_with_ai_is_400_and_stream_is_anthropic_format(client):
    w = FakeWriter()
    set_writer(w)
    assert client.post("/api/generate", content="{}").status_code == 400
    r = client.post("/api/generate", json={"messages": [{"role": "user", "content": "plan Japan"}]})
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/event-stream")
    ev = events(r.text)
    assert "".join(e["delta"]["text"] for e in ev if e["type"] == "content_block_delta") == '{"title":"Trip"}'
    assert ev[-1]["delta"]["stop_reason"] == "end_turn"
    assert w.seen[0][1] == settings().max_tokens


@pytest.mark.parametrize("body", [
    {"messages": []}, {"messages": "x"}, {"messages": [{"role": "system", "content": "x"}]},
    {"messages": [{"role": "assistant", "content": "x"}]}, {"messages": [{"role": "user", "content": "  "}]},
    {"messages": [{"role": "user", "content": "x" * 400_001}]}, {"messages": [{"role": "user", "content": "x"}] * 13},
])
def test_generate_rejects_bad_requests(client, body):
    set_writer(FakeWriter())
    assert client.post("/api/generate", json=body).status_code in (400, 413)


def test_generate_rate_limit_and_upstream_rate(client, monkeypatch):
    monkeypatch.setenv("FRAVEL_WEB_RATE", "2")
    set_writer(FakeWriter())
    ok = {"messages": [{"role": "user", "content": "hi"}]}
    assert [client.post("/api/generate", json=ok).status_code for _ in range(3)] == [200, 200, 429]
    assert client.post("/api/generate", json=ok).json() == {"error": "rate"}
    _limit.hits.clear()
    set_writer(FakeWriter("rate"))
    assert client.post("/api/generate", json=ok).status_code == 429


def test_trips_are_off_unless_cloud_is_on(client):
    assert client.post("/api/trips", json={"data": TRIP}).status_code == 404
    assert client.get("/api/trips/abcdefgh").json() == {"error": "cloud_off"}


def test_trips_create_get_update_and_conflict(client, monkeypatch):
    monkeypatch.setenv("FRAVEL_WEB_CLOUD", "1")
    c = client.post("/api/trips", json={"data": TRIP}).json()
    assert c["rev"] == 1 and len(c["id"]) >= 12
    assert client.get(f"/api/trips/{c['id']}").json() == {"data": TRIP, "rev": 1}
    t2 = {**TRIP, "trip": {"title": "Edited"}}
    assert client.put(f"/api/trips/{c['id']}", json={"data": t2, "baseRev": 1}).json() == {"rev": 2}
    stale = client.put(f"/api/trips/{c['id']}", json={"data": TRIP, "baseRev": 1})
    assert stale.status_code == 409 and stale.json()["data"]["trip"]["title"] == "Edited" and stale.json()["rev"] == 2
    assert client.get("/api/trips/doesnotexist").status_code == 404
    assert client.get("/api/trips/..%2Fetc").status_code == 404
    assert client.post("/api/trips", json={"data": {"no": "trip"}}).status_code == 400


def test_trip_size_limit(client, monkeypatch):
    monkeypatch.setenv("FRAVEL_WEB_CLOUD", "1")
    monkeypatch.setenv("FRAVEL_WEB_MAX_TRIP_BYTES", "10000")
    big = {"trip": {"x": "y" * 20_000}}
    assert client.post("/api/trips", json={"data": big}).status_code == 413


def test_email_is_a_slot(client):
    assert client.post("/api/email", json={"to": "not-an-email"}).status_code == 400
    assert client.post("/api/email", json={"to": "ana@example.com", "id": "x", "lang": "en"}).json() == {"error": "email_off"}


def test_geo_needs_a_server_key(client):
    assert client.get("/api/geo/search?text=Kyoto").json() == {"error": "geo_off"}
    assert client.get("/api/geo/nope").status_code == 404


def test_writer_choice_from_environment(monkeypatch):
    monkeypatch.setenv("FRAVEL_WRITER", "http")
    monkeypatch.setenv("FRAVEL_WRITER_URL", "https://example.com/write")
    w = get_writer(settings())
    assert isinstance(w, HttpWriter) and w.available()
    monkeypatch.setenv("FRAVEL_WRITER", "off")
    assert isinstance(get_writer(settings()), OffWriter)


def test_config_js_defaults(monkeypatch):
    monkeypatch.delenv("FRAVEL_WEB_CLOUD", raising=False)
    assert '"api": "/api"' in config_js() and '"cloud": false' in config_js()
    monkeypatch.setenv("FRAVEL_WEB_CLOUD", "yes")
    assert '"cloud": true' in config_js()


def test_mount_serves_site_and_config(tmp_path, monkeypatch):
    site = tmp_path / "site"
    site.mkdir()
    (site / "index.html").write_text("<!doctype html><title>FRAVEL</title>")
    (site / "config.js").write_text("window.ATP_CONFIG = {};")
    monkeypatch.setenv("FRAVEL_WEB_DIR", str(site))
    app = FastAPI()
    mount(app)
    c = TestClient(app)
    assert "FRAVEL" in c.get("/web/index.html").text
    assert '"api": "/api"' in c.get("/web/config.js").text   # the server's config wins over the static file
    assert c.get("/web", follow_redirects=False).status_code in (307, 308)


def test_rate_limit_window():
    rl = RateLimit(window=10)
    assert [rl.allow("a", 2, now=t) for t in (0, 1, 2)] == [True, True, False]
    assert rl.allow("a", 2, now=12) is True
