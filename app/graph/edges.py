from typing import Literal

from langgraph.graph import END

from app.graph.state import ReceptionistState


def after_answer(state: ReceptionistState) -> Literal["tools", "__end__"]:
    return "tools" if state["messages"][-1].tool_calls else END
