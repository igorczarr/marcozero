import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print(f"Current catalog length: {len(cat)}")

matches = []
for idx, item in enumerate(cat):
    title = item.get('title', '')
    if any(k in title.lower() for k in ['desperate', 'drug', 'passport', 'tinnitus', 'ward', 'money map']):
        matches.append((idx, item.get('id'), title))

print("Catalog matches:")
for m in matches[:10]:
    print(m)

conn = psycopg2.connect(db_url)
cur = conn.cursor()

cur.execute("SELECT id, title FROM library_items WHERE title ILIKE '%desperate%' OR title ILIKE '%passport%' OR title ILIKE '%tinnitus%' OR title ILIKE '%drug%' ORDER BY id;")
db_matches = cur.fetchall()
print("\nDB matches:")
for m in db_matches:
    print(m)

cur.execute("SELECT MAX(id) FROM library_item_studies;")
max_study_id = cur.fetchone()[0]
print(f"\nMax Study ID: {max_study_id}")

cur.execute("SELECT MAX(id) FROM library_items;")
max_item_id = cur.fetchone()[0]
print(f"Max Item ID: {max_item_id}")

cur.close()
conn.close()
