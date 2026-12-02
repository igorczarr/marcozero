import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

cur.execute("""
    SELECT id, title, item_type, description, original_author, length(body_text), tags, metadata_json
    FROM library_items WHERE id = 3491;
""")
row = cur.fetchone()
print(f"ID: {row[0]}")
print(f"Title: {row[1]}")
print(f"Type: {row[2]}")
print(f"Desc: {row[3]}")
print(f"Author: {row[4]}")
print(f"Body length: {row[5]}")
print(f"Tags: {row[6]}")
print(f"Metadata: {json.dumps(row[7], indent=2, ensure_ascii=False)}")

# Check if there is already a study for 3491
cur.execute("SELECT id, title FROM library_item_studies WHERE library_item_id = 3491;")
print(f"Studies for 3491: {cur.fetchall()}")

conn.close()
