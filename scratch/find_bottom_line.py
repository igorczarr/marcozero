from database.connection import engine
from sqlalchemy import text
import json

with engine.connect() as conn:
    rows = conn.execute(text("SELECT id, title, category, item_type FROM library_items WHERE title ILIKE '%Bottom Line%' OR title ILIKE '%avião%' OR title ILIKE '%Mel Martin%' OR title ILIKE '%Edelston%' OR title ILIKE '%Segredo%'")).fetchall()
    print("Database matches:")
    for r in rows:
        print(f"  {r[0]}: {r[1]} ({r[2]})")

print("\nCatalog matches:")
for path in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(path)
    for idx, item in enumerate(data):
        title = item.get('title', '')
        src = item.get('source_file', '')
        if any(k in title.lower() or k in src.lower() for k in ['bottom line', 'aviao', 'avião', 'mel martin', 'edelston']):
            print(f"  Index {idx}: {title} (source_file: {src})")
