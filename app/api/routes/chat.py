import json
import logging
from collections.abc import AsyncIterator

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from app.schemas.chat import ChatRequest
from app.services.conversation import stream_reply
from app.services.limits import limiter
from app.services.trace import TurnTrace

logger = logging.getLogger(__name__)
router = APIRouter()


def _event(kind: str, **data) -> str:
    return f"data: {json.dumps({'type': kind, **data}, ensure_ascii=False)}\n\n"


@router.post("/chat")
async def chat(request: ChatRequest, http: Request) -> StreamingResponse:
    if not limiter.allow(http.client.host if http.client else "unknown"):
        raise HTTPException(status_code=429, detail="Too many messages. Try again later")
    trace = TurnTrace("text", request.language)

    async def events() -> AsyncIterator[str]:
        try:
            stream = stream_reply(
                request.message, str(request.thread_id), request.language, "text", trace
            )
            async for token in stream:
                yield _event("token", text=token)
            yield _event("trace", **trace.finish())
            yield _event("done")
        except Exception:
            logger.exception("Chat turn failed")
            trace.finish(ok=False)
            yield _event("error")

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
