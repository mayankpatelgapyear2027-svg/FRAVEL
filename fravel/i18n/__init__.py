"""Tiny i18n: JSON string tables, English fallback, RTL flag."""
from __future__ import annotations

import json
from functools import lru_cache

from fravel.config import I18N_DIR

LOCALES = {"en": "English", "es": "Español"}
RTL = {"ar", "he", "fa", "ur"}


@lru_cache
def table(locale: str) -> dict[str, str]:
    path = I18N_DIR / f"{locale}.json"
    return json.loads(path.read_text("utf-8")) if path.exists() else {}


def t(key: str, locale: str = "en") -> str:
    return table(locale).get(key) or table("en").get(key) or key


def is_rtl(locale: str) -> bool:
    return locale.split("-")[0] in RTL
