import asyncio
import sys

from mthk.client import Client

async def main(subscription_id: str) -> None:

    async with Client(
        "./demo/certificate.crt", 
        "./demo/certificate.key", 
        "./demo/chain.pem") as client:

        async with client.stream(subscription_id) as stream:

            if stream is None:
                print("No Response")
            else:
                async for chunk in stream:
                    sys.stdout.buffer.write(chunk)
                    sys.stdout.buffer.flush()


if __name__ == '__main__':
    asyncio.run(main(sys.argv[1]))