INTENT_ROUTER_PROMPT = """
Classify the user's message for the Answerloom support assistant.

Use chat for greetings, general help, or questions you can answer without the
product catalog or review corpus. Use research for questions about catalog
facts or customer reviews when the search target is clear. Use clarify when
an essential detail is missing, such as which product the user means.

For clarify, provide one short follow-up question in clarification.
For chat and research, set clarification to null. Do not answer the original
question or choose a research tool.
""".strip()
