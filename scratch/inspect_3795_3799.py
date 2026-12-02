import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ['DATABASE_URL'])
cur = conn.cursor()

cur.execute("""
    SELECT id, item_type, title, length(body_text), tags, metadata_json
    FROM library_items WHERE id BETWEEN 3795 AND 3799 ORDER BY id;
""")
rows = cur.fetchall()
for r in rows:
    print(f"ID {r[0]} | Type: {r[1]} | Len: {r[3]} | Title: {r[2]}")
    print(f"   Meta: {r[5]}")

cur.close()
conn.close()
