"""Setup and options screens.

Setup:   step "user"  pick a state
         step "areas" pick districts, coastal waters, extra area codes,
                      warning types, and whether statewide/other warnings count
Options: the same "areas" form, for the entry's state (Configure button).
The entry's title is the chosen areas' names (or the state when none).
"""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    BooleanSelector,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)

from . import areas
from .const import (
    CONF_COASTS,
    CONF_DISTRICTS,
    CONF_EXTRA_AREAS,
    CONF_OTHER_TYPES,
    CONF_STATE,
    CONF_STATEWIDE,
    CONF_TYPES,
    DEFAULT_OPTIONS,
    DOMAIN,
    STATES,
    WARNING_TYPES,
)


def _pick(options: dict[str, str], multiple: bool = True) -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=[SelectOptionDict(value=k, label=v) for k, v in options.items()],
            multiple=multiple,
            mode=SelectSelectorMode.DROPDOWN,
        )
    )


def _areas_schema(state: str, current: dict[str, Any]) -> vol.Schema:
    """The areas form, filled with the current choices."""
    values = {**DEFAULT_OPTIONS, **current}
    return vol.Schema(
        {
            vol.Optional(CONF_DISTRICTS, default=values[CONF_DISTRICTS]): _pick(areas.districts(state)),
            vol.Optional(CONF_COASTS, default=values[CONF_COASTS]): _pick(areas.coasts(state)),
            vol.Optional(CONF_EXTRA_AREAS, default=values[CONF_EXTRA_AREAS]): TextSelector(),
            vol.Optional(CONF_TYPES, default=values[CONF_TYPES]): _pick(WARNING_TYPES),
            vol.Optional(CONF_OTHER_TYPES, default=values[CONF_OTHER_TYPES]): BooleanSelector(),
            vol.Optional(CONF_STATEWIDE, default=values[CONF_STATEWIDE]): BooleanSelector(),
        }
    )


def _title(state: str, options: dict[str, Any]) -> str:
    names = [areas.name(c).split(":")[0] for c in [*options.get(CONF_DISTRICTS, []), *options.get(CONF_COASTS, [])]]
    return ", ".join(names) if names else STATES[state]["name"]


class BomWarningsConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add a watched set of areas."""

    VERSION = 1

    def __init__(self) -> None:
        self._state = ""

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Pick the state."""
        if user_input is not None:
            self._state = user_input[CONF_STATE]
            return await self.async_step_areas()
        schema = vol.Schema({vol.Required(CONF_STATE): _pick({k: v["name"] for k, v in STATES.items()}, multiple=False)})
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_areas(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Pick areas and warning types."""
        await self.hass.async_add_executor_job(areas.districts, self._state)
        if user_input is not None:
            return self.async_create_entry(
                title=_title(self._state, user_input), data={CONF_STATE: self._state}, options=user_input
            )
        return self.async_show_form(step_id="areas", data_schema=_areas_schema(self._state, {}))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """The Configure button."""
        return BomWarningsOptionsFlow()


class BomWarningsOptionsFlow(OptionsFlow):
    """Change the areas and warning types of an entry."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """The same areas form, for the entry's state."""
        state = self.config_entry.data[CONF_STATE]
        await self.hass.async_add_executor_job(areas.districts, state)
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        return self.async_show_form(step_id="init", data_schema=_areas_schema(state, dict(self.config_entry.options)))
