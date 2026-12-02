import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ['DATABASE_URL'])
cur = conn.cursor()

cur.execute("""
    SELECT id, title, category, item_type 
    FROM library_items 
    WHERE title ILIKE '%cinco segredos%' 
       OR title ILIKE '%segredos financeiros%' 
       OR title ILIKE '%mais valiosos de 2017%'
       OR title ILIKE '%palavra do estrategista%';
""")
print("DB items matching:")
for r in cur.fetchall():
    print(" ", r)

cur.execute("SELECT MAX(id) FROM library_item_studies;")
print("Max study id:", cur.fetchone()[0])

cur.execute("SELECT MAX(id) FROM library_items;")
print("Max library_items id:", cur.fetchone()[0])

cur.close()
conn.close()

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print(f"\nCatalog total length: {len(cat)}")
print("Catalog matches:")
for i, it in enumerate(cat):
    title = it.get('title', '')
    if any(k in title.lower() for k in ['cinco segredos', 'segredos financeiros', '2017', 'palavra do estrategista']):
        print(f"  Index {i}: ID={it.get('id')}, Title={title}")
