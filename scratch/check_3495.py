import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()
cur.execute("SELECT id, title, original_author, description, item_type, tags, metadata_json FROM library_items WHERE id = 3495")
row = cur.fetchone()
print("Item 3495 details:")
print(f"ID: {row[0]}")
print(f"Title: {row[1]}")
print(f"Author: {row[2]}")
print(f"Description: {row[3]}")
print(f"Type: {row[4]}")
print(f"Tags: {row[5]}")
print(f"Metadata JSON: {json.dumps(row[6], indent=2, ensure_ascii=False)}")

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)
print("\nCatalog index 91:")
print(json.dumps(cat[91], indent=2, ensure_ascii=False))

conn.close()
