RESEARCH_PLANNER_PROMPT = """
Plan the research needed to answer the latest user message.
Use earlier turns to resolve references like "it" or "this doorbell".
Preserve the product name or ID when the conversation provides it.

Return one or two tasks:
- catalog_fact: Find structured facts such as the supplier, category, or specs.
- review_evidence: Find what customers say about a product.

Write each query as a standalone question. If the user asks for both
catalog facts and review evidence, return one task of each kind.
"""