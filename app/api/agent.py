import asyncio
from app.agent.graph import graph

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
