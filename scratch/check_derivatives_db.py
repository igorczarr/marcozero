import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()
cur.execute("SELECT id, title, item_type, tags, metadata_json FROM library_items WHERE id >= 3735 AND id <= 3739 ORDER BY id")
rows = cur.fetchall()
for r in rows:
    print(f"ID: {r[0]}, Title: {r[1]}, Type: {r[2]}")
    print(f"Tags: {r[3]}")
    print(f"Metadata: {json.dumps(r[4], indent=2, ensure_ascii=False)}")
    print("-" * 50)
cur.close()
conn.close()
