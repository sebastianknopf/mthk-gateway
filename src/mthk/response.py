import httpx

from collections.abc import AsyncIterator

class ResponseStream:

    def __init__(self, response: httpx.Response) -> None:
        self._response = response

    def __aiter__(self) -> AsyncIterator[bytes]:
        return self._response.aiter_bytes()

    async def close(self):
        await self._response.aclose()