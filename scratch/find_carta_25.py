import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

# Check catalog
with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

print(f"Total catalog items: {len(catalog)}")

found = []
for idx, it in enumerate(catalog):
    title = it.get('title', '')
    src = it.get('source_file', '')
    desc = it.get('description', '')
    text = f"{title} {src} {desc}".lower()
    if any(k in text for k in ['código secreto', 'codigo secreto', 'microcap', 'multiplicação de capital', 'aore3', 'all ore']):
        found.append((idx, it.get('id'), title, src))

print(f"Found {len(found)} matching items in catalog:")
for idx, item_id, title, src in found:
    print(f"  Index {idx}: ID={item_id} | Title='{title}' | Source='{src}'")

# Check DB
conn = psycopg2.connect(db_url)
cur = conn.cursor()

cur.execute("""
    SELECT id, title, item_type, original_author, length(body_text), is_active 
    FROM library_items 
    WHERE title ILIKE '%código secreto%' 
       OR title ILIKE '%codigo secreto%'
       OR title ILIKE '%microcap%'
       OR description ILIKE '%microcap%';
""")
print("\nMatching in library_items:")
for r in cur.fetchall():
    print(r)

cur.execute("SELECT max(id) FROM library_items;")
print(f"\nMax ID in library_items: {cur.fetchone()[0]}")

cur.execute("SELECT max(id) FROM library_item_studies;")
print(f"Max ID in library_item_studies: {cur.fetchone()[0]}")

cur.close()
conn.close()
