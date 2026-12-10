"""Build the pipeline's Settings from a config entry's data and options.

Input:  state (from entry data) and the options mapping (see const.DEFAULT_OPTIONS).
Output: a Settings with every chosen area code, its names and the wanted types.
Extra area codes are typed by the user, comma or space separated, case ignored.
"""

from __future__ import annotations

from collections.abc import Mapping
import re
from typing import Any

from . import areas
from .const import (
    CONF_COASTS,
    CONF_DISTRICTS,
    CONF_EXTRA_AREAS,
    CONF_OTHER_TYPES,
    CONF_STATEWIDE,
    CONF_TYPES,
    DEFAULT_OPTIONS,
    WARNING_TYPES,
)
from .model import Settings


def extra_codes(text: str) -> list[str]:
    """Area codes from free text: "abc_rc001, ABC_RS002" -> ["ABC_RC001", "ABC_RS002"]."""
    return [c.upper() for c in re.split(r"[\s,;]+", text or "") if c]


def build_settings(state: str, options: Mapping[str, Any]) -> Settings:
    """Settings for one config entry."""
    opts = {**DEFAULT_OPTIONS, **options}
    codes = [*opts[CONF_DISTRICTS], *opts[CONF_COASTS], *extra_codes(opts[CONF_EXTRA_AREAS])]
    return Settings(
        state=state,
        areas=frozenset(codes),
        statewide=bool(opts[CONF_STATEWIDE]),
        types=frozenset(opts[CONF_TYPES]),
        other_types=bool(opts[CONF_OTHER_TYPES]),
        known_types=frozenset(WARNING_TYPES),
        area_names={code: areas.name(code) for code in codes},
    )
