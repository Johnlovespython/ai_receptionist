import asyncio
import logging
from collections.abc import Awaitable, Callable

from app.schemas.chat import Utterance
from app.services.conversation import stream_reply, stream_translation
from app.services.trace import TurnTrace
from app.speech.chunker import TextChunker
from app.speech.stt import transcribe
from app.speech.tts import Voice

logger = logging.getLogger(__name__)

Send = Callable[[dict | bytes], Awaitable[None]]


class VoiceTurn:
    def __init__(self, utterance: Utterance, send: Send):
        self.utterance = utterance
        self.cancelled = False
        self._send = send
        self._trace = TurnTrace("voice", utterance.language)
        self._voice = Voice(utterance.language)
        self._synthesis_slots = asyncio.Semaphore(3)

    async def _emit(self, kind: str, **data) -> None:
        if not self.cancelled:
            await self._send({"type": kind, "turn": self.utterance.turn, **data})

    async def run(self, pcm: bytes) -> None:
        try:
            transcript = await asyncio.to_thread(
                transcribe, pcm, self.utterance.sample_rate, self.utterance.language
            )
            if self.cancelled:
                return
            self._trace.step("transcribe")
            self._trace.mark("transcribed")
            await self._emit("transcript", text=transcript)
            if transcript:
                await self._respond(transcript)
                if not self.cancelled:
                    await self._emit("trace", **self._trace.finish())
            await self._emit("done")
        except Exception:
            logger.exception("Voice turn failed")
            self._trace.finish(ok=False)
            await self._emit("error")

    async def _respond(self, transcript: str) -> None:
        language = self.utterance.language
        audio_queue: asyncio.Queue = asyncio.Queue()
        sentence_queue: asyncio.Queue = asyncio.Queue()
        speech_chunks = TextChunker(first_words=3, clause_length=50, max_length=180)
        sentences = TextChunker()

        async def enqueue(speech: list[str], complete: list[str]) -> None:
            if self.cancelled:
                return
            for text in speech:
                audio_queue.put_nowait(asyncio.create_task(self._synthesize(text)))
            if language != "en":
                for sentence in complete:
                    sentence_queue.put_nowait(sentence)

        async with asyncio.TaskGroup() as group:
            group.create_task(self._speak(audio_queue))
            group.create_task(self._translate(sentence_queue))
            try:
                stream = stream_reply(
                    transcript, str(self.utterance.thread_id), language, "voice", self._trace
                )
                async for token in stream:
                    await self._emit("token", text=token)
                    await enqueue(speech_chunks.push(token), sentences.push(token))
                await enqueue(speech_chunks.flush(), sentences.flush())
            finally:
                audio_queue.put_nowait(None)
                sentence_queue.put_nowait(None)

    async def _synthesize(self, text: str) -> bytes:
        async with self._synthesis_slots:
            if self.cancelled:
                return b""
            try:
                return await self._voice.synthesize(text)
            except Exception:
                logger.exception("Speech synthesis failed")
                return b""

    async def _speak(self, queue: asyncio.Queue) -> None:
        while (task := await queue.get()) is not None:
            audio = await task
            if audio and not self.cancelled:
                self._trace.mark("first_audio")
                await self._send(self.utterance.turn.to_bytes(4, "little") + audio)

    async def _translate(self, queue: asyncio.Queue) -> None:
        while (sentence := await queue.get()) is not None:
            if self.cancelled:
                continue
            try:
                async for token in stream_translation(sentence, self.utterance.language):
                    await self._emit("translation", text=token)
                await self._emit("translation", text=" ")
            except Exception:
                if self.cancelled:
                    continue
                logger.exception("Translation failed")
