import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

print("--- 1. VERIFYING PRIMARY ITEM 3531 ---")
cur.execute("""
    SELECT id, title, item_type, original_author, length(body_text), tags, metadata_json, is_active
    FROM library_items WHERE id = 3531;
""")
item = cur.fetchone()
assert item is not None, "Item 3531 not found in DB!"
print(f"ID: {item[0]}")
print(f"Title: {item[1]}")
print(f"Type: {item[2]}")
print(f"Author: {item[3]}")
print(f"Body length: {item[4]}")
print(f"Tags: {item[5]}")
print(f"Active: {item[7]}")
meta_3531 = item[6]
assert meta_3531.get('study_id') == 51, "metadata_json.study_id != 51"
assert meta_3531.get('derivative_ids') == [3825, 3826, 3827, 3828, 3829], "derivative_ids mismatch"
print("Primary item 3531 verified successfully.")

print("\n--- 2. VERIFYING STUDY 51 ---")
cur.execute("""
    SELECT id, library_item_id, title, length(study_text), length(practical_implementation),
           jsonb_array_length(key_takeaways), jsonb_array_length(actionable_steps),
           target_niches, metadata_json
    FROM library_item_studies WHERE id = 51;
""")
study = cur.fetchone()
assert study is not None, "Study 51 not found in DB!"
print(f"Study ID: {study[0]}")
print(f"Library Item ID: {study[1]}")
print(f"Title: {study[2]}")
print(f"Study text length: {study[3]}")
print(f"Practical implementation length: {study[4]}")
print(f"Key takeaways count: {study[5]}")
print(f"Actionable steps count: {study[6]}")
print(f"Target niches: {study[7]}")
print("Study 51 verified successfully.")

print("\n--- 3. VERIFYING DERIVATIVES 3825..3829 ---")
cur.execute("""
    SELECT id, item_type, title, length(body_text), metadata_json->>'parent_item_id', metadata_json->>'study_id'
    FROM library_items WHERE id BETWEEN 3825 AND 3829 ORDER BY id;
""")
rows = cur.fetchall()
assert len(rows) == 5, f"Expected 5 derivatives, got {len(rows)}"
for r in rows:
    print(f"Derivative {r[0]} | Type: {r[1]:<10} | Body Len: {r[3]:<6} | Parent: {r[4]} | Study: {r[5]} | Title: {r[2][:50]}")
    assert int(r[4]) == 3531, f"Parent ID mismatch for {r[0]}"
    assert int(r[5]) == 51, f"Study ID mismatch for {r[0]}"
print("Derivatives 3825..3829 verified successfully.")

conn.close()

print("\n--- 4. VERIFYING CATALOG JSON FILES ---")
catalog_paths = [
    r'output\swipefile_catalog.json',
    r'frontend\public\data\swipefile_catalog.json'
]

for p in catalog_paths:
    with open(p, 'r', encoding='utf-8') as f:
        cat = json.load(f)
    print(f"Path: {p} | Total count: {len(cat)}")
    assert len(cat) == 426, f"Expected 426 items in {p}, got {len(cat)}"
    
    # Check item 3531
    item_3531 = next((x for x in cat if x.get('id') == 3531), None)
    assert item_3531 is not None, f"Item 3531 not found in {p}"
    assert item_3531.get('study_id') == 51
    assert item_3531.get('derivative_ids') == [3825, 3826, 3827, 3828, 3829]
    
    # Check 3825..3829
    for did in [3825, 3826, 3827, 3828, 3829]:
        d = next((x for x in cat if x.get('id') == did), None)
        assert d is not None, f"Derivative {did} not found in {p}"
        assert d.get('parent_item_id') == 3531, f"Parent ID mismatch for {did} in {p}"

print("\nALL VERIFICATIONS PASSED WITH ZERO ERRORS!")
