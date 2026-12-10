"""Warnings sensor: how many warnings count right now, with their records.

State:       number of kept warnings.
Attributes:  warnings   list of records (see shape.py for the keys)
             headline   the records' headlines (or titles, in title-only
                        records) joined with " • ", "" when none; a ready
                        line for a text-only card or a ticker.
             problems   what the last refresh could not read (empty when fine)
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import WarningsConfigEntry
from .entity import WarningsEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: WarningsConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the warnings sensor."""
    async_add_entities([WarningsSensor(entry.runtime_data, "warnings")])


class WarningsSensor(WarningsEntity, SensorEntity):
    """Count of kept warnings."""

    # The full list can be long; the recorder keeps only the count and headline.
    _unrecorded_attributes = frozenset({"warnings", "problems"})

    @property
    def native_value(self) -> int:
        return len(self.coordinator.data.warnings)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        warnings = self.coordinator.data.warnings
        return {
            "warnings": warnings,
            "headline": " • ".join(w["headline"] or w["title"] for w in warnings),
            "problems": self.coordinator.data.problems,
        }
