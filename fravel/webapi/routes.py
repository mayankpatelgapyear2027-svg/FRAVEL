"""The /api routes and the /web mount. See web/API.md for the contract the website expects."""
from __future__ import annotations

import json
import re
import time
from collections import defaultdict, deque
from typing import Any

from fastapi import APIRouter, FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse, Response, StreamingResponse

from fravel.webapi import store
from fravel.webapi.settings import settings
from fravel.webapi.writer import WriterError, WriterRateLimited, get_writer

ID_RE = re.compile(r"^[A-Za-z0-9_-]{6,64}$")
EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,190}\.[^@\s]{2,24}$")
MAX_MESSAGES, MAX_CHARS = 12, 400_000
GEO = {  # kind -> (Geoapify path, fixed params the page leaves out, params the page may send)
    "search": ("geocode/search", {"format": "json"}, {"text", "limit", "lang", "filter", "bias"}),
    "auto": ("geocode/autocomplete", {"format": "json"}, {"text", "limit", "lang", "bias"}),
    "route": ("routing", {"mode": "walk", "details": "instruction_details", "format": "geojson"}, {"waypoints", "lang"}),
}


def err(status: int, code: str, **extra: Any) -> JSONResponse:
    return JSONResponse({"error": code, **extra}, status_code=status, headers={"cache-control": "no-store"})


class RateLimit:
    """At most `n` requests per client in `window` seconds (in memory: one process; put a shared limiter in front for more)."""

    def __init__(self, window: float = 600.0) -> None:
        self.window = window
        self.hits: defaultdict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str, n: int, now: float | None = None) -> bool:
        now = time.monotonic() if now is None else now
        q = self.hits[key]
        while q and now - q[0] > self.window:
            q.popleft()
        if len(q) >= n:
            return False
        q.append(now)
        return True


_limit = RateLimit()


async def _json(request: Request, max_bytes: int) -> Any:
    raw = await request.body()
    if len(raw) > max_bytes:
        raise ValueError("too_large")
    return json.loads(raw or b"null")


def _client(request: Request) -> str:
    return request.client.host if request.client else "?"


def create_router() -> APIRouter:
    r = APIRouter(prefix="/api")

    @r.get("/health")
    def health() -> JSONResponse:
        s = settings()
        w = get_writer(s)
        return JSONResponse({"ok": True, "ai": w.available(), "writer": w.name, "cloud": s.cloud, "geo": bool(s.geoapify_key), "email": False},
                            headers={"cache-control": "no-store"})

    @r.post("/generate")
    async def generate(request: Request) -> Response:
        s = settings()
        w = get_writer(s)
        # The page probes with an empty body: 400 means "AI is here", anything else means "plan without AI".
        if not w.available():
            return err(503, "ai_off")
        try:
            body = await _json(request, MAX_CHARS * 2)
        except ValueError as e:
            return err(413 if str(e) == "too_large" else 400, str(e) if str(e) == "too_large" else "bad_request")
        msgs = body.get("messages") if isinstance(body, dict) else None
        if not isinstance(msgs, list) or not (1 <= len(msgs) <= MAX_MESSAGES):
            return err(400, "bad_request")
        clean: list[dict[str, str]] = []
        for m in msgs:
            if not isinstance(m, dict) or m.get("role") not in ("user", "assistant") or not isinstance(m.get("content"), str) or not m["content"].strip():
                return err(400, "bad_request")
            clean.append({"role": m["role"], "content": m["content"]})
        if clean[0]["role"] != "user" or sum(len(m["content"]) for m in clean) > MAX_CHARS:
            return err(400, "bad_request")
        if not _limit.allow("gen:" + _client(request), s.rate):
            return err(429, "rate")
        try:
            stream = await w.open(clean, s.max_tokens)
        except WriterRateLimited:
            return err(429, "rate")
        except WriterError:
            return err(502, "ai_error")
        return StreamingResponse(stream, media_type="text/event-stream", headers={"cache-control": "no-store", "x-accel-buffering": "no"})

    @r.post("/trips")
    async def trips_create(request: Request) -> JSONResponse:
        s = settings()
        if not s.cloud:
            return err(404, "cloud_off")
        if not _limit.allow("trip:" + _client(request), 120):
            return err(429, "rate")
        try:
            body = await _json(request, s.max_trip_bytes)
        except ValueError as e:
            return err(413 if str(e) == "too_large" else 400, "too_large" if str(e) == "too_large" else "bad_request")
        data = body.get("data") if isinstance(body, dict) else None
        if not isinstance(data, dict) or not _valid_trip(data):
            return err(400, "bad_request")
        tid, rev = store.create(data)
        return JSONResponse({"id": tid, "rev": rev}, status_code=201)

    @r.get("/trips/{tid}")
    def trips_get(tid: str) -> JSONResponse:
        if not settings().cloud:
            return err(404, "cloud_off")
        got = store.get(tid) if ID_RE.match(tid) else None
        if got is None:
            return err(404, "notfound")
        data, rev = got
        return JSONResponse({"data": data, "rev": rev}, headers={"cache-control": "no-store"})

    @r.put("/trips/{tid}")
    async def trips_put(tid: str, request: Request) -> JSONResponse:
        s = settings()
        if not s.cloud:
            return err(404, "cloud_off")
        if not ID_RE.match(tid):
            return err(404, "notfound")
        try:
            body = await _json(request, s.max_trip_bytes)
        except ValueError as e:
            return err(413 if str(e) == "too_large" else 400, "too_large" if str(e) == "too_large" else "bad_request")
        data = body.get("data") if isinstance(body, dict) else None
        base = body.get("baseRev") if isinstance(body, dict) else None
        if not isinstance(data, dict) or not _valid_trip(data) or (base is not None and not isinstance(base, int)):
            return err(400, "bad_request")
        try:
            rev = store.update(tid, data, base)
        except KeyError:
            return err(404, "notfound")
        except store.Conflict as c:
            return err(409, "conflict", data=c.data, rev=c.rev)
        return JSONResponse({"rev": rev})

    @r.post("/email")
    async def email(request: Request) -> JSONResponse:
        # Slot for a mail service: validate here, then send a link to /web/index.html?viaje=<id>.
        # Until one is wired in, the page shows "the email couldn't be sent" and the link stays copyable.
        try:
            body = await _json(request, 4_000)
        except ValueError:
            return err(400, "bad_request")
        to = body.get("to") if isinstance(body, dict) else None
        if not isinstance(to, str) or not EMAIL_RE.match(to):
            return err(400, "bad_email")
        return err(501, "email_off")

    @r.get("/geo/{kind}")
    async def geo(kind: str, request: Request) -> Response:
        s = settings()
        if kind not in GEO:
            return err(404, "notfound")
        if not s.geoapify_key:
            return err(503, "geo_off")
        if not _limit.allow("geo:" + _client(request), 300):
            return err(429, "rate")
        path, fixed, allowed = GEO[kind]
        params = {k: v[:500] for k, v in request.query_params.items() if k in allowed}
        params.update(fixed)
        params["apiKey"] = s.geoapify_key
        import httpx

        try:
            async with httpx.AsyncClient(timeout=12.0) as c:
                resp = await c.get(f"https://api.geoapify.com/v1/{path}", params=params)
        except httpx.HTTPError:
            return err(502, "geo_error")
        return Response(resp.content, status_code=resp.status_code, media_type="application/json")

    return r


def _valid_trip(data: Any) -> bool:
    return isinstance(data, dict) and isinstance(data.get("trip"), dict)


def config_js() -> str:
    """The website's runtime config when this app serves it: same-origin API; cloud saving only if switched on."""
    s = settings()
    cfg = {"api": "/api", "cloud": s.cloud}
    return "window.ATP_CONFIG = Object.assign(" + json.dumps(cfg) + ", window.ATP_CONFIG || {});\n"


def mount(app: FastAPI) -> None:
    """Add /api and serve the website at /web (the NiceGUI app is a FastAPI app)."""
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.staticfiles import StaticFiles

    s = settings()
    app.include_router(create_router())
    if s.origins:  # only needed when the website is hosted on another domain
        app.add_middleware(CORSMiddleware, allow_origins=list(s.origins), allow_methods=["GET", "POST", "PUT"], allow_headers=["content-type"])

    @app.get("/web/config.js", include_in_schema=False)
    def _web_config() -> Response:
        return Response(config_js(), media_type="text/javascript", headers={"cache-control": "no-store"})

    @app.get("/web", include_in_schema=False)
    def _web_root() -> RedirectResponse:
        return RedirectResponse("/web/index.html")

    if (s.web_dir / "index.html").exists():
        app.mount("/web", StaticFiles(directory=s.web_dir, html=True), name="fravel-web")
