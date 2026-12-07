from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.knowledge_graph import list_products

router = APIRouter(tags=["products"])


class ProductSummary(BaseModel):
    product_id: int
    name: str
    unit_price: float
    units_in_stock: int
    category: str | None
    image_url: str | None
    quantity_per_unit: str | None


@router.get("/products", response_model=list[ProductSummary])
async def get_products() -> list[dict]:
    try:
        return await list_products()
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail="The catalog is temporarily unavailable.") from error