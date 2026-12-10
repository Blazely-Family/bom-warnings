"""The catalogue of BoM areas a user can pick (built by tools/build_areas.py).

districts(state) -> {code: name}   forecast districts of a state
coasts(state)    -> {code: name}   coastal waters of a state
name(code)       -> str            any catalogued area's name, or the code
The file is small and read once, on first use.
"""

from __future__ import annotations

from functools import cache
import json
from pathlib import Path

_FILE = Path(__file__).with_name("areas.json")


@cache
def _catalogue() -> dict[str, dict[str, dict[str, str]]]:
    return json.loads(_FILE.read_text(encoding="utf-8"))


def districts(state: str) -> dict[str, str]:
    """Forecast districts of a state."""
    return _catalogue().get(state, {}).get("districts", {})


def coasts(state: str) -> dict[str, str]:
    """Coastal waters of a state."""
    return _catalogue().get(state, {}).get("coasts", {})


def name(code: str) -> str:
    """The area's name, or the code itself when it isn't catalogued."""
    state = code.split("_")[0]
    return districts(state).get(code) or coasts(state).get(code) or code
