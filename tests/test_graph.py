from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from app.graph.edges import after_answer
from app.graph.nodes import build_system_prompt, drop_unfinished_tool_calls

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
