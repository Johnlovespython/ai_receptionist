"""Per-turn trace: which steps the agent took, how long they took and what they cost.

Traces hold step names, timings and source titles. They never hold message text or
tool arguments, because those contain patient names and phone numbers.
"""

import json
import logging
from collections import deque
from statistics import quantiles
from time import perf_counter

from langchain_core.messages import AIMessage, ToolMessage

logger = logging.getLogger("receptionist.turns")

HISTORY = 200


class TurnTrace:
    def __init__(self, mode: str, language: str):
        self.mode = mode
        self.language = language
        self.steps: list[dict] = []
        self.sources: list[dict] = []
        self.marks: dict[str, int] = {}
        self.input_tokens = 0
        self.output_tokens = 0
        self._started = self._step_started = perf_counter()

    def mark(self, name: str) -> None:
        """Record the first time an event happens, in ms since the turn started."""
        self.marks.setdefault(name, self._since(self._started))

    def step(self, name: str, **details) -> None:
        """Record a step that ran from the end of the previous one until now."""
        self.steps.append({"name": name, "ms": self._since(self._step_started), **details})
        self._step_started = perf_counter()

    def record_node(self, node: str, update: dict) -> None:
        """Record the update LangGraph emits when a graph node finishes."""
        if node == "retrieve":
            self.sources = update["sources"]
            self.step("retrieve", count=len(self.sources))
        elif node == "tools":
            for message in update["messages"]:
                if isinstance(message, ToolMessage):
                    self.step("tool", tool=message.name, ok=_succeeded(message))
        elif node == "answer":
            message = update["messages"][-1]
            usage = message.usage_metadata if isinstance(message, AIMessage) else None
            if usage:
                self.input_tokens += usage["input_tokens"]
                self.output_tokens += usage["output_tokens"]
            self.step("model")

    def finish(self, ok: bool = True) -> dict:
        self.mark("total")
        summary = {
            "mode": self.mode,
            "language": self.language,
            "ok": ok,
            "steps": self.steps,
            "sources": self.sources,
            "timings": self.marks,
            "tokens": {"input": self.input_tokens, "output": self.output_tokens},
        }
        _recent.append(summary)
        logger.info(json.dumps(summary, ensure_ascii=False))
        return summary

    @staticmethod
    def _since(moment: float) -> int:
        return round((perf_counter() - moment) * 1000)


_recent: deque[dict] = deque(maxlen=HISTORY)


def _succeeded(message: ToolMessage) -> bool:
    try:
        return bool(json.loads(message.text)["success"])
    except (ValueError, KeyError, TypeError):
        return False


def _percentiles(values: list[int]) -> dict[str, int]:
    if len(values) == 1:
        return {"p50": values[0], "p95": values[0]}
    cuts = quantiles(values, n=20, method="inclusive")
    return {"p50": round(cuts[9]), "p95": round(cuts[18])}


def metrics() -> dict:
    """Aggregate the most recent turns. Contains no conversation content."""
    turns = list(_recent)
    timings: dict[str, dict] = {}
    for mode in ("text", "voice"):
        for name in ("transcribed", "first_token", "first_audio", "total"):
            values = [
                turn["timings"][name]
                for turn in turns
                if turn["mode"] == mode and turn["ok"] and name in turn["timings"]
            ]
            if values:
                timings.setdefault(mode, {})[f"{name}_ms"] = _percentiles(values)
    tools: dict[str, dict[str, int]] = {}
    for turn in turns:
        for step in turn["steps"]:
            if step["name"] == "tool":
                counts = tools.setdefault(step["tool"], {"calls": 0, "rejected": 0})
                counts["calls"] += 1
                counts["rejected"] += not step["ok"]
    return {
        "turns": len(turns),
        "failed": sum(not turn["ok"] for turn in turns),
        "latency": timings,
        "tools": tools,
        "tokens": {
            kind: sum(turn["tokens"][kind] for turn in turns) for kind in ("input", "output")
        },
    }
