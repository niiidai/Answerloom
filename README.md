# Answerloom

Answerloom is an AI customer support assistant. 

## Local setup

Use Python 3.12 and uv. From the project root in PowerShell, run the following to install the locked dependencies in an environment outside the project folder.

```powershell
$env:UV_PROJECT_ENVIRONMENT = Join-Path $env:LOCALAPPDATA 'uv\environments\answerloom'
uv sync --locked
```

## Docker

With Docker Desktop running, start the FastAPI and MySQL services from the project root.

```powershell
docker compose up --build --wait
```

Open http://localhost:8000/health to check the API. Use `docker compose down` to stop both services.
