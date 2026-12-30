"""Limits that keep a public demo from running up the OpenAI bill."""

from collections import deque
from datetime import date
from time import monotonic

from app.config import settings
from app.services.appointments import clinic_now

WINDOW_SECONDS = 60
MAX_TRACKED_CLIENTS = 10_000


class TurnLimiter:
    """Sliding window per client, plus a daily cap shared by everyone.

    State is in memory, which matches the single-process deployment.
    """

    def __init__(self, per_minute: int, per_day: int):
        self.per_minute = per_minute
        self.per_day = per_day
        self._clients: dict[str, deque[float]] = {}
        self._day: date | None = None
        self._today = 0

    def allow(self, client: str) -> bool:
        today = clinic_now().date()
        if today != self._day:
            self._day, self._today = today, 0
        now = monotonic()
        if len(self._clients) >= MAX_TRACKED_CLIENTS:
            self._drop_idle(now)
        turns = self._clients.setdefault(client, deque())
        while turns and now - turns[0] >= WINDOW_SECONDS:
            turns.popleft()
        if len(turns) >= self.per_minute or self._today >= self.per_day:
            return False
        turns.append(now)
        self._today += 1
        return True

    def _drop_idle(self, now: float) -> None:
        self._clients = {
            client: turns
            for client, turns in self._clients.items()
            if turns and now - turns[-1] < WINDOW_SECONDS
        }


limiter = TurnLimiter(settings.turns_per_minute, settings.turns_per_day)
