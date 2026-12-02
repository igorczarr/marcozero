import json
from database.connection import engine
from sqlalchemy import text

with engine.connect() as conn:
    row = conn.execute(text("SELECT id, title, category, item_type, body_text, metadata_json FROM library_items WHERE id = 3424")).fetchone()
    print("DB row 3424:")
    print("id:", row[0])
    print("title:", row[1])
    print("category:", row[2])
    print("item_type:", row[3])
    print("body_text len:", len(row[4]) if row[4] else 0)
    print("metadata_json:", row[5])

    # Check if there is already a study for 3424
    study = conn.execute(text("SELECT id, title, length(study_text), length(practical_implementation) FROM library_item_studies WHERE library_item_id = 3424")).fetchone()
    print("Study for 3424:", study)

with open("output/swipefile_catalog.json", "r", encoding="utf-8") as f:
    cat = json.load(f)

item_20 = cat[20]
print("\nCatalog item 20:")
for k, v in item_20.items():
    if isinstance(v, str) and len(v) > 100:
        print(f"  {k}: str len={len(v)}")
    else:
        print(f"  {k}: {v}")
