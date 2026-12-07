import asyncio
import os
import signal
from pathlib import Path
from app.agent.research.state import ResearchLookup

_REVIEW_INDEX = Path(__file__).resolve().parents[2] / "data" / "review_index"
_TIMEOUT_SECONDS = 75

async def lookup_reviews(task: ResearchLookup) -> str:
    query = task["query"].strip()
    if not query:
        raise ValueError("A review search query is required.")
    if not (_REVIEW_INDEX / "output" / "communities.parquet").is_file():
        raise RuntimeError("Build the GraphRAG review index before searching it.")

    product = task["product"]
    if product is not None:
        label = f"product ID {product}" if isinstance(product, int) else product
        query = f"{query}\nUse indexed reviews for {label} only."

    executable = os.getenv("GRAPHRAG_EXECUTABLE")
    command = [executable] if executable else ["uvx", "--python", "3.12", "graphrag==3.3.0"]
    try:
        process = await asyncio.create_subprocess_exec(
            *command, "query",
            "--root", str(_REVIEW_INDEX), "--method", "local", "--", query,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            start_new_session=os.name != "nt",
        )
    except FileNotFoundError as exc:
        raise RuntimeError("Install GraphRAG or make uvx available before searching reviews.") from exc

    try:
        stdout, _ = await asyncio.wait_for(process.communicate(), _TIMEOUT_SECONDS)
    except TimeoutError as exc:
        await _stop_query(process)
        raise RuntimeError(f"GraphRAG search timed out after {_TIMEOUT_SECONDS} seconds.") from exc
    except asyncio.CancelledError:
        await _stop_query(process)
        raise

    if process.returncode != 0:
        raise RuntimeError(f"GraphRAG search failed with exit code {process.returncode}.")

    evidence = stdout.decode("utf-8").strip()
    if not evidence:
        raise RuntimeError("GraphRAG returned no review evidence.")
    return evidence

async def _stop_query(process: asyncio.subprocess.Process) -> None:
    # uvx launches GraphRAG as a child, so stop the whole process tree.
    if os.name == "nt":
        if process.returncode is None:
            killer = await asyncio.create_subprocess_exec(
                "taskkill.exe", "/PID", str(process.pid), "/T", "/F",
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
            )
            if await killer.wait() and process.returncode is None:
                try:
                    process.kill()
                except ProcessLookupError:
                    pass
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    await process.wait()