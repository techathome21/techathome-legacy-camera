"""Read/write image controls."""
from homeassistant.components.number import NumberEntity, NumberMode
from .entity import LegacyEntity

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([PictureNumber(entry.runtime_data, "brightness", "Brilho", 1, 255), PictureNumber(entry.runtime_data, "contrast", "Contraste", 2, 6)])

class PictureNumber(LegacyEntity, NumberEntity):
    _attr_native_min_value = 0
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER
    def __init__(self, coordinator, key, name, param, maximum):
        super().__init__(coordinator, key, name)
        self.key, self.param = key, param
        self._attr_native_max_value = maximum

    @property
    def native_value(self):
        return self.coordinator.data["picture"].get(self.key)

    async def async_set_native_value(self, value):
        await self.coordinator.set_picture(self.param, int(value))
