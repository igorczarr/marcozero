import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ['DATABASE_URL'])
cur = conn.cursor()

cur.execute("SELECT id, title, category, item_type, metadata_json, length(body_text) FROM library_items WHERE id = 3547;")
row = cur.fetchone()
print("Item 3547:", row)

cur.close()
conn.close()

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print("Catalog Index 143:", json.dumps(cat[143], indent=2, ensure_ascii=False))
