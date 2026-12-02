import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 1. Verify primary item 3528
cur.execute("SELECT id, title, original_author, item_type, length(body_text), tags, metadata_json FROM library_items WHERE id = 3528")
item_3528 = cur.fetchone()
print(f"Item 3528: ID={item_3528[0]}, Title='{item_3528[1]}', Author='{item_3528[2]}', Type='{item_3528[3]}', BodyLen={item_3528[4]}")
print(f"Tags: {item_3528[5]}")
print(f"Study ID in metadata: {item_3528[6].get('study_id')}, Has Study: {item_3528[6].get('has_study')}")

# 2. Verify study 44
cur.execute("SELECT id, library_item_id, title, length(study_text), length(practical_implementation), metadata_json FROM library_item_studies WHERE id = 44")
study_44 = cur.fetchone()
print(f"Study 44: ID={study_44[0]}, ItemID={study_44[1]}, Title='{study_44[2]}', StudyLen={study_44[3]}, PracticalLen={study_44[4]}")

# 3. Verify derivatives 3790-3794
cur.execute("SELECT id, title, item_type, length(body_text), metadata_json->>'parent_item_id', metadata_json->>'study_number' FROM library_items WHERE id BETWEEN 3790 AND 3794 ORDER BY id")
derivs = cur.fetchall()
for d in derivs:
    print(f"Deriv ID={d[0]}, Type='{d[2]}', BodyLen={d[3]}, ParentID={d[4]}, StudyNum={d[5]}, Title='{d[1]}'")

conn.close()

# 4. Verify Catalogs
for path in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
    with open(path, 'r', encoding='utf-8') as f:
        cat = json.load(f)
    print(f"\nCatalog {path}: Total Items = {len(cat)}")
    
    # Check index 124
    it124 = cat[124]
    print(f"Index 124: id={it124.get('id')}, title='{it124.get('title')}', study_id={it124.get('study_id')}, study_num={it124.get('study_number')}")
    assert it124.get('id') == 3528, f"Expected 3528 at index 124, got {it124.get('id')}"
    
    # Check derivatives in catalog
    deriv_ids = [3790, 3791, 3792, 3793, 3794]
    found_derivs = [it for it in cat if it.get('id') in deriv_ids]
    print(f"Found {len(found_derivs)} derivatives in catalog.")
    for fd in found_derivs:
        print(f" - Deriv {fd.get('id')}: type={fd.get('item_type')}, parent={fd.get('parent_item_id')}, title='{fd.get('title')}'")
    assert len(found_derivs) == 5, f"Expected 5 derivatives, found {len(found_derivs)}"
    
    # Check uniqueness of IDs
    all_ids = [it.get('id') for it in cat if it.get('id') is not None]
    assert len(all_ids) == len(set(all_ids)), "Duplicate IDs found in catalog!"
    print(f"Catalog {path} verified cleanly with zero errors!")

print("\nALL VERIFICATIONS PASSED!")
