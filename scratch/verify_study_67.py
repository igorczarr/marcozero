import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

conn = psycopg2.connect(db_url)
cur = conn.cursor()

print("=== VERIFYING DATABASE (NEON POSTGRESQL) ===")

# 1. Primary Item 3490
cur.execute("""
    SELECT id, title, category, original_author, item_type, length(body_text), tags, metadata_json
    FROM library_items WHERE id = 3490;
""")
p_row = cur.fetchone()
assert p_row is not None, "Primary item 3490 not found!"
print(f"Primary Item 3490: {p_row[1]}")
print(f"  Author: {p_row[3]}, Type: {p_row[4]}, Body Length: {p_row[5]} chars")

# 2. Study 69
cur.execute("""
    SELECT id, library_item_id, title, length(study_text), length(practical_implementation),
           key_takeaways, actionable_steps, framework_breakdown, target_niches, metadata_json
    FROM library_item_studies WHERE id = 69;
""")
s_row = cur.fetchone()
assert s_row is not None, "Study 69 not found!"
assert s_row[1] == 3490, f"Study 69 linked to wrong item {s_row[1]}"
print(f"Study ID 69: {s_row[2]}")
print(f"  Linked to Item: {s_row[1]}")
print(f"  Study Text Length (Módulo 2): {s_row[3]} chars")
print(f"  Practical Implementation Length (Módulo 3): {s_row[4]} chars")
print(f"  Key Takeaways Count: {len(s_row[5])}")
print(f"  Actionable Steps Count: {len(s_row[6])}")

# 3. Derivatives 3915..3919
cur.execute("""
    SELECT id, item_type, title, length(body_text), metadata_json
    FROM library_items WHERE id IN (3915, 3916, 3917, 3918, 3919)
    ORDER BY id ASC;
""")
d_rows = cur.fetchall()
assert len(d_rows) == 5, f"Expected 5 derivatives, got {len(d_rows)}"
print("\nDerivatives Verified:")
for d in d_rows:
    meta = d[4] if isinstance(d[4], dict) else json.loads(d[4])
    assert meta.get('parent_item_id') == 3490
    assert meta.get('study_id') == 69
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
    assert len(data) == 516, f"Catalog {p} length is {len(data)}, expected 516"
    
    # Check item 86
    it86 = data[86]
    assert it86['id'] == 3490
    assert it86['study_id'] == 69
    assert "SEM DINHEIRO" in it86['title'].upper()
    
    # Check derivatives
    d_ids = [it['id'] for it in data if it.get('id') in [3915, 3916, 3917, 3918, 3919]]
    assert len(d_ids) == 5, f"Missing derivatives in {p}: {d_ids}"
    print(f"Catalog {p}: OK! Total items: {len(data)}, Index 86: ID={it86['id']}, Derivatives 3915..3919 present.")

print("\nALL VERIFICATIONS PASSED SUCCESSFULLY!")
