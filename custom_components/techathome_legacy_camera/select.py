"""Validated image setting selections."""
from homeassistant.components.select import SelectEntity
from .entity import LegacyEntity

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([PictureSelect(entry.runtime_data, "resolution", "Resolução", 0, {"640 × 480":32, "320 × 240":8}), PictureSelect(entry.runtime_data, "flip", "Orientação", 5, {"Normal":0, "Inversão vertical":1})])

class PictureSelect(LegacyEntity, SelectEntity):
    def __init__(self, coordinator, key, name, param, choices):
        super().__init__(coordinator, key, name)
        self.key, self.param, self.choices = key, param, choices
        self._attr_options = list(choices)

    @property
    def current_option(self):
        value = self.coordinator.data["picture"].get(self.key)
        return next((name for name, code in self.choices.items() if code == value), None)

    async def async_select_option(self, option):
        await self.coordinator.set_picture(self.param, self.choices[option])
