import logging
from functools import lru_cache
from threading import Lock

import numpy as np
import onnx_asr

from app.config import settings

logger = logging.getLogger(__name__)

MIN_SECONDS = 0.3
MAX_SECONDS = 60
MIN_PEAK = 0.01

_lock = Lock()
_ready: set[str] = set()


@lru_cache(maxsize=2)
def _load(name: str, quantization: str | None):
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


def ready_languages() -> list[str]:
    return sorted(_ready)


def warm_up() -> None:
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
    with _lock:
        return _get_model(language).recognize(samples, sample_rate=sample_rate).strip()
