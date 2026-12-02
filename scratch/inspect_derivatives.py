import os
import psycopg2
import json
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

cur.execute("""
    SELECT id, title, item_type, description, original_author, category, tags, metadata_json
    FROM library_items
    WHERE id BETWEEN 3795 AND 3799
    ORDER BY id;
""")
rows = cur.fetchall()
print(f"Retrieved {len(rows)} items:")
for r in rows:
    print("="*60)
    print(f"ID: {r[0]} | Type: {r[2]} | Title: {r[1]}")
    print(f"Desc: {r[3]}")
    print(f"Author: {r[4]} | Cat: {r[5]}")
    print(f"Tags: {r[6]}")
    print(f"Metadata: {json.dumps(r[7], indent=2, ensure_ascii=False)}")

conn.close()
