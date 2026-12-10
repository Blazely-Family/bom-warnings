"""Setup and options screens."""

from __future__ import annotations

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.bom_warnings.const import DOMAIN

from .conftest import STATE


async def test_setup_flow(hass: HomeAssistant, bom) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert result["type"] is FlowResultType.FORM and result["step_id"] == "user"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"state": STATE})
    assert result["step_id"] == "areas"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"districts": ["NSW_PW005"], "coasts": ["NSW_MW009"]}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Sydney Metropolitan, Sydney Enclosed Waters"
    assert result["data"] == {"state": STATE}
    assert result["options"]["districts"] == ["NSW_PW005"]
    await hass.async_block_till_done()


async def test_options_flow(hass: HomeAssistant, bom) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"state": STATE})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"districts": ["NSW_PW005"]})
    await hass.async_block_till_done()
    entry = result["result"]

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["step_id"] == "init"
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"districts": ["NSW_PW006"], "statewide": False})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert entry.options["districts"] == ["NSW_PW006"]
