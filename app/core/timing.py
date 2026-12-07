import logging
from collections.abc import Generator
from contextlib import contextmanager
from time import perf_counter


logger = logging.getLogger("uvicorn.error.answerloom.timing")


@contextmanager
def log_duration(stage: str) -> Generator[None, None, None]:
    start = perf_counter()
    try:
        yield
    finally:
        elapsed_ms = (perf_counter() - start) * 1000
        logger.info("agent_timing stage=%s elapsed_ms=%.1f", stage, elapsed_ms)