from fastapi import FastAPI
from app.api.agent import router as agent_router
from app.api.chat import router as chat_router
from app.api.products import router as products_router

app = FastAPI(title="Answerloom API")
app.include_router(chat_router, prefix="/api")
app.include_router(agent_router, prefix="/api")
app.include_router(products_router, prefix="/api")

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
