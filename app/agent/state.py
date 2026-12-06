from typing import Annotated, Literal, NotRequired, TypedDict
from langchain_core.messages import AnyMessage
from langgraph.graph import add_messages

Intent = Literal["chat", "clarify", "research"]


class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    intent: NotRequired[Intent]
    clarification: NotRequired[str | None]
    reply: NotRequired[str]
