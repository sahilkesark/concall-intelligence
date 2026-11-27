
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from backend.database import init_db, get_summaries

app = FastAPI(title="Concall Intelligence")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"]
)

init_db()


@app.get("/")
def home():
    return {"message": "API is running"}


@app.get("/summaries")
def summaries():
    return get_summaries()


@app.get("/stats")
def stats():
    items = get_summaries()

    return {
        "total_summaries": len(items),
        "total_companies": len({
            item["company"] for item in items
            if item["company"]
        })
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    previous = None

    try:
        while True:
            items = await asyncio.to_thread(get_summaries)

            if items != previous:
                await websocket.send_json(items)
                previous = items

            await asyncio.sleep(2)

    except WebSocketDisconnect:
        print("Client disconnected")
