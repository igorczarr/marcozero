import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ['DATABASE_URL'])
cur = conn.cursor()

cur.execute("SELECT id, title, category, item_type, metadata_json, length(body_text) FROM library_items WHERE id = 3490;")
row = cur.fetchone()
print("Item 3490:", row[:4], "Body len:", row[5])
print("Metadata:", json.dumps(row[4], indent=2, ensure_ascii=False) if isinstance(row[4], dict) else row[4])

cur.close()
conn.close()

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print("\nCatalog Index 86 preview:")
it86 = cat[86]
print("ID:", it86.get('id'), "Title:", it86.get('title'), "Category:", it86.get('category'))
print("Source file:", it86.get('source_file'))
