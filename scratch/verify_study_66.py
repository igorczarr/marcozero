import json
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

conn = psycopg2.connect(db_url)
cur = conn.cursor()

print("=== VERIFYING DATABASE (NEON POSTGRESQL) ===")

# 1. Primary Item 3547
cur.execute("""
    SELECT id, title, category, original_author, item_type, length(body_text), tags, metadata_json
    FROM library_items WHERE id = 3547;
""")
p_row = cur.fetchone()
assert p_row is not None, "Primary item 3547 not found!"
print(f"Primary Item 3547: {p_row[1]}")
print(f"  Author: {p_row[3]}, Type: {p_row[4]}, Body Length: {p_row[5]} chars")

# 2. Study 68
cur.execute("""
    SELECT id, library_item_id, title, length(study_text), length(practical_implementation),
           key_takeaways, actionable_steps, framework_breakdown, target_niches, metadata_json
    FROM library_item_studies WHERE id = 68;
""")
s_row = cur.fetchone()
assert s_row is not None, "Study 68 not found!"
assert s_row[1] == 3547, f"Study 68 linked to wrong item {s_row[1]}"
print(f"Study ID 68: {s_row[2]}")
print(f"  Linked to Item: {s_row[1]}")
print(f"  Study Text Length (Módulo 2): {s_row[3]} chars")
print(f"  Practical Implementation Length (Módulo 3): {s_row[4]} chars")
print(f"  Key Takeaways Count: {len(s_row[5])}")
print(f"  Actionable Steps Count: {len(s_row[6])}")

# 3. Derivatives 3910..3914
cur.execute("""
    SELECT id, item_type, title, length(body_text), metadata_json
    FROM library_items WHERE id IN (3910, 3911, 3912, 3913, 3914)
    ORDER BY id ASC;
""")
d_rows = cur.fetchall()
assert len(d_rows) == 5, f"Expected 5 derivatives, got {len(d_rows)}"
print("\nDerivatives Verified:")
for d in d_rows:
    meta = d[4] if isinstance(d[4], dict) else json.loads(d[4])
    assert meta.get('parent_item_id') == 3547
    assert meta.get('study_id') == 68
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
    assert len(data) == 511, f"Catalog {p} length is {len(data)}, expected 511"
    
    # Check item 143
    it143 = data[143]
    assert it143['id'] == 3547
    assert it143['study_id'] == 68
    assert "ALUGUEL" in it143['title'].upper()
    
    # Check derivatives
    d_ids = [it['id'] for it in data if it.get('id') in [3910, 3911, 3912, 3913, 3914]]
    assert len(d_ids) == 5, f"Missing derivatives in {p}: {d_ids}"
    print(f"Catalog {p}: OK! Total items: {len(data)}, Index 143: ID={it143['id']}, Derivatives 3910..3914 present.")

print("\nALL VERIFICATIONS PASSED SUCCESSFULLY!")
