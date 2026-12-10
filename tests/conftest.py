"""Shared test fixtures: made-up BoM feeds and warning files for one state.

All data in tests/fixtures is invented for these tests; it only follows the
shape of BoM's real RSS and AMOC XML.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from custom_components.bom_warnings.const import AMOC_URL, FEED_URL, STATES

FIXTURES = Path(__file__).parent / "fixtures"
STATE = "NSW"
NOW = datetime(2099, 1, 5, 4, 0, tzinfo=UTC)
MARINE_PAGE = "http://reg.bom.gov.au/nsw/warnings/marinewind.shtml"


def fixture(name: str) -> str:
    """A fixture file's text."""
    return (FIXTURES / name).read_text(encoding="utf-8")


def bom_urls() -> dict[str, str]:
    """URL -> text for everything the made-up state serves (others are 404)."""
    feeds = STATES[STATE]
    return {
        FEED_URL.format(feed=feeds["land"]): fixture("land.xml"),
        FEED_URL.format(feed=feeds["marine"]): fixture("marine.xml"),
        MARINE_PAGE: fixture("marinewind.html"),
        **{AMOC_URL.format(product=p): fixture(f"{p}.amoc.xml") for p in ("IDN21033", "IDN29000", "IDN20100")},
    }


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Load custom_components/ in every test."""
    yield


@pytest.fixture
def bom(aioclient_mock):
    """Serve the made-up feeds and warnings; anything else answers 404."""
    for url, text in bom_urls().items():
        aioclient_mock.get(url, text=text)
    aioclient_mock.get(AMOC_URL.format(product="IDN36600"), status=404)
    return aioclient_mock
