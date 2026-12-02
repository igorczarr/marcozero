import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

print("--- 1. VERIFYING PRIMARY ITEM 3540 ---")
cur.execute("""
    SELECT id, title, item_type, original_author, length(body_text), tags, metadata_json, is_active
    FROM library_items WHERE id = 3540;
""")
item = cur.fetchone()
assert item is not None, "Item 3540 not found in DB!"
print(f"ID: {item[0]}")
print(f"Title: {item[1]}")
print(f"Type: {item[2]}")
print(f"Author: {item[3]}")
print(f"Body length: {item[4]}")
print(f"Tags: {item[5]}")
print(f"Active: {item[7]}")
meta_3540 = item[6]
assert meta_3540.get('study_id') == 50, "metadata_json.study_id != 50"
assert meta_3540.get('derivative_ids') == [3820, 3821, 3822, 3823, 3824], "derivative_ids mismatch"
print("Primary item 3540 verified successfully.")

print("\n--- 2. VERIFYING STUDY 50 ---")
cur.execute("""
    SELECT id, library_item_id, title, length(study_text), length(practical_implementation),
           jsonb_array_length(key_takeaways), jsonb_array_length(actionable_steps),
           target_niches, metadata_json
    FROM library_item_studies WHERE id = 50;
""")
study = cur.fetchone()
assert study is not None, "Study 50 not found in DB!"
print(f"Study ID: {study[0]}")
print(f"Library Item ID: {study[1]}")
print(f"Title: {study[2]}")
print(f"Study text length: {study[3]}")
print(f"Practical implementation length: {study[4]}")
print(f"Key takeaways count: {study[5]}")
print(f"Actionable steps count: {study[6]}")
print(f"Target niches: {study[7]}")
print("Study 50 verified successfully.")

print("\n--- 3. VERIFYING DERIVATIVES 3820..3824 ---")
cur.execute("""
    SELECT id, item_type, title, length(body_text), metadata_json->>'parent_item_id', metadata_json->>'study_id'
    FROM library_items WHERE id BETWEEN 3820 AND 3824 ORDER BY id;
""")
rows = cur.fetchall()
assert len(rows) == 5, f"Expected 5 derivatives, got {len(rows)}"
for r in rows:
    print(f"Derivative {r[0]} | Type: {r[1]:<10} | Body Len: {r[3]:<6} | Parent: {r[4]} | Study: {r[5]} | Title: {r[2][:50]}")
    assert int(r[4]) == 3540, f"Parent ID mismatch for {r[0]}"
    assert int(r[5]) == 50, f"Study ID mismatch for {r[0]}"
print("Derivatives 3820..3824 verified successfully.")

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
    assert len(cat) == 421, f"Expected 421 items in {p}, got {len(cat)}"
    
    # Check item 3540
    item_3540 = next((x for x in cat if x.get('id') == 3540), None)
    assert item_3540 is not None, f"Item 3540 not found in {p}"
    assert item_3540.get('study_id') == 50
    assert item_3540.get('derivative_ids') == [3820, 3821, 3822, 3823, 3824]
    
    # Check 3820..3824
    for did in [3820, 3821, 3822, 3823, 3824]:
        d = next((x for x in cat if x.get('id') == did), None)
        assert d is not None, f"Derivative {did} not found in {p}"
        assert d.get('parent_item_id') == 3540, f"Parent ID mismatch for {did} in {p}"

print("\nALL VERIFICATIONS PASSED WITH ZERO ERRORS!")
