import asyncio
from app.agent.graph import graph

async def main():
    config = {"configurable": {"thread_id": "demo-chat-1"}}
    for message in ["I have a Google Nest Doorbell.", "How do I reset it?"]:
        result = await graph.ainvoke(
            {"messages": [{"role": "user", "content": message}]},
            config=config,
        )
        print(result["reply"])

if __name__ == "__main__":
    asyncio.run(main())