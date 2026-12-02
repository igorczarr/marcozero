import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

for item_id in [3494, 3528]:
    cur.execute("SELECT id, title, original_author, description, item_type, tags, metadata_json FROM library_items WHERE id = %s", (item_id,))
    row = cur.fetchone()
    print(f"\nItem {item_id}:")
    print(f"Title: {row[1]}")
    print(f"Author: {row[2]}")
    print(f"Description: {row[3]}")
    print(f"Type: {row[4]}")
    print(f"Tags: {row[5]}")
    print(f"Source file: {row[6].get('source_file') if isinstance(row[6], dict) else 'none'}")
    print(f"Source folder: {row[6].get('source_folder') if isinstance(row[6], dict) else 'none'}")

with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print(f"\nCatalog index 90: title='{cat[90].get('title')}', source_file='{cat[90].get('metadata_json', {}).get('source_file') if isinstance(cat[90].get('metadata_json'), dict) else cat[90].get('source_file')}'")
print(f"Catalog index 124: title='{cat[124].get('title')}', source_file='{cat[124].get('metadata_json', {}).get('source_file') if isinstance(cat[124].get('metadata_json'), dict) else cat[124].get('source_file')}'")

conn.close()
