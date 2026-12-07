import asyncio
from app.agent.graph import graph
from typing import Annotated
from pydantic import BaseModel, StringConstraints
from app.agent.state import Intent
from app.core.timing import log_duration
from uuid import uuid4
from fastapi import APIRouter

router = APIRouter(prefix="/agent", tags=["agent"])


class AgentRequest(BaseModel):
    message: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    thread_id: str | None = None


class AgentResponse(BaseModel):
    reply: str
    thread_id: str
    intent: Intent


@router.post("/query")
async def query_agent(request: AgentRequest) -> AgentResponse:
    thread_id = request.thread_id or str(uuid4())
    
    with log_duration("agent_request"):
        result = await graph.ainvoke(
            {"messages": [{"role": "user", "content": request.message}]},
            config={"configurable": {"thread_id": thread_id}},
        )

    return AgentResponse(
        thread_id=thread_id,
        reply=result["reply"],
        intent=result["intent"],
    )


async def main():
    config = {"configurable": {"thread_id": "demo-chat-1"}}
    
    while True:
        message = input("You: ").strip()
        if message.lower() in {"quit", "exit"}:
            break
        if not message:
            continue

        result = await graph.ainvoke(
            {"messages": [{"role": "user", "content": message}]},
            config=config,
        )
        print(f"Answerloom: {result['reply']}")

if __name__ == "__main__":
    asyncio.run(main())
