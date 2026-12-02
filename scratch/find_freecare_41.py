import json
from database.connection import engine
from sqlalchemy import text

with engine.connect() as conn:
    max_id = conn.execute(text("SELECT MAX(id) FROM library_items")).scalar()
    print(f"Max ID in library_items: {max_id}")

    rows = conn.execute(text("SELECT id, title, category, item_type, metadata_json FROM library_items WHERE title ILIKE '%Freecare%' OR title ILIKE '%41%' OR metadata_json::text ILIKE '%41%'")).fetchall()
    print(f"Matching rows in library_items: {len(rows)}")
    for r in rows:
        print(r[0], r[1], r[2], r[3], r[4])

with open("output/swipefile_catalog.json", "r", encoding="utf-8") as f:
    cat = json.load(f)

print(f"\nTotal items in catalog: {len(cat)}")
matches = [x for x in cat if "freecare" in x.get("title", "").lower() or "41" in x.get("title", "") or "41" in str(x.get("metadata", {}))]
print(f"Matching items in catalog: {len(matches)}")
for m in matches:
    print(m.get("id"), m.get("title"), m.get("item_type"))
