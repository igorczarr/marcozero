import json
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')
conn = psycopg2.connect(db_url)
cur = conn.cursor()

# 1. Search DB for matching library_items
cur.execute("""
    SELECT id, title, item_type, original_author, metadata_json 
    FROM library_items 
    WHERE title ILIKE '%private placement%' 
       OR title ILIKE '%pre-ipo%' 
       OR original_author ILIKE '%guth%' 
       OR original_author ILIKE '%oxford club%'
       OR metadata_json::text ILIKE '%a-private-placement%'
""")
rows = cur.fetchall()
print("DB matches for private placement / pre-ipo / guth / oxford club:")
for r in rows:
    print(f"  ID={r[0]}, Title='{r[1]}', Type={r[2]}, Author='{r[3]}', MetaSource={r[4].get('source_file') if r[4] else None}")

# 2. Check catalog matches
with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

print(f"\nCatalog total items: {len(catalog)}")
cat_matches = []
for idx, it in enumerate(catalog):
    title = it.get('title', '')
    desc = it.get('description', '')
    author = it.get('author', '')
    meta_src = it.get('metadata_json', {}).get('source_file', '') if it.get('metadata_json') else ''
    if any(k in title.lower() or k in desc.lower() or k in author.lower() or k in meta_src.lower() for k in ['private placement', 'a-private-placement', 'guth', 'andrew gordon', 'startup investor']):
        cat_matches.append((idx, it.get('id'), title, it.get('item_type'), it.get('has_study')))

print("Catalog matches:", cat_matches)

# 3. Check latest study in DB
cur.execute("SELECT id, library_item_id, title FROM library_item_studies ORDER BY id DESC LIMIT 5")
print("\nLatest studies in DB:", cur.fetchall())

# 4. Check latest library_items in DB
cur.execute("SELECT id, title, item_type FROM library_items ORDER BY id DESC LIMIT 10")
print("\nLatest items in DB:", cur.fetchall())

conn.close()
