"""Shared base for this integration's entities: one service device per entry."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import BASE_URL, DOMAIN
from .coordinator import WarningsCoordinator


class WarningsEntity(CoordinatorEntity[WarningsCoordinator]):
    """An entity on the entry's "BoM warnings" device."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: WarningsCoordinator, key: str) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=f"BoM warnings {entry.title}",
            manufacturer="Bureau of Meteorology",
            model=coordinator.settings.state,
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=f"{BASE_URL}/{coordinator.settings.state.lower()}/warnings/",
        )
