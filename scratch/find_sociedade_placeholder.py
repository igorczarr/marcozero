import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# Check catalog files
catalog_path = r'output\swipefile_catalog.json'
with open(catalog_path, 'r', encoding='utf-8') as f:
    catalog = json.load(f)

print(f"Total catalog items: {len(catalog)}")
matches = []
for idx, item in enumerate(catalog):
    title = item.get('title', '')
    desc = item.get('description', '')
    src = item.get('source_file', '')
    id_val = item.get('id', '')
    text_to_search = f"{title} {desc} {src} {id_val}".lower()
    if any(k in text_to_search for k in ['convite', 'sociedade', 'grupo privado', '3. convite']):
        matches.append((idx, item))

print(f"Found {len(matches)} matching items in catalog:")
for idx, m in matches:
    print(f"Index {idx}: ID={m.get('id')}, title='{m.get('title')}', source_file='{m.get('source_file')}', item_type='{m.get('item_type')}'")

# Check DB
db_url = os.environ.get('DATABASE_URL')
if not db_url:
    print("No DATABASE_URL found!")
else:
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    cur.execute("""
        SELECT id, title, item_type, description, metadata_json->>'source_file'
        FROM library_items
        WHERE lower(title) LIKE '%convite%' 
           OR lower(title) LIKE '%sociedade%'
           OR lower(description) LIKE '%grupo privado%'
           OR metadata_json->>'source_file' LIKE '%Convite%'
    """)
    rows = cur.fetchall()
    print(f"\nDB library_items matches: {len(rows)}")
    for r in rows:
        print(f"DB Row: ID={r[0]}, type={r[2]}, title='{r[1]}', src='{r[4]}'")
        
    cur.execute("SELECT max(id) FROM library_item_studies;")
    max_study = cur.fetchone()[0]
    print(f"Max library_item_studies id: {max_study}")

    cur.execute("SELECT max(id) FROM library_items;")
    max_item = cur.fetchone()[0]
    print(f"Max library_items id: {max_item}")
    
    conn.close()
