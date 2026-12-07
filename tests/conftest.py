from __future__ import annotations

from datetime import date

import pytest

from fravel.core.factory import create_bundle, demo_bundle

TODAY = date(2026, 12, 7)


@pytest.fixture
def today() -> date:
    return TODAY


@pytest.fixture
def demo():
    return demo_bundle(TODAY)


def make(**kw):
    """Build a trip from wizard-style data with sensible defaults."""
    d = {"kind": "solo", "dest": "Japan", "start": "2027-04-06", "level": "balanced", "pace": "balanced", "interests": [],
         "travellers": [{"nickname": "Me", "passport": "Spain"}], "stops": [{"city": "Tokyo", "nights": 3}], "long_flight": True}
    d.update(kw)
    return create_bundle(d)


@pytest.fixture
def maker():
    return make
