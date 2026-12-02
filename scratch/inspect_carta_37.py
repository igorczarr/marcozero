import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ['DATABASE_URL'])
cur = conn.cursor()

cur.execute("""
    SELECT id, title, category, original_author, item_type, length(body_text), tags, metadata_json, is_active
    FROM library_items WHERE id = 3495;
""")
row = cur.fetchone()
print("Item 3495:")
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

cur.execute("SELECT id, title, library_item_id, length(study_text), length(practical_implementation) FROM library_item_studies WHERE library_item_id = 3495;")
studies = cur.fetchall()
print("\nExisting studies for 3495:", studies)

cur.execute("""
    SELECT id, item_type, title, length(body_text), metadata_json
    FROM library_items WHERE id BETWEEN 3795 AND 3799 ORDER BY id;
""")
derivatives = cur.fetchall()
print("\nDerivatives 3795..3799:")
for d in derivatives:
    print(d[0], d[1], d[2], d[3], d[4])

cur.execute("SELECT MAX(id) FROM library_items;")
max_item_id = cur.fetchone()[0]
cur.execute("SELECT MAX(id) FROM library_item_studies;")
max_study_id = cur.fetchone()[0]
print(f"\nMax library_items ID: {max_item_id}")
print(f"Max library_item_studies ID: {max_study_id}")

cur.close()
conn.close()

# Inspect catalog
with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print(f"\nCatalog length: {len(cat)}")
for idx, it in enumerate(cat):
    if it.get('id') == 3495 or 'quinto mandato' in str(it.get('title')).lower():
        print(f"Catalog index {idx}: ID={it.get('id')}, StudyID={it.get('study_id')}, Title={it.get('title')}")
