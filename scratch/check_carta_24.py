import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

# Check catalog
with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

print(f"Total catalog items: {len(catalog)}")
print(f"Index 129: ID={catalog[129].get('id')}, Title='{catalog[129].get('title')}', Source='{catalog[129].get('source_file')}'")

conn = psycopg2.connect(db_url)
cur = conn.cursor()

cur.execute("SELECT id, title, item_type, original_author, length(body_text), is_active FROM library_items WHERE id = 3533;")
row = cur.fetchone()
print(f"\nRow 3533 in library_items: {row}")

cur.execute("SELECT max(id) FROM library_items;")
print(f"Max ID in library_items: {cur.fetchone()[0]}")

cur.execute("SELECT max(id) FROM library_item_studies;")
print(f"Max ID in library_item_studies: {cur.fetchone()[0]}")

cur.close()
conn.close()
