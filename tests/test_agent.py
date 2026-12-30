"""Run the real LangGraph agent and booking SQL with a scripted model."""

import asyncio
import json
from datetime import timedelta
from uuid import uuid4

from langchain_core.documents import Document
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage
from langchain_core.outputs import ChatGenerationChunk, ChatResult

from app.graph.nodes import retrieve
from app.services import appointments, conversation
from app.services.trace import TurnTrace


class ScriptedModel(BaseChatModel):
    replies: list[AIMessage]

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def _generate(self, *args, **kwargs) -> ChatResult:
        raise NotImplementedError("The agent streams its replies")

    def _stream(self, messages, stop=None, run_manager=None, **kwargs):
        reply = self.replies.pop(0)
        chunks = [
            {"name": c["name"], "args": json.dumps(c["args"]), "id": c["id"], "index": 0}
            for c in reply.tool_calls
        ]
        chunk = ChatGenerationChunk(
            message=AIMessageChunk(content=reply.content, tool_call_chunks=chunks)
        )
        if run_manager:
            run_manager.on_llm_new_token(chunk.text, chunk=chunk)
        yield chunk

    def bind_tools(self, tools, **kwargs):
        return self


class FakeStore:
    def get(self, **kwargs):
        return {"documents": ["Clinic phone: 123"]}


def call(name, **args):
    return AIMessage("", tool_calls=[{"name": name, "args": args, "id": str(uuid4())}])


def run_turn(monkeypatch, replies):
    model = ScriptedModel(replies=replies)
    document = Document("Doctor: Test\nBio", metadata={"source": "doctor", "id": 1})
    monkeypatch.setattr("app.graph.nodes.get_llm", lambda: model)
    monkeypatch.setattr("app.graph.nodes.get_vectorstore", FakeStore)
    monkeypatch.setattr("app.graph.nodes.search_conversation", lambda questions: [(document, 0.8123)])
    trace = TurnTrace("text", "en")

    async def collect():
        stream = conversation.stream_reply("Book it", str(uuid4()), "en", "text", trace)
        return "".join([token async for token in stream])

    return asyncio.run(collect()), trace.finish()


def test_agent_books_through_tools_and_reports_trace(isolated_tools, monkeypatch):
    doctor = next(d for d in appointments.list_doctors(isolated_tools) if d["services"])
    offer = (doctor["doctor_id"], doctor["services"][0]["service_id"])
    start = appointments.clinic_now().date() + timedelta(days=30)
    slots = appointments.find_free_slots(isolated_tools, *offer, start, 14)["free_slots"]
    day, times = next(iter(slots.items()))
    booking = call(
        "book_appointment",
        doctor_id=offer[0],
        service_id=offer[1],
        starts_at=f"{day.split()[0]}T{times[0]}:00",
        first_name="ანა",
        last_name="ტესტაძე",
        phone="599001122",
    )

    reply, trace = run_turn(monkeypatch, [booking, AIMessage("You are booked.")])

    assert reply == "You are booked."
    assert len(appointments.find_appointments(isolated_tools, "599001122", "ტესტაძე")) == 1
    assert [step["name"] for step in trace["steps"]] == ["retrieve", "model", "tool", "model"]
    assert trace["steps"][2]["ok"]
    assert trace["sources"] == [{"type": "doctor", "title": "Doctor: Test", "similarity": 0.81}]
    assert "599001122" not in str(trace) and "ტესტაძე" not in str(trace)


def test_context_always_lists_every_service(monkeypatch):
    monkeypatch.setattr("app.graph.nodes.get_vectorstore", FakeStore)
    monkeypatch.setattr("app.graph.nodes.search_conversation", lambda questions: [])
    context = retrieve({"messages": [HumanMessage("How much is a chest X-ray?")]})["context"]
    assert "გულმკერდის რენტგენი: 40.00 ლარი, referral required" in context
    assert "ეკა ჯაფარიძე: ნევროლოგი" in context


def test_rejected_tool_call_is_marked_in_trace(isolated_tools, monkeypatch):
    lookup = call("find_free_slots", doctor_id=-1, service_id=-1, date_from="2030-01-01")
    reply, trace = run_turn(monkeypatch, [lookup, AIMessage("Sorry.")])
    assert reply == "Sorry."
    assert trace["steps"][2]["tool"] == "find_free_slots"
    assert not trace["steps"][2]["ok"]
