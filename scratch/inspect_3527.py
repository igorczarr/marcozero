import json
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

# Inspect catalog index 123
with open(r'output\swipefile_catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

print("Catalog index 123:")
print(json.dumps(catalog[123], indent=2, ensure_ascii=False))

# Inspect DB ID 3527
db_url = os.environ.get('DATABASE_URL')
conn = psycopg2.connect(db_url)
cur = conn.cursor()
cur.execute("SELECT id, title, item_type, description, original_author, length(body_text), tags, metadata_json FROM library_items WHERE id = 3527;")
row = cur.fetchone()
print("\nDB ID 3527:")
print(f"ID: {row[0]}")
print(f"Title: {row[1]}")
print(f"Type: {row[2]}")
print(f"Desc: {row[3]}")
print(f"Author: {row[4]}")
print(f"Body length: {row[5]}")
print(f"Tags: {row[6]}")
print(f"Metadata: {json.dumps(row[7], indent=2, ensure_ascii=False)}")

# Check if there is already a study for 3527
cur.execute("SELECT id, title FROM library_item_studies WHERE library_item_id = 3527;")
studies = cur.fetchall()
print(f"\nStudies for 3527: {studies}")

conn.close()
