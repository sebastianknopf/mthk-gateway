import zlib

from collections.abc import AsyncIterator
from typing import Awaitable, Callable


class RequestStream:

    def __init__(self, receive: Callable[[], Awaitable[dict]]) -> None:
        self._receive = receive

    async def __aiter__(self) -> AsyncIterator[bytes]:
        while True:
            message = await self._receive()

            if message["type"] != "http.request":
                break

            body: any = message.get("body", b"")

            if body:
                yield body

            if not message.get("more_body", False):
                break

class GzipRequestStream(RequestStream):

    async def __aiter__(self) -> AsyncIterator[bytes]:
        decompressor = zlib.decompressobj(16 + zlib.MAX_WBITS)

        async for chunk in super().__aiter__():
            data = decompressor.decompress(chunk)

            if data:
                yield data

        tail = decompressor.flush()

        if tail:
            yield tail