import json
from database.connection import engine
from sqlalchemy import text

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

print('--- Catalog search ---')
for idx, it in enumerate(items):
    src = str(it.get('source_file', '')) + ' ' + str(it.get('title', '')) + ' ' + str(it.get('original_author', ''))
    if 'arbor' in src.lower() or 'cw_33' in src.lower() or 'carta #33' in src.lower() or 'letter #33' in src.lower() or '33.' in src:
        print(f"Catalog idx {idx}: id={it.get('id')}, title={it.get('title')}, source={it.get('source_file')}")

with engine.connect() as conn:
    print('--- Database search ---')
    rows = conn.execute(text("SELECT id, title, category, item_type, length(body_text), metadata_json->>'source_file' FROM library_items WHERE title ILIKE '%arbor%' OR title ILIKE '%carta #33%' OR metadata_json::text ILIKE '%arbor%' OR metadata_json::text ILIKE '%cw_33%'")).fetchall()
    for r in rows:
        print(r)
        
    cur_max = conn.execute(text("SELECT MAX(id) FROM library_items")).fetchone()[0]
    print('Current Max ID in library_items:', cur_max)
