"""Optional Anthropic client. The app works fully without a key; AI output is never labelled VERIFIED."""
from __future__ import annotations

import json
import re
from typing import Any

from fravel import config
from fravel.core.text import clip

SYSTEM = ("You suggest things to do for a travel planning app. Reply with JSON only: a list of objects with keys "
          "name (short), minutes (integer), note (one plain sentence), indoor (true/false). Suggest real, well-known places only. "
          "Never give prices, opening hours, visa or health rules. If unsure, suggest fewer.")


def available() -> bool:
    return bool(config.anthropic_key())


def build_prompt(city: str, country: str, interests: list[str], pace: str, avoid: list[str], step_free: bool) -> str:
    """No personal data goes to the model: no nicknames, passports or food needs — only the city and travel style."""
    parts = [f"City: {city}, {country}.", f"Pace: {pace}.", f"Interests: {', '.join(interests) or 'anything'}."]
    if step_free:
        parts.append("Only places reachable without stairs.")
    if avoid:
        parts.append("Already planned (do not repeat): " + "; ".join(avoid[:30]) + ".")
    parts.append("Give 4 suggestions.")
    return " ".join(parts)


def parse_ideas(text: str) -> list[dict[str, Any]]:
    """Defensive parse: find the JSON list, keep only well-formed entries, clamp values."""
    m = re.search(r"\[.*\]", text, re.S)
    if not m:
        return []
    try:
        raw = json.loads(m.group(0))
    except ValueError:
        return []
    out = []
    for r in raw if isinstance(raw, list) else []:
        if not isinstance(r, dict) or not str(r.get("name", "")).strip():
            continue
        try:
            minutes = max(30, min(300, int(r.get("minutes", 90))))
        except (TypeError, ValueError):
            minutes = 90
        out.append({"name": clip(str(r["name"]).strip(), 80), "minutes": minutes, "note": clip(str(r.get("note", "")).strip(), 200), "indoor": bool(r.get("indoor"))})
    return out[:6]


TIMEOUT_S = 20.0  # never leave a spinner running on station Wi-Fi


def ask(prompt: str) -> list[dict[str, Any]]:
    import anthropic

    client = anthropic.Anthropic(api_key=config.anthropic_key())
    msg = client.messages.create(model=config.MODEL, max_tokens=600, system=SYSTEM, messages=[{"role": "user", "content": prompt}], timeout=TIMEOUT_S)
    text = "".join(getattr(blk, "text", "") for blk in msg.content)
    return parse_ideas(text)
