from database.connection import engine
from sqlalchemy import text
import json

with engine.connect() as conn:
    row = conn.execute(text("SELECT id, title, category, item_type, metadata_json FROM library_items WHERE title ILIKE '%Carta #40%' OR metadata_json::text ILIKE '%cw_40%'")).fetchone()
    print("Row for Carta #40 in library_items:", row)

with open("output/swipefile_catalog.json", "r", encoding="utf-8") as f:
    cat = json.load(f)

for idx, item in enumerate(cat):
    if "Carta #40" in item.get("title", "") or "cw_40" in str(item):
        print(f"Catalog Index {idx}: id={item.get('id')}, title={item.get('title')}, source_file={item.get('source_file')}")
