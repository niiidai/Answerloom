from fastapi import FastAPI

app = FastAPI(title="Answerloom API")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
