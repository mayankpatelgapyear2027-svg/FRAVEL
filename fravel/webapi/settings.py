"""Website/API settings, read from environment variables on every call (so tests and restarts pick up changes)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from fravel import config

_TRUE = {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class WebSettings:
    web_dir: Path            # the built website (web/site)
    cloud: bool              # save trips on the server (share links, other devices); off by default
    origins: tuple[str, ...]  # extra origins allowed to call /api (when the site is hosted elsewhere)
    writer: str              # anthropic | http | off
    writer_url: str          # FRAVEL_WRITER=http: your service's endpoint
    writer_token: str        # optional bearer token sent to it
    max_tokens: int          # answer length for a whole trip
    rate: int                # trip-writing requests per client per 10 minutes
    geoapify_key: str        # map search and walking routes; empty = off
    max_trip_bytes: int      # largest trip the server stores


def settings() -> WebSettings:
    env = os.environ.get
    return WebSettings(
        web_dir=Path(env("FRAVEL_WEB_DIR", str(config.PACKAGE_DIR.parent / "web" / "site"))),
        cloud=env("FRAVEL_WEB_CLOUD", "").strip().lower() in _TRUE,
        origins=tuple(o.strip().rstrip("/") for o in env("FRAVEL_WEB_ORIGINS", "").split(",") if o.strip()),
        writer=env("FRAVEL_WRITER", "anthropic").strip().lower() or "anthropic",
        writer_url=env("FRAVEL_WRITER_URL", "").strip(),
        writer_token=env("FRAVEL_WRITER_TOKEN", "").strip(),
        max_tokens=_int(env("FRAVEL_WEB_MAX_TOKENS", ""), 16000, 1000, 64000),
        rate=_int(env("FRAVEL_WEB_RATE", ""), 12, 1, 1000),
        geoapify_key=env("FRAVEL_GEOAPIFY_KEY", "").strip(),
        max_trip_bytes=_int(env("FRAVEL_WEB_MAX_TRIP_BYTES", ""), 2_000_000, 10_000, 20_000_000),
    )


def _int(raw: str, default: int, lo: int, hi: int) -> int:
    try:
        return max(lo, min(hi, int(raw)))
    except ValueError:
        return default
