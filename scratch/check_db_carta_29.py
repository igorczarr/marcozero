import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')
conn = psycopg2.connect(db_url)
cur = conn.cursor()

print("--- Searching library_items around 3530..3545 ---")
cur.execute("SELECT id, title FROM library_items WHERE id BETWEEN 3530 AND 3545 ORDER BY id;")
for r in cur.fetchall():
    print(r)

print("\n--- Searching for 'degusta' or 'fii' in library_items ---")
cur.execute("SELECT id, title FROM library_items WHERE title ILIKE '%fii%' OR title ILIKE '%degusta%' OR title ILIKE '%imóveis%' ORDER BY id;")
for r in cur.fetchall():
    print(r)

print("\n--- Checking highest study id ---")
cur.execute("SELECT id, library_item_id, title FROM library_item_studies ORDER BY id DESC LIMIT 5;")
for r in cur.fetchall():
    print(r)

print("\n--- Checking highest library_item id ---")
cur.execute("SELECT id, item_type, title FROM library_items ORDER BY id DESC LIMIT 10;")
for r in cur.fetchall():
    print(r)

cur.close()
conn.close()

# Also inspect item 132 in output/swipefile_catalog.json
with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print(f"\nItem at index 132 in catalog:")
print(json.dumps(cat[132], indent=2, ensure_ascii=False))
