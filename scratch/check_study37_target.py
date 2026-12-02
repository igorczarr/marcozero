import json
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')
conn = psycopg2.connect(db_url)
cur = conn.cursor()

# Check catalog
with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

print(f"Catalog length: {len(catalog)}")
matches = []
for idx, it in enumerate(catalog):
    title = it.get('title', '')
    desc = it.get('description', '')
    author = it.get('author', '')
    if any(k in title.lower() or k in desc.lower() or k in author.lower() for k in ['venture', 'partners', 'michael robinson', 'radical technology']):
        matches.append((idx, it.get('id'), title, it.get('item_type'), it.get('has_study')))

print("Catalog matches:", matches)

# Check DB
cur.execute("SELECT id, title, item_type, original_author, metadata_json FROM library_items WHERE title ILIKE '%venture%' OR title ILIKE '%partners%' OR original_author ILIKE '%robinson%'")
db_rows = cur.fetchall()
print("DB matches for venture/partners/robinson:")
for r in db_rows:
    print(f"  ID={r[0]}, Title='{r[1]}', Type={r[2]}, Author='{r[3]}', MetaSource={r[4].get('source_file') if r[4] else None}")

# Check latest studies
cur.execute("SELECT id, library_item_id, title FROM library_item_studies ORDER BY id DESC LIMIT 5")
print("Latest studies in DB:", cur.fetchall())

# Check latest library_items
cur.execute("SELECT id, title, item_type FROM library_items ORDER BY id DESC LIMIT 10")
print("Latest items in DB:", cur.fetchall())

conn.close()
