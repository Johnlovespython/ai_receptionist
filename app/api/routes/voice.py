import asyncio
from urllib.parse import urlparse

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import ValidationError

from app.schemas.chat import Utterance
from app.services.limits import limiter
from app.services.voice_turn import VoiceTurn

router = APIRouter()

_tasks: set[asyncio.Task] = set()


@router.websocket("/voice")
async def voice(websocket: WebSocket) -> None:
    origin = websocket.headers.get("origin")
    if origin and urlparse(origin).netloc != websocket.headers.get("host"):
        await websocket.close(code=1008)
        return
    await websocket.accept()
    client = websocket.client.host if websocket.client else "unknown"
    send_lock = asyncio.Lock()
    current: VoiceTurn | None = None
    pending: Utterance | None = None

    async def send(payload: dict | bytes) -> None:
        async with send_lock:
            if isinstance(payload, bytes):
                await websocket.send_bytes(payload)
            else:
                await websocket.send_json(payload)

    try:
        while True:
            message = await websocket.receive()
            if message["type"] == "websocket.disconnect":
                break
            if message.get("text"):
                if current:
                    current.cancelled = True
                if message["text"] != "cancel":
                    pending = Utterance.model_validate_json(message["text"])
            elif message.get("bytes") and pending:
                utterance, pending = pending, None
                if not limiter.allow(client):
                    await send({"type": "error", "turn": utterance.turn, "reason": "rate_limited"})
                    continue
                current = VoiceTurn(utterance, send)
                task = asyncio.create_task(current.run(message["bytes"]))
                _tasks.add(task)
                task.add_done_callback(_tasks.discard)
    except WebSocketDisconnect:
        pass
    except ValidationError:
        await websocket.close(code=1003)
    finally:
        if current:
            current.cancelled = True
