from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class ReceptionistState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    context: str
    sources: list[dict]
    language: str
    mode: str