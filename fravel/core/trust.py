"""Trust rules: no VERIFIED fact without a source; flag sources older than 90 days."""
from __future__ import annotations

from datetime import date

from fravel.data_loader import ref
from fravel.models import Item

STALE_DAYS = 90


class TrustError(ValueError):
    pass


def require_source(item: Item) -> None:
    """Raise if an item claims VERIFIED without a known source."""
    if item.trust == "VERIFIED" and (not item.source_id or item.source_id not in ref().sources):
        raise TrustError(f"VERIFIED without a source: {item.title}")


def downgrade_unsourced(item: Item) -> bool:
    """Turn an unsourced VERIFIED into ESTIMATED (used for AI drafts). Returns True if changed."""
    if item.trust == "VERIFIED" and (not item.source_id or item.source_id not in ref().sources):
        item.trust = "ESTIMATED"
        return True
    return False


def stale_sources(today: date) -> set[str]:
    out = set()
    for sid, s in ref().sources.items():
        try:
            if (today - date.fromisoformat(s.checked)).days > STALE_DAYS:
                out.add(sid)
        except ValueError:
            out.add(sid)
    return out


def verified_without_source(items: list[Item]) -> list[Item]:
    return [i for i in items if i.trust == "VERIFIED" and (not i.source_id or i.source_id not in ref().sources)]
