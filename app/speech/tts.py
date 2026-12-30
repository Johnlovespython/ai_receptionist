import asyncio
import logging
from functools import lru_cache

import edge_tts
from openai import AsyncOpenAI

from app.config import settings

logger = logging.getLogger(__name__)

BACKUP_AFTER = 1.5
FIRST_AUDIO_TIMEOUT = 6
TOTAL_TIMEOUT = 15


@lru_cache(maxsize=1)
def _get_openai() -> AsyncOpenAI:
    return AsyncOpenAI(api_key=settings.openai_api_key, timeout=20, max_retries=1)


async def _edge(text: str, language: str) -> bytes:
    voice = getattr(settings, f"tts_voice_{language}")
    audio = bytearray()
    loop = asyncio.get_running_loop()
    async with asyncio.timeout(FIRST_AUDIO_TIMEOUT) as timeout:
        async for part in edge_tts.Communicate(text, voice).stream():
            if part["type"] == "audio":
                if not audio:
                    timeout.reschedule(loop.time() + TOTAL_TIMEOUT)
                audio += part["data"]
    if not audio:
        raise RuntimeError("No audio received")
    return bytes(audio)


async def _openai(text: str) -> bytes:
    response = await _get_openai().audio.speech.create(
        model=settings.openai_tts_model,
        voice=settings.openai_tts_voice,
        input=text,
        response_format="mp3",
    )
    return response.content


class Voice:
    def __init__(self, language: str):
        self.language = language
        self.use_backup = False

    async def synthesize(self, text: str) -> bytes:
        if not any(char.isalnum() for char in text):
            return b""
        if self.use_backup:
            return await _openai(text)
        edge = asyncio.create_task(_edge(text, self.language))
        tasks = {edge}
        try:
            await asyncio.wait(tasks, timeout=BACKUP_AFTER)
            if edge.done() and edge.exception() is None:
                return edge.result()
            backup = asyncio.create_task(_openai(text))
            tasks.add(backup)
            pending = {task for task in tasks if not task.done()}
            while pending:
                done, pending = await asyncio.wait(
                    pending, return_when=asyncio.FIRST_COMPLETED
                )
                for task in done:
                    if task.exception() is None:
                        if task is backup:
                            self.use_backup = True
                            logger.warning("Edge voice was slow or failed, using OpenAI")
                        return task.result()
            raise RuntimeError("No voice service is available") from backup.exception()
        finally:
            for task in tasks:
                task.cancel()
