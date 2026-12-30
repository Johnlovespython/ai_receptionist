import asyncio
from types import SimpleNamespace

from app.speech import stt, tts
from app.speech.chunker import TextChunker
from app.speech.stt import transcribe


def split(chunker, text):
    chunks = [chunk for char in text for chunk in chunker.push(char)]
    return chunks + chunker.flush()


def test_first_words_are_released_early():
    chunks = split(TextChunker(first_words=3), "One two three four five. Six seven.")
    assert chunks == ["One two three", "four five.", "Six seven."]


def test_numbers_and_times_stay_together():
    text = "Price 50.00 at 09:30. Done."
    assert split(TextChunker(clause_length=5), text) == ["Price 50.00 at 09:30.", "Done."]


def test_long_text_is_split_without_losing_words():
    text = "word " * 100
    chunks = split(TextChunker(max_length=60), text)
    assert " ".join(chunks) == text.strip()
    assert max(map(len, chunks)) <= 60


def test_silence_is_not_transcribed():
    assert transcribe(b"\0\0" * 48000, 48000, "en") == ""


async def backup(text):
    return b"backup"


def test_openai_voice_takes_over_when_edge_fails(monkeypatch):
    async def broken(text, language):
        raise RuntimeError("closed")

    monkeypatch.setattr(tts, "_edge", broken)
    monkeypatch.setattr(tts, "_openai", backup)
    voice = tts.Voice("en")
    assert asyncio.run(voice.synthesize("Hello")) == b"backup"
    assert voice.use_backup


def test_openai_voice_takes_over_when_edge_is_slow(monkeypatch):
    async def slow(text, language):
        await asyncio.sleep(30)

    monkeypatch.setattr(tts, "BACKUP_AFTER", 0.01)
    monkeypatch.setattr(tts, "_edge", slow)
    monkeypatch.setattr(tts, "_openai", backup)
    assert asyncio.run(tts.Voice("en").synthesize("Hello")) == b"backup"


def test_edge_voice_is_used_when_healthy(monkeypatch):
    async def healthy(text, language):
        return b"edge"

    monkeypatch.setattr(tts, "_edge", healthy)
    voice = tts.Voice("en")
    assert asyncio.run(voice.synthesize("Hello")) == b"edge"
    assert not voice.use_backup


def test_lite_mode_sends_speech_to_openai(monkeypatch):
    calls = []

    def create(**request):
        calls.append(request)
        return SimpleNamespace(text=" Hello ")

    client = SimpleNamespace(audio=SimpleNamespace(transcriptions=SimpleNamespace(create=create)))
    monkeypatch.setattr(stt.settings, "lite_mode", True)
    monkeypatch.setattr(stt, "_get_openai", lambda: client)
    assert transcribe(b"\x00\x20" * 48000, 48000, "ka") == "Hello"
    assert calls[0]["language"] == "ka"
    assert calls[0]["file"][1][:4] == b"RIFF"
