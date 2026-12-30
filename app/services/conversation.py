import asyncio
from collections import OrderedDict
from collections.abc import AsyncIterator
from weakref import WeakValueDictionary

from langchain_core.messages import AIMessageChunk, HumanMessage

from app.graph.builder import get_graph
from app.llm import get_llm
from app.prompts.receptionist import LANGUAGE_NAMES, TRANSLATION_PROMPT
from app.services.trace import TurnTrace

MAX_THREADS = 500

_locks: WeakValueDictionary[str, asyncio.Lock] = WeakValueDictionary()
_threads: OrderedDict[str, None] = OrderedDict()


async def _remember_thread(thread_id: str) -> None:
    _threads[thread_id] = None
    _threads.move_to_end(thread_id)
    if len(_threads) > MAX_THREADS:
        oldest, _ = _threads.popitem(last=False)
        await get_graph().checkpointer.adelete_thread(oldest)


async def stream_reply(
    message: str, thread_id: str, language: str, mode: str, trace: TurnTrace
) -> AsyncIterator[str]:
    lock = _locks.setdefault(thread_id, asyncio.Lock())
    async with lock:
        await _remember_thread(thread_id)
        previous_id = None
        stream = get_graph().astream(
            {"messages": [HumanMessage(message)], "language": language, "mode": mode},
            {"configurable": {"thread_id": thread_id}, "recursion_limit": 20},
            stream_mode=["messages", "updates"],
        )
        async for kind, data in stream:
            if kind == "updates":
                for node, update in data.items():
                    trace.record_node(node, update)
                continue
            chunk, metadata = data
            if metadata.get("langgraph_node") != "answer":
                continue
            if not isinstance(chunk, AIMessageChunk) or not chunk.text:
                continue
            if previous_id is not None and chunk.id != previous_id:
                yield " "
            previous_id = chunk.id
            trace.mark("first_token")
            yield str(chunk.text)


async def stream_translation(sentence: str, language: str) -> AsyncIterator[str]:
    prompt = TRANSLATION_PROMPT.format(language=LANGUAGE_NAMES[language])
    async for chunk in get_llm().astream([("system", prompt), ("human", sentence)]):
        if chunk.text:
            yield str(chunk.text)
