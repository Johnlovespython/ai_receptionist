from langchain_core.messages import (
    AIMessage,
    AnyMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
    trim_messages,
)

from app.graph.state import ReceptionistState
from app.graph.tools import TOOLS
from app.llm import get_llm
from app.prompts.receptionist import (
    LANGUAGE_NAMES,
    SYSTEM_PROMPT,
    TEXT_LANGUAGE_RULE,
    VOICE_LANGUAGE_RULE,
    VOICE_RULE,
)
from app.rag.vectorstore import get_vectorstore, search_conversation
from app.services.appointments import clinic_now
from app.services.catalogue import catalogue

MAX_HISTORY_MESSAGES = 40


def retrieve(state: ReceptionistState) -> dict:
    questions = [m.text for m in state["messages"] if isinstance(m, HumanMessage)]
    clinic = get_vectorstore().get(where={"source": "clinic_info"})["documents"]
    found = search_conversation(questions)
    texts = [doc.page_content for doc, _ in found]
    return {
        "context": "\n\n".join(dict.fromkeys([*clinic, catalogue(), *texts])),
        "sources": [
            {
                "type": doc.metadata["source"],
                "title": doc.page_content.split("\n", 1)[0],
                "similarity": round(similarity, 2),
            }
            for doc, similarity in found
        ],
    }


def drop_unfinished_tool_calls(messages: list[AnyMessage]) -> list[AnyMessage]:
    answered = {m.tool_call_id for m in messages if isinstance(m, ToolMessage)}
    kept = []
    dropped = set()
    for message in messages:
        if isinstance(message, AIMessage) and message.tool_calls:
            ids = {call["id"] for call in message.tool_calls}
            if not ids <= answered:
                dropped |= ids
                continue
        if isinstance(message, ToolMessage) and message.tool_call_id in dropped:
            continue
        kept.append(message)
    return kept


def build_system_prompt(state: ReceptionistState) -> str:
    voice = state["mode"] == "voice"
    rule = VOICE_LANGUAGE_RULE if voice else TEXT_LANGUAGE_RULE
    return SYSTEM_PROMPT.format(
        now=clinic_now().strftime("%A, %Y-%m-%d %H:%M"),
        language_rule=rule.format(language=LANGUAGE_NAMES[state["language"]]),
        mode_rule=VOICE_RULE if voice else "",
        context=state["context"],
    )


async def answer(state: ReceptionistState) -> dict:
    history = trim_messages(
        drop_unfinished_tool_calls(state["messages"]),
        max_tokens=MAX_HISTORY_MESSAGES,
        token_counter=len,
        strategy="last",
        start_on="human",
    )
    llm = get_llm().bind_tools(TOOLS, parallel_tool_calls=False)
    response = await llm.ainvoke([SystemMessage(build_system_prompt(state)), *history])
    return {"messages": [response]}
