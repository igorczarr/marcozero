import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

conn = psycopg2.connect(db_url)
cur = conn.cursor()

# 1. Fetch Primary Item 3548 from DB
cur.execute("""
    SELECT id, title, description, category, original_author, item_type, body_text, tags, metadata_json
    FROM library_items WHERE id = 3548;
""")
primary_row = cur.fetchone()
if not primary_row:
    raise ValueError("Primary item 3548 not found in DB!")

p_id, p_title, p_desc, p_cat, p_author, p_type, p_body, p_tags, p_meta = primary_row
if isinstance(p_tags, str):
    p_tags = json.loads(p_tags)
if isinstance(p_meta, str):
    p_meta = json.loads(p_meta)

# 2. Fetch Derivatives 3890..3894 from DB
cur.execute("""
    SELECT id, title, description, item_type, category, original_author, body_text, tags, metadata_json
    FROM library_items WHERE id IN (3890, 3891, 3892, 3893, 3894)
    ORDER BY id ASC;
""")
derivative_rows = cur.fetchall()
if len(derivative_rows) != 5:
    raise ValueError(f"Expected 5 derivatives, found {len(derivative_rows)}")

cur.close()
conn.close()

catalog_paths = [
    'output/swipefile_catalog.json',
    'frontend/public/data/swipefile_catalog.json'
]

NICHE_LABEL = "Finanças Pessoais / Planejamento Imobiliário / Desendividamento e Investimentos"

for path in catalog_paths:
    print(f"\nProcessing {path}...")
    with open(path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    print(f"Original catalog length: {len(catalog)}")
    
    # Locate index 144 or matching item
    target_idx = 144
    item_at_144 = catalog[target_idx]
    print(f"Item at 144 before: ID={item_at_144.get('id')}, Title={item_at_144.get('title')}")
    
    if "NÃO PAGUE" not in item_at_144.get('title', '').upper() and item_at_144.get('id') != 3548:
        raise ValueError(f"Unexpected item at index 144: {item_at_144}")
    
    # Update item 144
    catalog[target_idx]['id'] = p_id
    catalog[target_idx]['title'] = p_title
    catalog[target_idx]['description'] = p_desc
    catalog[target_idx]['category'] = p_cat
    catalog[target_idx]['author'] = p_author
    catalog[target_idx]['original_author'] = p_author
    catalog[target_idx]['item_type'] = p_type
    catalog[target_idx]['niche'] = NICHE_LABEL
    catalog[target_idx]['tags'] = p_tags
    catalog[target_idx]['study_id'] = 64
    catalog[target_idx]['is_active'] = True
    catalog[target_idx]['full_text'] = p_body
    catalog[target_idx]['metadata_json'] = p_meta
    
    # Remove any previous derivatives 3890..3894 if present
    catalog = [it for it in catalog if it.get('id') not in [3890, 3891, 3892, 3893, 3894]]
    
    # Append the 5 new derivative items
    for d_id, d_title, d_desc, d_type, d_cat, d_author, d_body, d_dtags, d_dmeta in derivative_rows:
        if isinstance(d_dtags, str):
            d_dtags = json.loads(d_dtags)
        if isinstance(d_dmeta, str):
            d_dmeta = json.loads(d_dmeta)
        
        d_item = {
            "id": d_id,
            "title": d_title,
            "description": d_desc,
            "item_type": d_type,
            "category": d_cat,
            "author": d_author,
            "original_author": d_author,
            "niche": NICHE_LABEL,
            "tags": d_dtags,
            "full_text": d_body,
            "is_active": True,
            "study_id": 64,
            "metadata_json": d_dmeta
        }
        catalog.append(d_item)
    
    print(f"New catalog length: {len(catalog)}")
    assert len(catalog) == 491, f"Expected 491 items, got {len(catalog)}"
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    
    print(f"Successfully saved {path} with 491 items!")

print("\nCatalog synchronization for Study 61 completed successfully!")
