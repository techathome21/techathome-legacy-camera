"""Motion sensor."""
from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from .entity import LegacyEntity

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Motion(entry.runtime_data)])

class Motion(LegacyEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.MOTION

    def __init__(self, coordinator):
        super().__init__(coordinator, "motion", "Movimento")

    @property
    def is_on(self):
        return self.coordinator.data["status"]["alarm_status"] == 1
