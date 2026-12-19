"""Firmware diagnostics."""
from homeassistant.components.sensor import SensorEntity
from homeassistant.const import EntityCategory
from .entity import LegacyEntity

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Diagnostic(entry.runtime_data, "sys_ver", "Firmware"), Diagnostic(entry.runtime_data, "app_ver", "Web UI")])

class Diagnostic(LegacyEntity, SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    def __init__(self, coordinator, key, name):
        super().__init__(coordinator, key, name)
        self.key = key

    @property
    def native_value(self):
        return self.coordinator.data["status"].get(self.key)
