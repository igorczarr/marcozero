import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')
conn = psycopg2.connect(db_url)
cur = conn.cursor()

print("--- 1. VERIFYING PRIMARY ITEM 3537 ---")
cur.execute("SELECT id, title, item_type, original_author, length(body_text), tags, is_active FROM library_items WHERE id = 3537;")
row = cur.fetchone()
assert row is not None, "Primary item 3537 not found!"
print(f"ID: {row[0]}")
print(f"Title: {row[1]}")
print(f"Type: {row[2]}")
print(f"Author: {row[3]}")
print(f"Body length: {row[4]}")
print(f"Tags: {row[5]}")
print(f"Active: {row[6]}")
assert row[4] > 20000, "Body text too short!"
assert row[6] is True, "Item is not active!"
print("Primary item 3537 verified successfully.")

print("\n--- 2. VERIFYING STUDY 61 ---")
cur.execute("""
    SELECT id, library_item_id, title, length(study_text), length(practical_implementation),
           key_takeaways, actionable_steps, target_niches
    FROM library_item_studies
    WHERE id = 61;
""")
s_row = cur.fetchone()
assert s_row is not None, "Study 61 not found!"
print(f"Study ID: {s_row[0]}")
print(f"Library Item ID: {s_row[1]}")
print(f"Title: {s_row[2]}")
print(f"Study text length: {s_row[3]}")
print(f"Practical implementation length: {s_row[4]}")
print(f"Key takeaways count: {len(s_row[5])}")
print(f"Actionable steps count: {len(s_row[6])}")
print(f"Target niches: {s_row[7]}")
assert s_row[1] == 3537, "Study does not point to item 3537!"
assert s_row[3] > 10000, "Study text too short!"
assert s_row[4] > 10000, "Practical implementation too short!"
print("Study 61 verified successfully.")

print("\n--- 3. VERIFYING DERIVATIVES 3875..3879 ---")
cur.execute("""
    SELECT id, item_type, length(body_text), metadata_json, title
    FROM library_items
    WHERE id BETWEEN 3875 AND 3879
    ORDER BY id;
""")
d_rows = cur.fetchall()
assert len(d_rows) == 5, f"Expected 5 derivatives, found {len(d_rows)}"
expected_types = ['hook', 'carousel', 'ad', 'letter', 'script']
for idx, d in enumerate(d_rows):
    d_id, d_type, d_len, d_meta, d_title = d
    print(f"Derivative {d_id} | Type: {d_type:<10} | Body Len: {d_len:<6} | Parent: {d_meta.get('parent_item_id')} | Study: {d_meta.get('study_id')} | Title: {d_title[:45]}")
    assert d_type == expected_types[idx], f"Expected type {expected_types[idx]}, got {d_type}"
    assert d_meta.get('parent_item_id') == 3537, "Incorrect parent_item_id"
    assert d_meta.get('study_id') == 61, "Incorrect study_id"
    assert d_len > 1500, f"Derivative {d_id} body too short!"
print("Derivatives 3875..3879 verified successfully.")

cur.close()
conn.close()

print("\n--- 4. VERIFYING CATALOG JSON FILES ---")
for p in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
    with open(p, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"Path: {p} | Total count: {len(data)}")
    assert len(data) == 476, f"Expected 476 items in {p}, got {len(data)}"
    item_133 = data[133]
    assert item_133.get('id') == 3537, f"Item 133 id is {item_133.get('id')}"
    assert item_133.get('study_id') == 61, f"Item 133 study_id is {item_133.get('study_id')}"
    
    catalog_ids = {it.get('id') for it in data}
    for did in range(3875, 3880):
        assert did in catalog_ids, f"Derivative ID {did} missing from {p}"

print("\nALL VERIFICATIONS PASSED WITH ZERO ERRORS!")
