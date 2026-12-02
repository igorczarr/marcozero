import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

for idx in range(112, 126):
    if idx < len(cat):
        it = cat[idx]
        print(f"Index {idx}: id={it.get('id')}, title={it.get('title')}, source_file={it.get('metadata_json', {}).get('source_file') if isinstance(it.get('metadata_json'), dict) else 'none'}")

conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()
cur.execute("SELECT id, title, metadata_json->>'source_file' FROM library_items WHERE title ILIKE '%cold-sweat%' OR metadata_json::text ILIKE '%cold-sweat%'")
rows = cur.fetchall()
print(f"DB search for cold-sweat: {rows}")
conn.close()
