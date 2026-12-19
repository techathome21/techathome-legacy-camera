"""Local snapshot and MJPEG stream."""
import asyncio
import aiohttp
from aiohttp import web
from homeassistant.components.camera import Camera
from homeassistant.exceptions import HomeAssistantError
from .entity import LegacyEntity

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([LegacyCamera(entry.runtime_data)])

class LegacyCamera(LegacyEntity, Camera):
    def __init__(self, coordinator):
        Camera.__init__(self)
        LegacyEntity.__init__(self, coordinator, "camera", None)

    async def async_camera_image(self, width=None, height=None):
        api = self.coordinator.api
        try:
            async with api.session.get(api.url("snapshot.cgi"), timeout=aiohttp.ClientTimeout(total=5), allow_redirects=False) as response:
                if response.status != 200:
                    raise HomeAssistantError("Snapshot unavailable")
                body = await response.read()
                if not body.startswith(b"\xff\xd8"):
                    raise HomeAssistantError("Invalid JPEG")
                return body
        except (aiohttp.ClientError, TimeoutError):
            raise HomeAssistantError("Snapshot unavailable") from None

    async def handle_async_mjpeg_stream(self, request):
        api = self.coordinator.api
        try:
            async with api.session.get(api.url("videostream.cgi"), allow_redirects=False, timeout=aiohttp.ClientTimeout(total=None, connect=5, sock_read=10)) as upstream:
                content_type = upstream.headers.get("Content-Type", "")
                if upstream.status != 200 or "multipart/" not in content_type.lower():
                    raise HomeAssistantError("MJPEG unavailable")
                response = web.StreamResponse(headers={"Content-Type": content_type, "Cache-Control":"no-store"})
                await response.prepare(request)
                try:
                    async for chunk in upstream.content.iter_chunked(16384):
                        if not self.hass.is_running:
                            break
                        async with asyncio.timeout(10):
                            await response.write(chunk)
                except (ConnectionError, aiohttp.ClientError, TimeoutError):
                    pass
                return response
        except (aiohttp.ClientError, TimeoutError):
            raise HomeAssistantError("MJPEG unavailable") from None
