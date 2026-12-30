from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import limits
from app.services.limits import TurnLimiter


@pytest.fixture
def clock(monkeypatch):
    now = [0.0]
    monkeypatch.setattr(limits, "monotonic", lambda: now[0])
    return now


def test_window_is_per_client_and_slides(clock):
    limiter = TurnLimiter(per_minute=2, per_day=100)
    assert [limiter.allow("a") for _ in range(3)] == [True, True, False]
    assert limiter.allow("b")
    clock[0] = 61
    assert limiter.allow("a")


def test_daily_cap_is_shared(clock):
    limiter = TurnLimiter(per_minute=10, per_day=2)
    assert [limiter.allow(client) for client in "abc"] == [True, True, False]


def test_idle_clients_are_forgotten(clock, monkeypatch):
    monkeypatch.setattr(limits, "MAX_TRACKED_CLIENTS", 2)
    limiter = TurnLimiter(per_minute=1, per_day=100)
    limiter.allow("a")
    limiter.allow("b")
    clock[0] = 61
    limiter.allow("c")
    assert list(limiter._clients) == ["c"]


def test_chat_returns_429_over_the_limit(monkeypatch):
    monkeypatch.setattr("app.api.routes.chat.limiter", TurnLimiter(0, 0))
    response = TestClient(app).post("/api/chat", json={"message": "Hi", "thread_id": str(uuid4())})
    assert response.status_code == 429


def test_voice_reports_rate_limit(monkeypatch):
    monkeypatch.setattr("app.api.routes.voice.limiter", TurnLimiter(0, 0))
    with TestClient(app).websocket_connect("/api/voice") as socket:
        socket.send_json({
            "type": "utterance", "thread_id": str(uuid4()),
            "language": "en", "sample_rate": 48000, "turn": 1,
        })
        socket.send_bytes(b"\0\0")
        assert socket.receive_json() == {"type": "error", "turn": 1, "reason": "rate_limited"}
