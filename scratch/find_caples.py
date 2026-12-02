import json
from database.connection import engine
from sqlalchemy import text

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

print('--- Catalog search ---')
for idx, it in enumerate(items):
    src = str(it.get('source_file', '')) + ' ' + str(it.get('title', '')) + ' ' + str(it.get('original_author', ''))
    if 'music' in src.lower() or 'cw_38' in src.lower() or 'carta #38' in src.lower() or 'letter #38' in src.lower() or 'caples' in src.lower() or '38.' in src:
        print(f"Catalog idx {idx}: id={it.get('id')}, title={it.get('title')}, source={it.get('source_file')}")

with engine.connect() as conn:
    print('--- Database search ---')
    rows = conn.execute(text("SELECT id, title, category, item_type, length(body_text), metadata_json->>'source_file' FROM library_items WHERE title ILIKE '%music%' OR title ILIKE '%carta #38%' OR title ILIKE '%caples%' OR metadata_json::text ILIKE '%music%' OR metadata_json::text ILIKE '%cw_38%'")).fetchall()
    for r in rows:
        print(r)
        
    cur_max = conn.execute(text("SELECT MAX(id) FROM library_items")).fetchone()[0]
    print('Current Max ID in library_items:', cur_max)
