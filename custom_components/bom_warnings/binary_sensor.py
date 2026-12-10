"""Active binary sensor: on while at least one warning counts (device class safety)."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import WarningsConfigEntry
from .entity import WarningsEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: WarningsConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the active sensor."""
    async_add_entities([WarningsActive(entry.runtime_data, "active")])


class WarningsActive(WarningsEntity, BinarySensorEntity):
    """On when the warnings sensor's count is above zero."""

    _attr_device_class = BinarySensorDeviceClass.SAFETY

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.data.warnings)
