"""BoM warnings: Bureau of Meteorology warnings for chosen districts and coastal waters.

Each config entry watches one state's warnings, keeps those that cover the
areas and warning types the user picked, and publishes them as a sensor,
a binary sensor and an event entity on one service device.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from . import areas
from .coordinator import WarningsCoordinator

PLATFORMS = [Platform.BINARY_SENSOR, Platform.EVENT, Platform.SENSOR]

type WarningsConfigEntry = ConfigEntry[WarningsCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: WarningsConfigEntry) -> bool:
    """Set up one watched set of areas."""
    # Read the area catalogue off the event loop before anything needs it.
    await hass.async_add_executor_job(areas.districts, "")
    coordinator = WarningsCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: WarningsConfigEntry) -> bool:
    """Unload one watched set of areas."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _async_options_updated(hass: HomeAssistant, entry: WarningsConfigEntry) -> None:
    """Start again with the new areas and types."""
    await hass.config_entries.async_reload(entry.entry_id)
