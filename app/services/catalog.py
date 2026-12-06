from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


@dataclass(frozen=True)
class ProductMatch:
    id: int
    name: str
    category: str


async def search_products(
    session: AsyncSession, query: str | None = None
) -> list[ProductMatch]:
    """Find up to 50 catalog products by a literal substring of their name."""
    term = query.strip() if query else ""
    result = await session.execute(
        text(
            """
            SELECT p.id, p.name, c.name AS category
            FROM catalog_products AS p
            JOIN catalog_categories AS c ON c.id = p.category_id
            WHERE (:term = '' OR LOCATE(:term, p.name) > 0)
            ORDER BY p.name, p.id
            LIMIT 50
            """
        ),
        {"term": term},
    )
    return [ProductMatch(row.id, row.name, row.category) for row in result]
