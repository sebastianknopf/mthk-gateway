import uvicorn

from typing import Any
from collections.abc import Awaitable, Callable

from mthk.request import RequestStream, GzipRequestStream


Handler = Callable[[RequestStream], Awaitable[None]]

class Server:

    def __init__(self) -> None:
        self._resources: dict[str, Handler] = {}

    def resource(self, name: str):
        if not name.startswith("/"):
            path: str = f"/{name}"
        else:
            path: str = name

        def decorator(func: Handler) -> Handler:
            self._resources[path] = func
            return func

        return decorator

    async def __call__(self, scope: dict[str, Any], receive, send) -> None:
        if scope["type"] != "http":
            return
        
        if scope["method"] != "POST":
            await self._respond(send, 405)
            return

        path: str = scope["path"]
        headers: dict = {
            name.decode().lower(): value.decode()
            for name, value in scope["headers"]
        }

        handler: Handler = self._resources.get(path)

        if handler is None:
            await self._respond(send, 404)
            return
        
        try:
            if headers.get("content-encoding") == "gzip":
                stream: GzipRequestStream = GzipRequestStream(receive)
            else:
                stream: RequestStream = RequestStream(receive)

            await handler(stream)
            await self._respond(send, 200)

        except Exception:
            await self._respond(send, 500)         

    async def _respond(self, send, status_code: int) -> None:
        await send(
            {
                "type": "http.response.start",
                "status": status_code,
                "headers": [],
            }
        )
        await send(
            {
                "type": "http.response.body",
                "body": b"",
            }
        )

    def run(self, host: str = "0.0.0.0", port: int = 8901) -> None:
        uvicorn.run(self, host=host, port=port, access_log=False, log_level="error")