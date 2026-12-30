import pytest
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from app.graph.edges import after_answer
from app.graph.nodes import build_system_prompt, drop_unfinished_tool_calls, language_rule

CALL = {"name": "list_doctors", "args": {}, "id": "call-1"}


def test_routes_to_tools_only_when_requested():
    assert after_answer({"messages": [AIMessage("", tool_calls=[CALL])]}) == "tools"
    assert after_answer({"messages": [AIMessage("Hello")]}) == "__end__"


def test_unfinished_tool_calls_are_removed():
    question = HumanMessage("Hi")
    request = AIMessage("", tool_calls=[CALL])
    result = ToolMessage("[]", tool_call_id="call-1")
    assert drop_unfinished_tool_calls([question, request]) == [question]
    assert drop_unfinished_tool_calls([question, request, result]) == [question, request, result]


def test_voice_prompt_forces_selected_language():
    prompt = build_system_prompt(
        {"messages": [], "mode": "voice", "language": "ru", "context": "{clinic}"}
    )
    assert "Always reply in Russian." in prompt
    assert "Voice call" in prompt
    assert "{clinic}" in prompt


@pytest.mark.parametrize(("texts", "expected"), [
    (["Is a doctor free?"], "Reply in English"),
    (["როდის არის ექიმი თავისუფალი?"], "reply in Georgian"),
    (["Когда свободен врач?"], "reply in Russian"),
    (["Когда свободен врач?", "599 00 11 22"], "reply in Russian"),
    (["599 00 11 22"], "reply in Georgian"),
])
def test_text_reply_language_follows_the_person(texts, expected):
    messages = [HumanMessage(text) for text in texts]
    assert expected in language_rule({"messages": messages, "mode": "text", "language": "ka"})
