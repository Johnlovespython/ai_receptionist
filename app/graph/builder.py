from functools import lru_cache

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import ToolNode

from app.graph.edges import after_answer
from app.graph.nodes import answer, retrieve
from app.graph.state import ReceptionistState
from app.graph.tools import TOOLS


@lru_cache(maxsize=1)
def get_graph() -> CompiledStateGraph:
    graph = StateGraph(ReceptionistState)
    graph.add_node("retrieve", retrieve)
    graph.add_node("answer", answer)
    graph.add_node("tools", ToolNode(TOOLS))
    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "answer")
    graph.add_conditional_edges("answer", after_answer)
    graph.add_edge("tools", "answer")
    return graph.compile(checkpointer=InMemorySaver())
