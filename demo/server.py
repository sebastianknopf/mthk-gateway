import sys

from mthk.server import Server
from mthk.request import RequestStream

server: Server = Server()

@server.resource(sys.argv[1])
async def test_demo(stream: RequestStream) -> None:
    async for chunk in stream:
        sys.stdout.buffer.write(chunk)
        sys.stdout.buffer.flush()

server.run(sys.argv[2], int(sys.argv[3]))