from collections.abc import AsyncIterator
from functools import cache
from sqlalchemy import URL
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from app.core.config import get_settings


class Base(DeclarativeBase):
    pass


@cache
def get_engine() -> AsyncEngine:
    settings = get_settings()
    password = settings.db_password
    if password is None:
        raise RuntimeError("Set DB_PASSWORD before connecting to MySQL.")

    url = URL.create(
        drivername="mysql+aiomysql",
        username=settings.db_user,
        password=password.get_secret_value(),
        host=settings.db_host,
        port=settings.db_port,
        database=settings.db_name,
        query={"charset": "utf8mb4"},
    )
    return create_async_engine(url, pool_pre_ping=True)


async def get_db() -> AsyncIterator[AsyncSession]:
    # explicit commit
    async with AsyncSession(get_engine(), expire_on_commit=False) as session:
        yield session
