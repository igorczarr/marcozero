import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ['DATABASE_URL'])
cur = conn.cursor()

print("--- DB item 3484 ---")
cur.execute("SELECT id, title, category, item_type, metadata_json, length(body_text) FROM library_items WHERE id = 3484;")
row3484 = cur.fetchone()
print(row3484[:4], "len:", row3484[5])
print("Metadata:", json.dumps(row3484[4], indent=2, ensure_ascii=False) if isinstance(row3484[4], dict) else row3484[4])

print("\n--- DB item 3539 ---")
cur.execute("SELECT id, title, category, item_type, metadata_json, length(body_text) FROM library_items WHERE id = 3539;")
row3539 = cur.fetchone()
print(row3539[:4], "len:", row3539[5])
print("Metadata:", json.dumps(row3539[4], indent=2, ensure_ascii=False) if isinstance(row3539[4], dict) else row3539[4])

cur.execute("SELECT MAX(id) FROM library_item_studies;")
print("\nMax study id:", cur.fetchone()[0])

cur.execute("SELECT MAX(id) FROM library_items;")
print("Max library_items id:", cur.fetchone()[0])

cur.close()
conn.close()

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print(f"\nCatalog length: {len(cat)}")
print("Index 80:", cat[80].get('id'), cat[80].get('title'), cat[80].get('source_file'))
print("Index 135:", cat[135].get('id'), cat[135].get('title'), cat[135].get('source_file'))
