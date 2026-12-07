from app.agent.research.state import ResearchLookup, ResearchSource, ResearchState


SOURCE_BY_TASK_KIND: dict[str, ResearchSource] = {
    "catalog_fact": "neo4j",
    "review_evidence": "graphrag",
}


def select_tools(state: ResearchState) -> dict[str, list[ResearchLookup]]:

    lookups: list[ResearchLookup] = [
        {
            "source": SOURCE_BY_TASK_KIND[task["kind"]],
            "query": task["query"],
            "product": task["product"],
        }
        for task in state["tasks"]
    ]

    return {"lookups": lookups}