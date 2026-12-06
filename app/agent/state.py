from typing import Literal, NotRequired, TypedDict

Intent = Literal["chat", "clarify", "research"]


class AgentState(TypedDict):
    message: str
    intent: NotRequired[Intent]
    clarification: NotRequired[str | None]
    reply: NotRequired[str]
