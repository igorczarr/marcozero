import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

cur.execute("SELECT id, title, item_type, length(body_text), original_author, metadata_json FROM library_items WHERE id = 3524")
row = cur.fetchone()
print(f"Row 3524:")
print(f"  Title: {row[1]}")
print(f"  Type: {row[2]}")
print(f"  Body length: {row[3]}")
print(f"  Author: {row[4]}")
print(f"  Meta: {json.dumps(row[5], indent=2, ensure_ascii=False)}")

cur.execute("SELECT MAX(id) FROM library_item_studies")
max_study_id = cur.fetchone()[0]
print(f"Max study ID: {max_study_id}")

cur.execute("SELECT MAX(id) FROM library_items")
max_item_id = cur.fetchone()[0]
print(f"Max library_item ID: {max_item_id}")

cur.close()
conn.close()

# Check catalog
with open('output/swipefile_catalog.json', 'r', encoding='utf-8') as f:
    cat = json.load(f)

print(f"\nTotal items in output/swipefile_catalog.json: {len(cat)}")
for i, item in enumerate(cat):
    if item.get('id') == 3524 or 'Revelada Minha Carteira Pessoal' in item.get('title', ''):
        print(f"Found in catalog at index {i}:")
        print(f"  ID: {item.get('id')}")
        print(f"  Title: {item.get('title')}")
        print(f"  Source: {item.get('source_file')}")
        break
