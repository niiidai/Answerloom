"""Generate a Cypher seed for 20 products from the original catalog."""

import csv
import json
from collections import Counter
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "data"
PRODUCT_LIMIT = 20


def read_rows(filename: str) -> list[dict[str, str]]:
    with (DATA_DIR / filename).open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def build_seed() -> str:
    review_counts = Counter(int(row["ProductID"]) for row in read_rows("processed_reviews.csv"))
    products = sorted(
        read_rows("products.csv"),
        key=lambda row: (-review_counts[int(row["ProductID"])], int(row["ProductID"])),
    )[:PRODUCT_LIMIT]
    if len({row["ProductID"] for row in products}) != PRODUCT_LIMIT:
        raise ValueError("Expected 20 distinct products.")

    image_filename = "products-with-images.csv"
    image_rows = read_rows(image_filename) if (DATA_DIR / image_filename).is_file() else []
    images = {row["ProductID"]: row for row in image_rows}

    rows = [
        [
            int(row["ProductID"]), row["ProductName"],
            int(row["SupplierID"]), row["SupplierName"],
            int(row["CategoryID"]), row["CategoryName"],
            row["QuantityPerUnit"], int(row["UnitsInStock"]),
            row["UnitPrice"], row["Discontinued"] == "1",
            images.get(row["ProductID"], {}).get("ImageURL") or None,
            images.get(row["ProductID"], {}).get("ImageSourcePage") or None,
        ]
        for row in products
    ]
    # JSON arrays and scalar literals are valid Cypher list expressions.
    return f"""
        CREATE CONSTRAINT product_id IF NOT EXISTS FOR (p:Product) REQUIRE p.id IS UNIQUE;
        CREATE CONSTRAINT supplier_id IF NOT EXISTS FOR (s:Supplier) REQUIRE s.id IS UNIQUE;
        CREATE CONSTRAINT category_id IF NOT EXISTS FOR (c:Category) REQUIRE c.id IS UNIQUE;
        UNWIND {json.dumps(rows, ensure_ascii=False)} AS row
        MERGE (p:Product {{id: row[0]}})
        SET p.name = row[1], p.quantity_per_unit = row[6], p.units_in_stock = row[7],
            p.unit_price = toFloat(row[8]), p.discontinued = row[9],
    p.image_url = coalesce(row[10], p.image_url),
    p.image_source_page = coalesce(row[11], p.image_source_page)
        MERGE (s:Supplier {{id: row[2]}})
        SET s.name = row[3]
        MERGE (c:Category {{id: row[4]}})
        SET c.name = row[5]
        MERGE (s)-[:SUPPLIES]->(p)
        MERGE (p)-[:IN_CATEGORY]->(c)
        RETURN count(p) AS products_imported;
        """.strip()


if __name__ == "__main__":
    print(build_seed())