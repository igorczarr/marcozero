import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# Search catalog
with open(r'output\swipefile_catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

print(f"Total catalog length: {len(catalog)}")
matches = []
for idx, item in enumerate(catalog):
    text_search = f"{item.get('title', '')} {item.get('description', '')} {item.get('source_file', '')} {item.get('id', '')}".lower()
    if any(k in text_search for k in ['vacas leiteiras', 'vaca leiteira', '1.754.349', 'forma mais sólida e consistente', 'forma mais solida e consistente']):
        matches.append((idx, item))

print(f"Catalog matches: {len(matches)}")
for idx, m in matches:
    print(f"Index {idx}: ID={m.get('id')}, title='{m.get('title')}', src='{m.get('source_file')}', type='{m.get('item_type')}'")

# Search DB
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

cur.execute("""
    SELECT id, title, item_type, description, metadata_json->>'source_file'
    FROM library_items
    WHERE lower(title) LIKE '%vacas leiteiras%'
       OR lower(title) LIKE '%vaca leiteira%'
       OR lower(description) LIKE '%vacas leiteiras%'
       OR metadata_json->>'source_file' LIKE '%vaca%'
       OR metadata_json->>'source_file' LIKE '%Vaca%'
       OR lower(title) LIKE '%1.754.349%';
""")
rows = cur.fetchall()
print(f"\nDB library_items matches: {len(rows)}")
for r in rows:
    print(f"DB Row: ID={r[0]}, type={r[2]}, title='{r[1]}', src='{r[4]}'")

cur.execute("SELECT max(id) FROM library_item_studies;")
print(f"Max study id: {cur.fetchone()[0]}")

cur.execute("SELECT max(id) FROM library_items;")
print(f"Max library_items id: {cur.fetchone()[0]}")

conn.close()
