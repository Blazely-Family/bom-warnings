"""Refresh the warnings every 10 minutes by running the pipeline.

Input:  the config entry (state + options).
Output: WarningsData for the entities: the kept warnings, what changed since
        the last refresh (for the event entity) and any problems seen.
The first refresh after start-up reports no changes, so a restart does not
re-announce warnings that were already out.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import logging
from typing import Any

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .changes import changes
from .const import CONF_STATE, DOMAIN, REQUEST_TIMEOUT, SCAN_INTERVAL
from .model import Run
from .pipeline import run_pipeline
from .settings import build_settings
from .step_context import FetchError, StepContext
from .steps.read_feeds import FeedsUnavailable

_LOGGER = logging.getLogger(__name__)

# BoM's web server refuses some default client names; say plainly who we are.
HEADERS = {"User-Agent": "HomeAssistant-bom_warnings (+https://github.com/Blazely-Family/bom-warnings)"}


@dataclass
class WarningsData:
    """One refresh's result."""

    warnings: list[dict[str, Any]]
    events: list[tuple[str, dict[str, Any]]] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)


class WarningsCoordinator(DataUpdateCoordinator[WarningsData]):
    """Runs the pipeline on a schedule and keeps its cache between runs."""

    config_entry: ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass, _LOGGER, config_entry=entry, name=f"{DOMAIN} {entry.title}", update_interval=SCAN_INTERVAL)
        self.settings = build_settings(entry.data[CONF_STATE], entry.options)
        self._session = async_get_clientsession(hass)
        self._cache: dict[str, Any] = {}

    async def _fetch(self, url: str) -> str:
        """GET a URL as text; any failure becomes FetchError."""
        try:
            async with self._session.get(
                url, headers=HEADERS, timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
            ) as resp:
                if resp.status != 200:
                    raise FetchError(f"HTTP {resp.status}")
                return await resp.text()
        except (aiohttp.ClientError, TimeoutError) as err:
            raise FetchError(str(err) or type(err).__name__) from err

    async def _async_update_data(self) -> WarningsData:
        ctx = StepContext(fetch=self._fetch, now=dt_util.utcnow(), cache=self._cache)
        try:
            run = await run_pipeline(Run(settings=self.settings), ctx)
        except FeedsUnavailable as err:
            raise UpdateFailed(f"BoM warning feeds unavailable: {err}") from err
        if run.problems:
            _LOGGER.debug("Refresh problems: %s", run.problems)
        events = changes(self.data.warnings, run.warnings) if self.data is not None else []
        return WarningsData(warnings=run.warnings, events=events, problems=run.problems)
