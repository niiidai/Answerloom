# Answerloom

Answerloom is an AI shopping assistant for **HappySmartHome**, a Vue storefront for smart-home products. Neo4j serves the product catalog and Microsoft GraphRAG searches customer reviews.

<img width="1813" height="1807" alt="Screenshot 2026-12-06 231055" src="https://github.com/user-attachments/assets/755ff58d-b247-4b5b-8bfa-da9b0083fb3e" />

## Agent architecture

```mermaid
flowchart TD
    Client["Vue chat · POST /api/agent/query"] --> Intent
    subgraph Outer["Outer agent · app/agent/graph.py"]
        Intent["route_intent"]
        Intent -->|General chat| Chat["general_chat"]
        Intent -->|Missing detail| Clarify["ask_clarifying_question"]
        Intent -->|Catalog or reviews| Research["run_research"]
    end
    Research --> Plan
    subgraph Inner["Research subgraph · app/agent/research/graph.py"]
        Plan["plan_research"] --> Select["select_tools"]
        Select -->|Catalog facts| Neo4j["Neo4j lookup"]
        Select -->|Review evidence| GraphRAG["GraphRAG local search"]
        Neo4j --> Synthesis["synthesize_answer"]
        GraphRAG --> Synthesis
    end
    Synthesis --> Reply["Reply and thread_id"]
    Chat --> Reply
    Clarify --> Reply
```

1. The outer agent uses conversation history to answer general questions, ask for missing details, or start research.
2. The research planner writes one or two tasks. Each task carries a question and the product ID or full name when known. The tool selector maps tasks to Neo4j or GraphRAG.
3. When both sources are selected, their lookups run concurrently. The research state merges their evidence and the synthesis node writes one answer.
4. The API returns a reply, intent, and `thread_id`. Vue reuses that ID for follow-ups. LangGraph keeps history in memory, so it resets when FastAPI restarts.

| Path | Role |
| --- | --- |
| [`frontend/`](frontend/) | Vue storefront, filters, and chat widget |
| [`app/api/`](app/api/) | FastAPI routes for products and chat |
| [`app/agent/`](app/agent/) | Outer graph, conversation state, and research subgraph |
| [`app/prompts/`](app/prompts/) | Routing and planning prompts |
| [`app/services/`](app/services/) | OpenAI, Neo4j, and GraphRAG integrations |
| [`scripts/seed_neo4j.py`](scripts/seed_neo4j.py) | Seeds 20 products, supplier and category links, demo prices, and image URLs |

## Run locally

Run the commands below from the repository root in PowerShell with **Docker Desktop** running.

### Restart an existing setup

If you already seeded Neo4j and built the review index, run:

```powershell
docker compose up -d --wait
```

Open [the storefront](http://localhost:8000). Use `docker compose down` to stop the stack. A normal shutdown preserves the Neo4j volume and the local GraphRAG index. Compose reuses them on startup. Seeding and indexing are separate commands, and in-memory chat history resets when FastAPI stops.

For a first-time setup, follow steps 1–4. The seed and index commands use **Python 3.12** and **uv** on the host. Docker builds the frontend with Node.js.

### 1. Configure the API and start Neo4j

```powershell
uv sync --locked --python 3.12
```

Create a root `.env` with your OpenAI key and the MySQL variables expected by Compose:

```dotenv
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-5.4-mini
DB_NAME=answerloom
DB_USER=answerloom
DB_PASSWORD=choose-a-local-password
```

```powershell
docker volume create answerloom-neo4j-data
docker compose up -d --wait neo4j
```

[Neo4j Browser](http://localhost:7474) is available on localhost with authentication disabled for local development. Docker stores the database in the `answerloom-neo4j-data` volume, mounted at `/data` inside the container. The full Compose stack also defines MySQL. The storefront and agent routes use Neo4j for catalog data.

### 2. Seed the catalog

Place `products.csv`, `processed_reviews.csv`, and `reviews.csv` under `data/data/`. Include `products-with-images.csv` to display catalog images. The data directory is local and ignored by Git.

```powershell
uv run --locked python scripts/seed_neo4j.py | docker compose exec -T neo4j cypher-shell --format plain
```

The seed selects 20 products by review count and uses product IDs to match images and build catalog relationships.

### 3. Build the review index

If a completed index already exists in `data/review_index/output/`, continue to step 4. For a fresh index:

```powershell
New-Item -ItemType Directory -Force data/review_index | Out-Null
uvx --python 3.12 graphrag==3.3.0 init --root data/review_index --model gpt-5.4-mini --embedding text-embedding-3-small
```

Set `GRAPHRAG_API_KEY` in `data/review_index/.env` to your OpenAI API key and use text input. Set the LanceDB path in `settings.yaml` to `output/lancedb` for use on Windows and Linux. The following command exports two reviews per seeded product from `reviews.csv` into a fresh input directory. It checks both the product ID and name against the catalog and uses the original `ReviewText` field.

```powershell
@'
from collections import Counter, defaultdict
from pathlib import Path
from scripts.seed_neo4j import PRODUCT_LIMIT, read_rows

counts = Counter(int(row["ProductID"]) for row in read_rows("processed_reviews.csv"))
products = sorted(
    read_rows("products.csv"),
    key=lambda row: (-counts[int(row["ProductID"])], int(row["ProductID"])),
)[:PRODUCT_LIMIT]
names = {int(row["ProductID"]): row["ProductName"] for row in products}

reviews = defaultdict(list)
for row in read_rows("reviews.csv"):
    product_id = int(row["ProductID"])
    if names.get(product_id) == row["ProductName"] and row["ReviewText"].strip():
        reviews[product_id].append(row)

output = Path("data/review_index/input")
output.mkdir(parents=True, exist_ok=True)
for product_id, rows in reviews.items():
    for row in sorted(rows, key=lambda row: int(row["ReviewID"]))[:2]:
        path = output / f"product-{product_id}-review-{row['ReviewID']}.txt"
        path.write_text(
            f"Product: {names[product_id]}\nProduct ID: {product_id}\n"
            f"Rating: {row['Rating']}\n\n{row['ReviewText'].strip()}\n",
            encoding="utf-8",
        )
'@ | uv run --locked python -

uvx --python 3.12 graphrag==3.3.0 index --root data/review_index
```

### 4. Start the app

```powershell
docker compose up -d --build --wait
```

Open [the storefront](http://localhost:8000) or [FastAPI docs](http://localhost:8000/docs). The Vue container serves the storefront and forwards API requests to the FastAPI container over the Compose network. Neo4j uses its existing volume, and FastAPI mounts the prebuilt GraphRAG index from `data/review_index/`. Run the build command again after changing application code.

### Optional development mode

Start FastAPI on the host, where it can access `uvx` and the review index:

```powershell
uv run --locked uvicorn app.main:app --port 8010
```

With **Node.js 24** installed, use a second terminal from the project root:

```powershell
cd frontend
npm.cmd ci
$env:API_PROXY_TARGET = "http://127.0.0.1:8010"
npm.cmd run dev
```

Open the [storefront](http://localhost:5173) or [FastAPI docs](http://localhost:8010/docs).

## Demo

Ask **“Who supplies product 66, and is it in stock?”** The demo catalog returns **Apple Home** and **70 in stock**. Follow up with **“What do reviewers say about it?”** to see GraphRAG evidence in the same conversation. Review searches can take tens of seconds. The chat shows a loading indicator, and FastAPI logs `agent_timing` entries for routing, planning, lookups, and synthesis.

| Endpoint | Purpose |
| --- | --- |
| `GET /health` | Check FastAPI |
| `GET /api/products` | List products with prices, stock, categories, and image URLs |
| `POST /api/agent/query` | Send a `message` and optionally reuse a `thread_id` |
| `POST /api/chat` | Send a question directly to the chat model |
