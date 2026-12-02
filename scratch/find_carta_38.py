import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ['DATABASE_URL'])
cur = conn.cursor()

keywords = ['calendário', 'calendario', 'mágico', 'magico', 'luiz rogé', 'luiz roge', 'high yield']
query = "SELECT id, title, item_type, category, original_author FROM library_items WHERE " + " OR ".join([f"title ILIKE '%{k}%'" for k in keywords])
cur.execute(query)
rows = cur.fetchall()
print("DB matches for keywords:")
for r in rows:
    print(r)

cur.execute("SELECT MAX(id) FROM library_items;")
max_item_id = cur.fetchone()[0]
cur.execute("SELECT MAX(id) FROM library_item_studies;")
max_study_id = cur.fetchone()[0]
print(f"\nMax library_items ID: {max_item_id}")
print(f"Max library_item_studies ID: {max_study_id}")

cur.close()
conn.close()

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print(f"\nTotal items in catalog: {len(cat)}")
for idx, it in enumerate(cat):
    title = str(it.get('title', ''))
    if any(k in title.lower() for k in keywords):
        print(f"Catalog match: Index {idx}, ID={it.get('id')}, Title={title}")
