"""Text helpers that are safe for Japanese, emoji and other non-Latin text."""
from __future__ import annotations


def clip(s: object, n: int) -> str:
    """Cut to n characters (code points). Python strings are code points, so this never splits a surrogate pair."""
    return str(s if s is not None else "")[: max(0, n)]
