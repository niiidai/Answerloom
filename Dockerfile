FROM python:3.12-slim AS base
WORKDIR /srv/answerloom

FROM base AS builder
COPY --from=ghcr.io/astral-sh/uv:0.11.19 /uv /usr/local/bin/uv
ENV UV_PYTHON_DOWNLOADS=never
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project --no-cache
RUN uv venv --python /usr/local/bin/python /opt/graphrag \
    && uv pip install --python /opt/graphrag/bin/python --no-cache graphrag==3.3.0

FROM base AS runtime
ENV PATH="/srv/answerloom/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

COPY --from=builder /srv/answerloom/.venv ./.venv
COPY --from=builder /opt/graphrag /opt/graphrag
COPY app/ ./app/
ENV GRAPHRAG_EXECUTABLE=/opt/graphrag/bin/graphrag

RUN install -d -o 10001 -g 10001 /srv/answerloom/data/review_index

USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
