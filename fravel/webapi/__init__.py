"""HTTP API for the FRAVEL website (web/site), served by this app under /api, and the website itself under /web.

The website (a single-page app, see web/README.md) talks to the contract in web/API.md:

    GET  /api/health          what is switched on
    POST /api/generate        write a trip: {messages} -> Server-Sent Events in Anthropic's stream format
    POST /api/trips           save a trip for links and other devices (only with FRAVEL_WEB_CLOUD=1)
    GET  /api/trips/{id}      load it
    PUT  /api/trips/{id}      update it (409 + the newer copy when someone saved first)
    POST /api/email           send a trip link by email (a slot: 501 until a mail service is wired in)
    GET  /api/geo/{kind}      map search and walking routes through Geoapify, key kept on the server

Who does the AI work is pluggable (fravel/webapi/writer.py): Claude through the Anthropic API (default),
your own service over HTTP (FRAVEL_WRITER=http), or nothing (FRAVEL_WRITER=off). Keys stay in environment variables.
"""
from __future__ import annotations

from fravel.webapi.routes import config_js, create_router, mount

__all__ = ["config_js", "create_router", "mount"]
