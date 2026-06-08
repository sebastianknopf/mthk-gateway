import httpx
import ssl

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from mthk.response import ResponseStream
from mthk.version import __version__


class Client:

    def __init__(self, cert_filename: str, key_filename: str, chain_filename: str) -> None:
        self._ssl_context = ssl.create_default_context()
        self._ssl_context.load_cert_chain(
            certfile=cert_filename,
            keyfile=key_filename
        )

        self._ssl_context.load_verify_locations(
            chain_filename
        )

        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self):
        self._client = httpx.AsyncClient(
            base_url="https://mobilithek.info:8443",
            verify=self._ssl_context,
            timeout=None
        )

        return self

    async def __aexit__(self, exc_type, exc, tb):
        if self._client is not None:
            await self._client.aclose()

    @asynccontextmanager
    async def stream(self, subscription_id: str) -> AsyncIterator[ResponseStream | None]:
        
        url: str = f"/mobilithek/api/v1.0/container/subscription?subscriptionID={subscription_id}"
        hdr: dict = {
            "Accept-Encoding": "gzip",
            "User-Agent": "mthk.client {__version__}",
        }

        async with self._client.stream("GET", url, headers=hdr) as response:

            response.raise_for_status()

            if response.status_code == 204:
                yield None
                return

            yield ResponseStream(response)