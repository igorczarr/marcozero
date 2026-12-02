import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

for idx, item in enumerate(cat):
    if item.get('id') == 3519 or 'cold-sweat' in str(item.get('title', '')) or 'cold-sweat' in str(item.get('metadata_json', '')):
        print(f"Found in catalog at index {idx}: id={item.get('id')}, title={item.get('title')}")

conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()
cur.execute("SELECT id, title, item_type, metadata_json FROM library_items WHERE id = 3519")
row = cur.fetchone()
print(f"DB row for 3519: {row}")

cur.execute("SELECT MAX(id) FROM library_item_studies")
print(f"Max study id: {cur.fetchone()[0]}")

cur.execute("SELECT MAX(id) FROM library_items")
print(f"Max library_item id: {cur.fetchone()[0]}")

conn.close()
