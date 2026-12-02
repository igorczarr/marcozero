import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# Check catalog
with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print(f"Catalog length: {len(cat)}")
for idx, item in enumerate(cat):
    title = str(item.get('title', '')).lower()
    meta_str = str(item.get('metadata_json', '')).lower()
    item_id = item.get('id')
    if 'cafezinho' in title or 'cafezinho' in meta_str or '1. cafezinho' in meta_str or 'melhores fundos' in title or 'luciana seabra' in title:
        print(f"Catalog match at index {idx}: ID={item_id}, title={item.get('title')}, meta={item.get('metadata_json')}")

# Check DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()
cur.execute("SELECT id, title, item_type, metadata_json FROM library_items WHERE title ILIKE '%cafezinho%' OR metadata_json::text ILIKE '%cafezinho%' OR title ILIKE '%melhores fundos%'")
rows = cur.fetchall()
print(f"DB matches for cafezinho: {len(rows)}")
for r in rows:
    print(f" - ID: {r[0]}, Title: '{r[1]}', Type: '{r[2]}', Source: '{r[3].get('source_file') if isinstance(r[3], dict) else 'none'}'")

cur.execute("SELECT MAX(id) FROM library_item_studies")
print(f"Max study ID: {cur.fetchone()[0]}")

cur.execute("SELECT MAX(id) FROM library_items")
print(f"Max library_item ID: {cur.fetchone()[0]}")

conn.close()
