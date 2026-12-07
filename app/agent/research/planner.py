from typing import Literal
from langchain_core.messages import AIMessage, HumanMessage
from openai import AsyncOpenAI
from pydantic import BaseModel
from app.agent.research.state import ResearchState, ResearchTask
from app.core.config import get_settings
from app.core.timing import log_duration
from app.prompts.research import RESEARCH_PLANNER_PROMPT


class PlannedTask(BaseModel):
    kind: Literal["catalog_fact", "review_evidence"]
    query: str
    product: int | str | None


class ResearchPlan(BaseModel):
    tasks: list[PlannedTask]


async def plan_research(state: ResearchState) -> dict[str, list[ResearchTask]]:
    history = [
        {
            "role": "user" if isinstance(message, HumanMessage) else "assistant",
            "content": message.content,
        }
        for message in state["messages"]
        if isinstance(message, (HumanMessage, AIMessage))
    ]

    if not any(message["role"] == "user" for message in history):
        raise ValueError("A user message is required to plan research.")

    settings = get_settings()
    if settings.openai_api_key is None:
        raise RuntimeError("Set OPENAI_API_KEY before running the research planner.")

    with log_duration("research_planner"):
        async with AsyncOpenAI(
            api_key=settings.openai_api_key.get_secret_value(),
            base_url=settings.openai_base_url,
        ) as client:
            response = await client.responses.parse(
                model=settings.openai_model,
                input=history,
                instructions=RESEARCH_PLANNER_PROMPT,
                text_format=ResearchPlan,
                store=False,
            )

    plan = response.output_parsed
    if plan is None or not 1 <= len(plan.tasks) <= 2:
        raise RuntimeError("The research planner must return one or two tasks.")

    tasks = [
        ResearchTask(kind=task.kind, query=task.query.strip(), product=task.product)
        for task in plan.tasks
    ]
    if any(not task["query"] for task in tasks):
        raise RuntimeError("Each research task must include a query.")

    return {"tasks": tasks}
