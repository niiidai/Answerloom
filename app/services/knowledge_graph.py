import asyncio
import json
from urllib.error import URLError
from urllib.request import Request, urlopen
from app.core.config import get_settings

_PRODUCT_QUERY = " ".join("""
    MATCH (product:Product)
    WHERE product.id = $product_id OR toLower(product.name) = $product_name
    OPTIONAL MATCH (supplier:Supplier)-[:SUPPLIES]->(product)
    OPTIONAL MATCH (product)-[:IN_CATEGORY]->(category:Category)
    RETURN product.id AS product_id, product.name AS name,
           supplier.name AS supplier, category.name AS category,
           product.unit_price AS unit_price, product.units_in_stock AS units_in_stock,
           product.quantity_per_unit AS quantity_per_unit,
           product.discontinued AS discontinued
    ORDER BY product.id
""".split())

_LIST_PRODUCTS_QUERY = " ".join("""
    MATCH (product:Product)
    OPTIONAL MATCH (product)-[:IN_CATEGORY]->(category:Category)
    RETURN product.id AS product_id, product.name AS name,
           product.unit_price AS unit_price, product.units_in_stock AS units_in_stock,
           category.name AS category, product.image_url AS image_url,
           product.quantity_per_unit AS quantity_per_unit
    ORDER BY product.id
""".split())


async def list_products() -> list[dict]:
    """Return the catalog products for the storefront."""
    return await asyncio.to_thread(_query_catalog, _LIST_PRODUCTS_QUERY, {})


async def lookup_product(product: int | str) -> list[dict]:
    """Find catalog records by numeric ID or case-insensitive exact name."""
    if isinstance(product, str):
        product = product.strip()
        if not product:
            raise ValueError("A product ID or name is required.")
        if product.isascii() and product.isdecimal():
            product = int(product)

    parameters = {
        "product_id": product if isinstance(product, int) else None,
        "product_name": product.lower() if isinstance(product, str) else None,
    }
    return await asyncio.to_thread(_query_catalog, _PRODUCT_QUERY, parameters)

def _query_catalog(
    statement: str, parameters: dict[str, int | str | None]
) -> list[dict]:
    base_url = get_settings().neo4j_http_url.rstrip("/")
    request = Request(
        f"{base_url}/db/neo4j/query/v2",
        data=json.dumps({"statement": statement, "parameters": parameters}).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=5) as response:
            result = json.load(response)
    except (URLError, TimeoutError) as exc:
        raise RuntimeError("Could not query the Neo4j catalog.") from exc

    if result.get("errors"):
        raise RuntimeError("Neo4j rejected the catalog query.")

    data = result["data"]
    return [dict(zip(data["fields"], row, strict=True)) for row in data["values"]]