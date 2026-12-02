import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

conn = psycopg2.connect(db_url)
cur = conn.cursor()

print("=== VERIFYING DATABASE (NEON POSTGRESQL) ===")

# 1. Primary Item 3484
cur.execute("""
    SELECT id, title, category, original_author, item_type, length(body_text), tags, metadata_json
    FROM library_items WHERE id = 3484;
""")
p_row = cur.fetchone()
assert p_row is not None, "Primary item 3484 not found!"
print(f"Primary Item 3484: {p_row[1]}")
print(f"  Author: {p_row[3]}, Type: {p_row[4]}, Body Length: {p_row[5]} chars")

# 2. Study 70
cur.execute("""
    SELECT id, library_item_id, title, length(study_text), length(practical_implementation),
           key_takeaways, actionable_steps, framework_breakdown, target_niches, metadata_json
    FROM library_item_studies WHERE id = 70;
""")
s_row = cur.fetchone()
assert s_row is not None, "Study 70 not found!"
assert s_row[1] == 3484, f"Study 70 linked to wrong item {s_row[1]}"
print(f"Study ID 70: {s_row[2]}")
print(f"  Linked to Item: {s_row[1]}")
print(f"  Study Text Length (Módulo 2): {s_row[3]} chars")
print(f"  Practical Implementation Length (Módulo 3): {s_row[4]} chars")
print(f"  Key Takeaways Count: {len(s_row[5])}")
print(f"  Actionable Steps Count: {len(s_row[6])}")

# 3. Derivatives 3920..3924
cur.execute("""
    SELECT id, item_type, title, length(body_text), metadata_json
    FROM library_items WHERE id IN (3920, 3921, 3922, 3923, 3924)
    ORDER BY id ASC;
""")
d_rows = cur.fetchall()
assert len(d_rows) == 5, f"Expected 5 derivatives, got {len(d_rows)}"
print("\nDerivatives Verified:")
for d in d_rows:
    meta = d[4] if isinstance(d[4], dict) else json.loads(d[4])
    assert meta.get('parent_item_id') == 3484
    assert meta.get('study_id') == 70
    print(f"  [{d[0]}] {d[1].upper()}: {d[2]} ({d[3]} chars)")

cur.close()
conn.close()

print("\n=== VERIFYING CATALOGS ===")
paths = [
    'output/swipefile_catalog.json',
    'frontend/public/data/swipefile_catalog.json'
]

for p in paths:
    with open(p, 'r', encoding='utf-8') as f:
        data = json.load(f)
    assert len(data) == 521, f"Catalog {p} length is {len(data)}, expected 521"
    
    # Check item 80
    it80 = data[80]
    assert it80['id'] == 3484
    assert it80['study_id'] == 70
    assert "CÓDIGO SECRETO" in it80['title'].upper()
    
    # Check derivatives
    d_ids = [it['id'] for it in data if it.get('id') in [3920, 3921, 3922, 3923, 3924]]
    assert len(d_ids) == 5, f"Missing derivatives in {p}: {d_ids}"
    print(f"Catalog {p}: OK! Total items: {len(data)}, Index 80: ID={it80['id']}, Derivatives 3920..3924 present.")

print("\nALL VERIFICATIONS PASSED SUCCESSFULLY!")
