"""Adaptive polling and webhook state."""
import asyncio
from datetime import timedelta
import logging
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.exceptions import HomeAssistantError
from .api import NetwaveError
from .const import IDLE_SECONDS, ACTIVE_SECONDS

_LOGGER = logging.getLogger(__name__)

class LegacyCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, api, entry):
        super().__init__(hass, _LOGGER, name=entry.title, update_interval=timedelta(seconds=IDLE_SECONDS), config_entry=entry)
        self.api = api
        self.entry = entry
        self.lock = asyncio.Lock()
        self.generation = 0

    async def _async_update_data(self):
        generation = self.generation
        async with self.lock:
            try:
                status = await self.api.status()
                if status["id"].upper() != self.entry.unique_id:
                    raise NetwaveError("Unexpected camera identity")
                picture = await self.api.picture() if not self.data or status["alarm_status"] == 0 else self.data["picture"]
            except NetwaveError as err:
                self.update_interval = timedelta(seconds=IDLE_SECONDS)
                raise UpdateFailed(str(err)) from None
        if generation != self.generation:
            status["alarm_status"] = 1
        self.update_interval = timedelta(seconds=ACTIVE_SECONDS if status["alarm_status"] == 1 else IDLE_SECONDS)
        return {"status": status, "picture": picture}

    def motion_event(self):
        self.generation += 1
        self.update_interval = timedelta(seconds=ACTIVE_SECONDS)
        if self.data:
            self.async_set_updated_data({**self.data, "status": {**self.data["status"], "alarm_status": 1}})

    async def send(self, path, **params):
        async with self.lock:
            try:
                await self.api.command(path, **params)
            except NetwaveError as err:
                raise HomeAssistantError(str(err)) from None

    async def set_picture(self, param, value):
        await self.send("camera_control.cgi", param=param, value=value)
        async with self.lock:
            try:
                picture = await self.api.picture()
            except NetwaveError as err:
                raise HomeAssistantError(str(err)) from None
        self.async_set_updated_data({**self.data, "picture": picture})
