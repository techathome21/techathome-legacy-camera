"""Validated movement and preset commands."""
from homeassistant.components.button import ButtonEntity
from .entity import LegacyEntity

async def async_setup_entry(hass, entry, async_add_entities):
    commands = [(0,"Cima"), (2,"Baixo"), (4,"Esquerda"), (6,"Direita"), (26,"Patrulha vertical"), (27,"Parar patrulha vertical"), (28,"Patrulha horizontal"), (29,"Parar patrulha horizontal"), (30,"Guardar posição 1"), (31,"Ir para posição 1")]
    async_add_entities([Ptz(entry.runtime_data, code, name) for code, name in commands])

class Ptz(LegacyEntity, ButtonEntity):
    def __init__(self, coordinator, code, name):
        super().__init__(coordinator, f"ptz_{code}", name)
        self.code = code
        self._attr_icon = "mdi:camera-control"

    async def async_press(self):
        await self.coordinator.send("decoder_control.cgi", command=self.code, onestep=1)
