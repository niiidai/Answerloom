from langgraph.graph import END, START, StateGraph
from langgraph.checkpoint.memory import InMemorySaver
from openai import AsyncOpenAI
from pydantic import BaseModel
from app.agent.research.graph import build_research_graph, lookup_neo4j
from app.agent.state import AgentState, Intent
from app.core.config import get_settings
from app.core.timing import log_duration
from app.prompts.agent import INTENT_ROUTER_PROMPT
from app.services.graphrag_service import lookup_reviews
from app.services.openai_service import generate_reply
from langchain_core.messages import AIMessage, HumanMessage


class IntentDecision(BaseModel):
    intent: Intent
    clarification: str | None


async def route_intent(state: AgentState) -> dict[str, Intent | str | None]:
    history = to_chat_history(state)
    if not history:
        raise ValueError("A message is required.")

    settings = get_settings()
    if settings.openai_api_key is None:
        raise RuntimeError("Set OPENAI_API_KEY before running the agent.")

    with log_duration("intent_router"):
        async with AsyncOpenAI(
            api_key=settings.openai_api_key.get_secret_value(),
            base_url=settings.openai_base_url,
        ) as client:
            response = await client.responses.parse(
                model=settings.openai_model,
                input=history,
                instructions=INTENT_ROUTER_PROMPT,
                text_format=IntentDecision,
                store=False,
            )

    decision = response.output_parsed
    if decision is None:
        raise RuntimeError("OpenAI did not return an intent decision.")
    return {"intent": decision.intent, "clarification": decision.clarification}


async def general_chat(state: AgentState) -> dict[str, str | list[AIMessage]]:
    reply = await generate_reply(to_chat_history(state))
    return {"reply": reply, "messages": [AIMessage(content=reply)]}


def ask_clarifying_question(state: AgentState) -> dict[str, str | list[AIMessage]]:
    question = (state.get("clarification") or "").strip()
    reply = question or "Could you tell me which product you mean?"
    return {"reply": reply, "messages": [AIMessage(content=reply)]}


research_graph = build_research_graph(lookup_neo4j, lookup_reviews)


async def run_research(state: AgentState) -> dict[str, str | list[AIMessage]]:
    result = await research_graph.ainvoke({"messages": state["messages"]})
    reply = result["reply"]
    return {"reply": reply, "messages": [AIMessage(content=reply)]}


def select_branch(state: AgentState) -> Intent:
    return state["intent"]


def to_chat_history(state: AgentState):
    return [
        {
            "role": "assistant" if isinstance(message, AIMessage) else "user",
            "content": message.content,
        }
        for message in state["messages"]
        if isinstance(message, (HumanMessage, AIMessage))
    ]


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

graph = builder.compile(checkpointer=InMemorySaver())
