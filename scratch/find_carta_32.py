import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print(f"Current catalog length: {len(cat)}")

for idx, item in enumerate(cat):
    title = item.get('title', '')
    if 'crisis' in title.lower() or '4ft' in title.lower() or item.get('id') == 3545:
        print(f"Index: {idx} | ID: {item.get('id')} | Title: {title}")

conn = psycopg2.connect(db_url)
cur = conn.cursor()
cur.execute("SELECT id, title, original_author, item_type FROM library_items WHERE id = 3545;")
row = cur.fetchone()
print(f"DB Row for 3545: {row}")

cur.execute("SELECT MAX(id) FROM library_item_studies;")
max_study_id = cur.fetchone()[0]
print(f"Max Study ID: {max_study_id}")

cur.execute("SELECT MAX(id) FROM library_items;")
max_item_id = cur.fetchone()[0]
print(f"Max Item ID: {max_item_id}")

cur.close()
conn.close()
