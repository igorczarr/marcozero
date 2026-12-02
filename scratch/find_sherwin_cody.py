import json
from database.connection import engine
from sqlalchemy import text

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

for idx, it in enumerate(items):
    src = str(it.get('source_file', '')) + ' ' + str(it.get('source_pdf', '')) + ' ' + str(it.get('title', ''))
    if 'cody' in src.lower() or 'sherwin' in src.lower() or '36' in src:
        print(f"Catalog idx {idx}: id={it.get('id')}, title={it.get('title')}, source={it.get('source_file')}, cat={it.get('category')}")

with engine.connect() as conn:
    rows = conn.execute(text("SELECT id, title, category, item_type, length(body_text), metadata_json->>'source_file' FROM library_items WHERE title ILIKE '%cody%' OR title ILIKE '%sherwin%' OR metadata_json::text ILIKE '%cody%' OR metadata_json::text ILIKE '%cw_36%' OR source_url ILIKE '%cody%'")).fetchall()
    print("\nDatabase matches:")
    for r in rows:
        print(r)
