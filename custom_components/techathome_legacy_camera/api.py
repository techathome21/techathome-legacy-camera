"""Local HTTP client."""
import aiohttp
from yarl import URL
from .const import TIMEOUT
from .protocol import parse_picture, parse_status

class NetwaveError(Exception):
    """CGI request failed."""

class Netwave:
    def __init__(self, session, host, port, username, password):
        self.session = session
        self.base = URL.build(scheme="http", host=host, port=port)
        self._auth = {"user": username, "pwd": password}

    def url(self, path, **params):
        return self.base.with_path("/" + path).with_query({**self._auth, **params})

    async def read(self, path, **params):
        try:
            async with self.session.get(self.url(path, **params), timeout=aiohttp.ClientTimeout(total=TIMEOUT), allow_redirects=False) as response:
                if response.status != 200:
                    raise NetwaveError(f"HTTP {response.status}")
                body = bytearray()
                async for chunk in response.content.iter_chunked(4096):
                    body.extend(chunk)
                    if len(body) > 65536:
                        raise NetwaveError("Unexpected CGI response size")
                return bytes(body)
        except (aiohttp.ClientError, TimeoutError):
            raise NetwaveError("Camera communication failed") from None

    async def text(self, path, **params):
        body = await self.read(path, **params)
        if len(body) > 65536:
            raise NetwaveError("Unexpected CGI response size")
        return body.decode("latin-1")

    async def status(self):
        try:
            return parse_status(await self.text("get_status.cgi"))
        except ValueError:
            raise NetwaveError("Invalid status response") from None

    async def picture(self):
        try:
            return parse_picture(await self.text("get_camera_params.cgi"))
        except ValueError:
            raise NetwaveError("Invalid picture response") from None

    async def command(self, path, **params):
        if (await self.text(path, **params)).strip().lower() not in ("ok", "ok."):
            raise NetwaveError("Camera rejected command")
