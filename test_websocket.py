
import asyncio
import websockets
import json


async def test():
    async with websockets.connect(
        "ws://127.0.0.1:8000/ws",
        open_timeout=30,
        proxy=None
    ) as websocket:
        print("WebSocket connected")

        response = await websocket.recv()
        data = json.loads(response)

        print("Total summaries:", len(data))
        print("WebSocket working successfully")


asyncio.run(test())
