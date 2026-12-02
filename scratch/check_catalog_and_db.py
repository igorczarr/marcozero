import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

print("--- CATALOG INDEX 129 ---")
print(json.dumps(items[129], indent=2, ensure_ascii=False))

print("\n--- CATALOG INDEX 130 ---")
print(json.dumps(items[130], indent=2, ensure_ascii=False))

# Check in DB
conn = psycopg2.connect(db_url)
cur = conn.cursor()

cur.execute("SELECT id, title, type, author FROM library_items WHERE title ILIKE '%contrarian%' OR title ILIKE '%tática simples%' OR title ILIKE '%serious trader%';")
rows = cur.fetchall()
print("\n--- DB MATCHES IN library_items ---")
for r in rows:
    print(r)

cur.execute("SELECT max(id) FROM library_items;")
print(f"Max ID in library_items: {cur.fetchone()[0]}")

cur.execute("SELECT max(id) FROM library_item_studies;")
print(f"Max ID in library_item_studies: {cur.fetchone()[0]}")

cur.close()
conn.close()
