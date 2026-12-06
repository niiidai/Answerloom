from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.catalog import ProductMatch, search_products

router = APIRouter(prefix="/catalog", tags=["catalog"])


@router.get("/products")
async def list_products(
    session: Annotated[AsyncSession, Depends(get_db)],
    q: str | None = None,
) -> list[ProductMatch]:
    return await search_products(session, q)
