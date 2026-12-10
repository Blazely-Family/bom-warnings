"""Compare two refreshes' warnings to say what was issued, updated or ended.

Input:  the previous and the new list of warning records (see shape.py), by "key".
Output: a list of (event_type, record): issued (new key), updated (same key,
        different headline/phase/severity/areas/ends), ended (key gone; the
        record is the last one seen).
"""

from __future__ import annotations

from typing import Any

from .const import EVENT_ENDED, EVENT_ISSUED, EVENT_UPDATED

# The fields whose change counts as an update.
_WATCHED = ("headline", "phase", "severity", "areas", "ends", "title")


def changes(old: list[dict[str, Any]], new: list[dict[str, Any]]) -> list[tuple[str, dict[str, Any]]]:
    """Events for the difference between two lists of records."""
    before = {w["key"]: w for w in old}
    after = {w["key"]: w for w in new}
    events: list[tuple[str, dict[str, Any]]] = []
    for key, record in after.items():
        if key not in before:
            events.append((EVENT_ISSUED, record))
        elif any(before[key].get(f) != record.get(f) for f in _WATCHED):
            events.append((EVENT_UPDATED, record))
    events.extend((EVENT_ENDED, record) for key, record in before.items() if key not in after)
    return events
