"""A loaded entry: the warnings sensor, the active sensor and the event entity."""

from __future__ import annotations

from pytest_homeassistant_custom_component.common import MockConfigEntry

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from custom_components.bom_warnings.const import DEFAULT_OPTIONS, DOMAIN

from .conftest import STATE


async def test_entities(hass: HomeAssistant, bom) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Sydney Metropolitan",
        data={"state": STATE},
        options={**DEFAULT_OPTIONS, "districts": ["NSW_PW005"], "coasts": ["NSW_MW009"]},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    reg = er.async_get(hass)
    ours = {e.domain: e.entity_id for e in reg.entities.values() if e.platform == DOMAIN}
    assert set(ours) == {"sensor", "binary_sensor", "event"}

    sensor = hass.states.get(ours["sensor"])
    assert sensor.state == "2"
    assert [w["product_id"] for w in sensor.attributes["warnings"]] == ["IDN21033", "IDN20100"]
    assert sensor.attributes["headline"].startswith("Severe thunderstorms likely")
    assert hass.states.get(ours["binary_sensor"]).state == "on"
    # Nothing is announced on the first refresh.
    assert hass.states.get(ours["event"]).state == "unknown"

    assert await hass.config_entries.async_unload(entry.entry_id)
