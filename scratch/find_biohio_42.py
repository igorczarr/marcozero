import json
from database.connection import engine
from sqlalchemy import text

with engine.connect() as conn:
    # Check max ID
    max_id = conn.execute(text("SELECT MAX(id) FROM library_items")).scalar()
    print(f"Max ID in library_items: {max_id}")

    # Search for Biohio or 42
    rows = conn.execute(text("SELECT id, title, category, item_type, metadata_json FROM library_items WHERE title ILIKE '%Biohio%' OR title ILIKE '%42%' OR metadata_json::text ILIKE '%42%'")).fetchall()
    print(f"Matching rows in library_items: {len(rows)}")
    for r in rows:
        print(r[0], r[1], r[2], r[3], r[4])

with open("output/swipefile_catalog.json", "r", encoding="utf-8") as f:
    cat = json.load(f)

print(f"\nTotal items in catalog: {len(cat)}")
matches = [x for x in cat if "biohio" in x.get("title", "").lower() or "42" in x.get("title", "") or "42" in str(x.get("metadata", {}))]
print(f"Matching items in catalog: {len(matches)}")
for m in matches:
    print(m.get("id"), m.get("title"), m.get("item_type"))
