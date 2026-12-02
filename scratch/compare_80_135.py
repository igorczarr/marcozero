import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

print("--- CATALOG INDEX 80 ---")
print(json.dumps(catalog[80], indent=2, ensure_ascii=False))

print("\n--- CATALOG INDEX 135 ---")
print(json.dumps(catalog[135], indent=2, ensure_ascii=False))

conn = psycopg2.connect(db_url)
cur = conn.cursor()

cur.execute("SELECT id, title, source_url, original_author, length(body_text), left(body_text, 300) FROM library_items WHERE id IN (3484, 3539);")
for r in cur.fetchall():
    print(f"\nDB ID {r[0]}: Title='{r[1]}', Author='{r[3]}', Length={r[4]}")
    print(f"Sample: {r[5]}")

cur.close()
conn.close()
