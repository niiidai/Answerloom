from typing import Annotated, Literal, NotRequired, TypedDict
from langchain_core.messages import AnyMessage
from operator import add

ResearchSource = Literal["neo4j", "graphrag"]


class ResearchLookup(TypedDict):
    source: ResearchSource
    query: str
    product: int | str | None


class ResearchEvidence(TypedDict):
    source: ResearchSource
    content: str
    

class ResearchTask(TypedDict):
    kind: Literal["catalog_fact", "review_evidence"]
    query: str
    product: int | str | None


class ResearchState(TypedDict):
    messages: list[AnyMessage]
    tasks: NotRequired[list[ResearchTask]]
    lookups: NotRequired[list[ResearchLookup]]
    evidence: NotRequired[Annotated[list[ResearchEvidence], add]]
    reply: NotRequired[str]