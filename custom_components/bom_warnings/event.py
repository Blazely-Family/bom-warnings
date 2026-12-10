"""Warning event entity: fires issued / updated / ended for kept warnings.

Event data is the warning's record (see shape.py), so a notification
automation can use e.g. trigger.to_state.attributes.headline.
Nothing fires on the first refresh after start-up.
"""

from __future__ import annotations

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import WarningsConfigEntry
from .const import EVENT_ENDED, EVENT_ISSUED, EVENT_UPDATED
from .entity import WarningsEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: WarningsConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the warning event entity."""
    async_add_entities([WarningEvent(entry.runtime_data, "warning")])


class WarningEvent(WarningsEntity, EventEntity):
    """One event per change the last refresh found."""

    _attr_event_types = [EVENT_ISSUED, EVENT_UPDATED, EVENT_ENDED]

    @callback
    def _handle_coordinator_update(self) -> None:
        for event_type, record in self.coordinator.data.events:
            self._trigger_event(event_type, dict(record))
            self.async_write_ha_state()
        super()._handle_coordinator_update()
