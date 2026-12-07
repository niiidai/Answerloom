RESEARCH_PLANNER_PROMPT = """
Plan the research needed to answer the latest user message.
Use earlier turns to resolve references like "it" or "this doorbell".
For each task, set product to the numeric product ID if the conversation gives
one, or to the full product name if known. Set product to null when you cannot
identify it. Do not invent a product ID or name.

Return one or two tasks:
- catalog_fact: Find structured facts such as the supplier, category, or specs.
- review_evidence: Find what customers say about a product.

Write each query as a standalone question. If the user asks for both
catalog facts and review evidence, return one task of each kind.
"""