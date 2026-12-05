from typing import Annotated
from fastapi import APIRouter, HTTPException
from openai import APIError
from pydantic import BaseModel, StringConstraints
from app.services.openai_service import generate_reply

router = APIRouter()


class ChatRequest(BaseModel):
    message: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class ChatResponse(BaseModel):
    reply: str


@router.post("/chat")
async def chat(request: ChatRequest) -> ChatResponse:
    try:
        reply = await generate_reply(request.message)
    except APIError as error:
        raise HTTPException(status_code=502, detail="OpenAI could not complete the request.") from error
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail="Chat is temporarily unavailable.") from error

    return ChatResponse(reply=reply)
