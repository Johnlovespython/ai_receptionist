import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import chat, ingest, voice
from app.config import BASE_DIR, settings
from app.database import load_demo_data
from app.graph.builder import get_graph
from app.rag.embeddings import get_embeddings
from app.rag.ingestion import ingest as build_index
from app.rag.vectorstore import is_empty
from app.services.trace import metrics
from app.speech import stt

STATIC_DIR = BASE_DIR / "app" / "static"


logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s %(message)s")
logging.getLogger("receptionist").setLevel(logging.INFO)


def _prepare() -> None:
    if settings.load_demo_data:
        load_demo_data()
    get_embeddings().embed_query("გამარჯობა")
    if is_empty():
        build_index()
    get_graph()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    await asyncio.to_thread(_prepare)
    app.state.warm_up = asyncio.create_task(asyncio.to_thread(stt.warm_up))
    yield


app = FastAPI(title="AI Receptionist", lifespan=lifespan)
app.include_router(chat.router, prefix="/api", tags=["chat"])
app.include_router(voice.router, prefix="/api", tags=["voice"])
app.include_router(ingest.router, prefix="/api", tags=["admin"])
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/api/health")
async def health() -> dict:
    return {"status": "ok", "speech_ready": stt.ready_languages()}


@app.get("/api/metrics")
async def turn_metrics() -> dict:
    return metrics()


@app.get("/", include_in_schema=False)
async def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")
