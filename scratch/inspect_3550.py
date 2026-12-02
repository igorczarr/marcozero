import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ['DATABASE_URL'])
cur = conn.cursor()

cur.execute("""
    SELECT id, title, category, original_author, item_type, length(body_text), tags, metadata_json, is_active
    FROM library_items WHERE id = 3550;
""")
row = cur.fetchone()
print("Item 3550:")
if row:
    print(f"ID: {row[0]}")
    print(f"Title: {row[1]}")
    print(f"Category: {row[2]}")
    print(f"Author: {row[3]}")
    print(f"Item Type: {row[4]}")
    print(f"Body Length: {row[5]}")
    print(f"Tags: {row[6]}")
    print(f"Metadata: {row[7]}")
    print(f"Is Active: {row[8]}")

cur.execute("SELECT id, title, library_item_id FROM library_item_studies WHERE library_item_id = 3550;")
studies = cur.fetchall()
print("\nExisting studies for 3550:", studies)

cur.close()
conn.close()

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print("\nCatalog item at index 146:")
print(json.dumps(cat[146], indent=2, ensure_ascii=False)[:500])
