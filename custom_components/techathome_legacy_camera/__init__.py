"""Tech@Home Legacy Camera."""
from aiohttp import web
from homeassistant.components import webhook
from homeassistant.const import CONF_HOST, CONF_PORT, CONF_USERNAME, CONF_PASSWORD
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from .api import Netwave
from .const import DOMAIN, PLATFORMS, CONF_WEBHOOK_ID
from .coordinator import LegacyCoordinator

async def async_setup_entry(hass, entry):
    api = Netwave(async_get_clientsession(hass), entry.data[CONF_HOST], entry.data[CONF_PORT], entry.data[CONF_USERNAME], entry.data.get(CONF_PASSWORD, ""))
    coordinator = LegacyCoordinator(hass, api, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    async def handle_motion(hass, webhook_id, request):
        coordinator.motion_event()
        return web.Response(text="OK")

    webhook.async_register(hass, DOMAIN, entry.title, entry.data[CONF_WEBHOOK_ID], handle_motion, local_only=True, allowed_methods=["GET", "POST"])
    try:
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    except Exception:
        webhook.async_unregister(hass, entry.data[CONF_WEBHOOK_ID])
        raise
    return True

async def async_unload_entry(hass, entry):
    if await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        webhook.async_unregister(hass, entry.data[CONF_WEBHOOK_ID])
        return True
    return False
