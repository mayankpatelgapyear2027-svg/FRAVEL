"""Runtime configuration from environment variables (no secrets in code)."""
from __future__ import annotations

import os
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
DATA_DIR = PACKAGE_DIR / "data"
I18N_DIR = PACKAGE_DIR / "i18n"

DB_PATH = os.environ.get("FRAVEL_DB", str(Path.cwd() / "fravel.db"))
MODEL = os.environ.get("FRAVEL_MODEL", "claude-sonnet-5-5")
PORT = int(os.environ.get("FRAVEL_PORT", "8080"))
STORAGE_SECRET = os.environ.get("FRAVEL_STORAGE_SECRET", "fravel-local-dev-secret")


def anthropic_key() -> str | None:
    """The Anthropic API key, or None when AI features are off."""
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    return key or None
