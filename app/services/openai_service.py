from openai import AsyncOpenAI

from app.core.config import get_settings


async def generate_reply(message: str | list[dict[str, str]]) -> str:
    """Send one message to OpenAI and return the text reply."""
    if not message or (isinstance(message, str) and not message.strip()):
        raise ValueError("A message is required.")

    settings = get_settings()
    api_key = settings.openai_api_key
    if api_key is None:
        raise RuntimeError("Set OPENAI_API_KEY before generating a reply.")

    async with AsyncOpenAI(
        api_key=api_key.get_secret_value(),
        base_url=settings.openai_base_url,
    ) as client:
        response = await client.responses.create(
            model=settings.openai_model,
            input=message,
            store=False,
        )

    reply = response.output_text
    if not reply.strip():
        raise RuntimeError("OpenAI returned no text for this message.")
        
    return reply
