from database.connection import engine
from sqlalchemy import text
import json

with engine.connect() as conn:
    row = conn.execute(text("SELECT id, title, category, length(body_text), metadata_json FROM library_items WHERE id = 3436 OR title ILIKE '%Economist%'")).fetchall()
    print("Database matches:")
    for r in row:
        print(f"  ID: {r[0]}, Title: {r[1]}, Category: {r[2]}, Length: {r[3]}, Meta: {r[4]}")

print("\nCatalog matches:")
for path in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(path)
    for idx, item in enumerate(data):
        title = item.get('title', '')
        src = item.get('source_file', '')
        if 'economist' in title.lower() or 'economist' in src.lower():
            print(f"  Index {idx}: {title} (source_file: {src})")
