import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

conn = psycopg2.connect(db_url)
cur = conn.cursor()

# 1. Fetch Primary Item 3495 from DB
cur.execute("""
    SELECT id, title, description, category, original_author, item_type, body_text, tags, metadata_json
    FROM library_items WHERE id = 3495;
""")
primary_row = cur.fetchone()
if not primary_row:
    raise ValueError("Primary item 3495 not found in DB!")

p_id, p_title, p_desc, p_cat, p_author, p_type, p_body, p_tags, p_meta = primary_row
if isinstance(p_tags, str):
    p_tags = json.loads(p_tags)
if isinstance(p_meta, str):
    p_meta = json.loads(p_meta)

# 2. Fetch Derivatives 3795..3799 from DB
cur.execute("""
    SELECT id, title, description, item_type, category, original_author, body_text, tags, metadata_json
    FROM library_items WHERE id IN (3795, 3796, 3797, 3798, 3799)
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

NICHE_LABEL = "Finanças & Macroeconomia / Resposta Direta / Análise Política"

for path in catalog_paths:
    print(f"\nProcessing {path}...")
    with open(path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    print(f"Catalog length: {len(catalog)}")
    
    # Locate index 91 (item 3495)
    idx_3495 = next(i for i, it in enumerate(catalog) if it.get('id') == 3495)
    print(f"Item 3495 found at index {idx_3495}")
    catalog[idx_3495]['title'] = p_title
    catalog[idx_3495]['description'] = p_desc
    catalog[idx_3495]['category'] = p_cat
    catalog[idx_3495]['author'] = p_author
    catalog[idx_3495]['original_author'] = p_author
    catalog[idx_3495]['item_type'] = p_type
    catalog[idx_3495]['niche'] = NICHE_LABEL
    catalog[idx_3495]['tags'] = p_tags
    catalog[idx_3495]['study_id'] = 45
    catalog[idx_3495]['is_active'] = True
    catalog[idx_3495]['full_text'] = p_body
    catalog[idx_3495]['metadata_json'] = p_meta
    
    # Locate and update derivatives 3795..3799
    for d_id, d_title, d_desc, d_type, d_cat, d_author, d_body, d_dtags, d_dmeta in derivative_rows:
        if isinstance(d_dtags, str):
            d_dtags = json.loads(d_dtags)
        if isinstance(d_dmeta, str):
            d_dmeta = json.loads(d_dmeta)
        
        d_idx = next((i for i, it in enumerate(catalog) if it.get('id') == d_id), None)
        if d_idx is not None:
            catalog[d_idx]['title'] = d_title
            catalog[d_idx]['description'] = d_desc
            catalog[d_idx]['item_type'] = d_type
            catalog[d_idx]['category'] = d_cat
            catalog[d_idx]['author'] = d_author
            catalog[d_idx]['original_author'] = d_author
            catalog[d_idx]['niche'] = NICHE_LABEL
            catalog[d_idx]['tags'] = d_dtags
            catalog[d_idx]['full_text'] = d_body
            catalog[d_idx]['is_active'] = True
            catalog[d_idx]['study_id'] = 45
            catalog[d_idx]['metadata_json'] = d_dmeta
            print(f"Updated derivative {d_id} at index {d_idx}")
        else:
            # If not in catalog, append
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
                "study_id": 45,
                "metadata_json": d_dmeta
            }
            catalog.append(d_item)
            print(f"Appended derivative {d_id}")
    
    print(f"Catalog length after sync: {len(catalog)}")
    assert len(catalog) == 501, f"Expected 501 items, got {len(catalog)}"
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    
    print(f"Successfully saved {path} with 501 items!")

print("\nCatalog synchronization for Study 64 (Carta 37) completed successfully!")
