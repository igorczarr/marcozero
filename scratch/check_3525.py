import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()
cur.execute("SELECT id, title, original_author, description, item_type, tags, metadata_json FROM library_items WHERE id = 3525")
row = cur.fetchone()
print("Item 3525 details:")
print(f"ID: {row[0]}")
print(f"Title: {row[1]}")
print(f"Author: {row[2]}")
print(f"Description: {row[3]}")
print(f"Item Type: {row[4]}")
print(f"Tags: {row[5]}")
print(f"Metadata JSON: {json.dumps(row[6], indent=2, ensure_ascii=False)}")
conn.close()
