"""Which browser are we in? In-app browsers (LINE, Instagram…) block pop-ups and downloads without saying so."""
from __future__ import annotations

import re
from dataclasses import dataclass

_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("LINE", re.compile(r"\bLine/\d", re.I)),
    ("Instagram", re.compile(r"Instagram")),
    ("Messenger", re.compile(r"MessengerForiOS|FB_IAB/MESSENGER|FBAN/Messenger", re.I)),
    ("Facebook", re.compile(r"FBAN|FBAV|FB_IAB")),
    ("TikTok", re.compile(r"musical_ly|BytedanceWebview|TikTok", re.I)),
    ("X", re.compile(r"Twitter")),
    ("WeChat", re.compile(r"MicroMessenger")),
]


@dataclass(frozen=True, slots=True)
class InApp:
    in_app: bool
    name: str | None = None


def in_app_browser(user_agent: str | None) -> InApp:
    ua = user_agent or ""
    for name, rx in _RULES:
        if rx.search(ua):
            return InApp(True, name)
    return InApp(False)
