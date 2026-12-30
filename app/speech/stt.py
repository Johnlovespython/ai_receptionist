import io
import logging
import wave
from functools import lru_cache
from threading import Lock

import numpy as np
from openai import OpenAI

from app.config import settings

logger = logging.getLogger(__name__)

MIN_SECONDS = 0.3
MAX_SECONDS = 60
MIN_PEAK = 0.01

_lock = Lock()
_ready: set[str] = set()


@lru_cache(maxsize=2)
def _load(name: str, quantization: str | None):
    import onnx_asr

    return onnx_asr.load_model(
        name, quantization=quantization, providers=["CPUExecutionProvider"]
    )


def _get_model(language: str):
    if language == "ka":
        model = _load(settings.stt_model_ka, None)
        _ready.add("ka")
    else:
        model = _load(settings.stt_model_multilingual, "int8")
        _ready.update(("en", "ru"))
    return model


@lru_cache(maxsize=1)
def _get_openai() -> OpenAI:
    return OpenAI(api_key=settings.openai_api_key, timeout=20, max_retries=1)


def _transcribe_remotely(samples: np.ndarray, sample_rate: int, language: str) -> str:
    audio = io.BytesIO()
    with wave.open(audio, "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(sample_rate)
        file.writeframes((samples * 32767).astype("<i2").tobytes())
    return _get_openai().audio.transcriptions.create(
        model=settings.openai_stt_model,
        file=("speech.wav", audio.getvalue()),
        language=language,
    ).text.strip()


def ready_languages() -> list[str]:
    if settings.lite_mode:
        return ["en", "ka", "ru"]
    return sorted(_ready)


def warm_up() -> None:
    if settings.lite_mode:
        return
    for language in ("ka", "en"):
        try:
            with _lock:
                _get_model(language)
        except Exception:
            logger.exception("Could not load the %s speech model", language)


def transcribe(pcm: bytes, sample_rate: int, language: str) -> str:
    samples = np.frombuffer(pcm[: len(pcm) - len(pcm) % 2], dtype="<i2")
    samples = samples[: MAX_SECONDS * sample_rate].astype(np.float32) / 32768
    if len(samples) < MIN_SECONDS * sample_rate or np.abs(samples).max() < MIN_PEAK:
        return ""
    if settings.lite_mode:
        return _transcribe_remotely(samples, sample_rate, language)
    with _lock:
        return _get_model(language).recognize(samples, sample_rate=sample_rate).strip()
