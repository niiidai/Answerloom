from langgraph.graph import END, START, StateGraph
from openai import AsyncOpenAI
from pydantic import BaseModel
from app.agent.state import AgentState, Intent
from app.core.config import get_settings
from app.prompts.agent import INTENT_ROUTER_PROMPT
from app.services.openai_service import generate_reply


class IntentDecision(BaseModel):
    intent: Intent
    clarification: str | None


async def route_intent(state: AgentState) -> dict[str, Intent | str | None]:
    message = state["message"].strip()
    if not message:
        raise ValueError("A message is required.")

    settings = get_settings()
    if settings.openai_api_key is None:
        raise RuntimeError("Set OPENAI_API_KEY before running the agent.")

    async with AsyncOpenAI(
        api_key=settings.openai_api_key.get_secret_value(),
        base_url=settings.openai_base_url,
    ) as client:
        response = await client.responses.parse(
            model=settings.openai_model,
            input=message,
            instructions=INTENT_ROUTER_PROMPT,
            text_format=IntentDecision,
            store=False,
        )

    decision = response.output_parsed
    if decision is None:
        raise RuntimeError("OpenAI did not return an intent decision.")
    return {"intent": decision.intent, "clarification": decision.clarification}


async def general_chat(state: AgentState) -> dict[str, str]:
    return {"reply": await generate_reply(state["message"])}


def ask_clarifying_question(state: AgentState) -> dict[str, str]:
    question = (state.get("clarification") or "").strip()
    return {"reply": question or "Could you tell me which product or topic you mean?"}


def run_research(state: AgentState) -> dict[str, str]:
    return {"reply": "This question needs research."}


def select_branch(state: AgentState) -> Intent:
    return state["intent"]


builder = StateGraph(AgentState)
builder.add_node(route_intent)
builder.add_node(general_chat)
builder.add_node(ask_clarifying_question)
builder.add_node(run_research)

builder.add_edge(START, "route_intent")
builder.add_conditional_edges(
    "route_intent",
    select_branch,
    {"chat": "general_chat", "clarify": "ask_clarifying_question", "research": "run_research"},
)
builder.add_edge("general_chat", END)
builder.add_edge("ask_clarifying_question", END)
builder.add_edge("run_research", END)

graph = builder.compile()
