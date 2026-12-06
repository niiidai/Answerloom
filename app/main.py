from fastapi import FastAPI
from app.api.catalog import router as catalog_router
from app.api.chat import router as chat_router

app = FastAPI(title="Answerloom API")
app.include_router(chat_router, prefix="/api")
app.include_router(catalog_router, prefix="/api")

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
