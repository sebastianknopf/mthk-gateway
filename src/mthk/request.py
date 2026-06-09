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