"""GUI configuration for a locally connected Netwave camera."""
import ipaddress
import re
import secrets
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT, CONF_USERNAME, CONF_PASSWORD, CONF_NAME
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType
from .api import Netwave, NetwaveError
from .const import DOMAIN, CONF_WEBHOOK_ID

class LegacyCameraConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                host = str(ipaddress.IPv4Address(user_input[CONF_HOST]))
                if not ipaddress.ip_address(host).is_private or ipaddress.ip_address(host).is_loopback:
                    raise ValueError
            except ValueError:
                errors[CONF_HOST] = "invalid_host"
            webhook_id = user_input[CONF_WEBHOOK_ID]
            if not re.fullmatch(r"[a-zA-Z0-9_-]{20,128}", webhook_id):
                errors[CONF_WEBHOOK_ID] = "invalid_webhook"
            if any(e.data.get(CONF_WEBHOOK_ID) == webhook_id for e in self._async_current_entries()):
                errors[CONF_WEBHOOK_ID] = "invalid_webhook"
            if not errors:
                api = Netwave(async_get_clientsession(self.hass), host, user_input[CONF_PORT], user_input[CONF_USERNAME], user_input.get(CONF_PASSWORD, ""))
                try:
                    status = await api.status()
                    await api.picture()
                except NetwaveError:
                    errors["base"] = "cannot_connect"
                else:
                    await self.async_set_unique_id(status["id"].upper())
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(title=user_input[CONF_NAME], data={**user_input, CONF_HOST: host})
        values = user_input or {}
        schema = vol.Schema({
            vol.Required(CONF_NAME, default=values.get(CONF_NAME, "Legacy Camera")): str,
            vol.Required(CONF_HOST, default=values.get(CONF_HOST, "")): str,
            vol.Required(CONF_PORT, default=values.get(CONF_PORT, 80)): vol.All(vol.Coerce(int), vol.Range(min=1, max=65535)),
            vol.Required(CONF_USERNAME, default=values.get(CONF_USERNAME, "admin")): str,
            vol.Optional(CONF_PASSWORD, default=""): TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD)),
            vol.Required(CONF_WEBHOOK_ID, default=values.get(CONF_WEBHOOK_ID, secrets.token_urlsafe(24))): str,
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
