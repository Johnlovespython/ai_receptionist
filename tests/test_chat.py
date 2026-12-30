import json
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app.main import app
from app.schemas.chat import Utterance

client = TestClient(app)


async def fake_reply(message, thread_id, language, mode, trace):
    for token in ["Hello ", "from the ", "clinic. ", "How can I help?"]:
        yield token


def test_chat_streams_tokens(monkeypatch):
    monkeypatch.setattr("app.api.routes.chat.stream_reply", fake_reply)
    response = client.post("/api/chat", json={"message": "Hi", "thread_id": str(uuid4())})
    events = [json.loads(line[6:]) for line in response.text.split("\n\n") if line]
    assert "".join(e.get("text", "") for e in events) == "Hello from the clinic. How can I help?"
    assert events[-1] == {"type": "done"}


def test_chat_rejects_empty_message():
    response = client.post("/api/chat", json={"message": "", "thread_id": str(uuid4())})
    assert response.status_code == 422


def test_ingest_requires_token():
    assert client.post("/api/ingest").status_code == 403


def test_voice_rejects_foreign_origin():
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/api/voice", headers={"origin": "https://evil.example"}):
            pass


def test_voice_turn_streams_text_audio_and_english(monkeypatch):
    async def fake_translation(sentence, language):
        yield f"<{sentence}>"

    async def fake_speech(voice, text):
        return text.encode()

    module = "app.services.voice_turn"
    monkeypatch.setattr(f"{module}.transcribe", lambda *args: "გამარჯობა")
    monkeypatch.setattr(f"{module}.stream_reply", fake_reply)
    monkeypatch.setattr(f"{module}.stream_translation", fake_translation)
    monkeypatch.setattr(f"{module}.Voice.synthesize", fake_speech)
    header = Utterance(
        type="utterance", thread_id=uuid4(), language="ka", sample_rate=48000, turn=7
    )
    events, audio = [], []
    with client.websocket_connect("/api/voice") as socket:
        socket.send_text(header.model_dump_json())
        socket.send_bytes(b"\0\0")
        while not events or events[-1]["type"] != "done":
            message = socket.receive()
            if message.get("bytes"):
                audio.append(message["bytes"])
            else:
                events.append(json.loads(message["text"]))
    assert events[0]["type"] == "transcript"
    assert all(int.from_bytes(part[:4], "little") == 7 for part in audio)
    assert [part[4:].decode() for part in audio] == ["Hello from the", "clinic.", "How can I help?"]
    english = "".join(e["text"] for e in events if e["type"] == "translation")
    assert english == "<Hello from the clinic.> <How can I help?> "
