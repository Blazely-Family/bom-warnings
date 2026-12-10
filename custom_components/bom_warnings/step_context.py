"""What every pipeline step may use besides the Run: the web, a cache, the time.

fetch(url) -> str     GET a BoM URL as text; raises FetchError on any failure.
cache                 dict kept between refreshes, so unchanged warnings are
                      not downloaded again. Steps own their own keys.
now                   the refresh time (UTC), so every step agrees on it.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


class FetchError(Exception):
    """A BoM URL could not be read (network, timeout or non-200 answer)."""


@dataclass
class StepContext:
    """Shared tools for one refresh."""

    fetch: Callable[[str], Awaitable[str]]
    now: datetime
    cache: dict[str, Any] = field(default_factory=dict)
