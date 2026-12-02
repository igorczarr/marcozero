import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

print("--- DB VERIFICATION ---")
# 1. Primary Item 3526
cur.execute("SELECT id, title, item_type, original_author, length(body_text), tags, metadata_json FROM library_items WHERE id = 3526")
p = cur.fetchone()
print(f"Primary Item 3526: ID={p[0]}, Title='{p[1]}', Type={p[2]}, Author='{p[3]}', BodyLen={p[4]}, TagsCount={len(p[5]) if p[5] else 0}")
print(f"  Metadata: has_study={p[6].get('has_study')}, study_id={p[6].get('study_id')}, source_file='{p[6].get('source_file')}'")

# 2. Study 39
cur.execute("SELECT id, library_item_id, title, length(study_text), length(practical_implementation), jsonb_array_length(actionable_steps), jsonb_array_length(key_takeaways), jsonb_array_length(target_niches) FROM library_item_studies WHERE id = 39")
s = cur.fetchone()
print(f"Study 39: ID={s[0]}, ItemID={s[1]}, Title='{s[2]}', M2Len={s[3]}, M3Len={s[4]}, Steps={s[5]}, Takeaways={s[6]}, Niches={s[7]}")

# 3. Derivatives 3765-3769
cur.execute("SELECT id, title, item_type, length(body_text), metadata_json->>'parent_item_id' FROM library_items WHERE id BETWEEN 3765 AND 3769 ORDER BY id")
d_rows = cur.fetchall()
print(f"Derivatives count: {len(d_rows)}")
for r in d_rows:
    print(f"  Deriv {r[0]}: Type={r[2]}, BodyLen={r[3]}, ParentID={r[4]}, Title='{r[1]}'")

# 4. Total DB counts
cur.execute("SELECT count(*) FROM library_items")
db_items_count = cur.fetchone()[0]
cur.execute("SELECT count(*) FROM library_item_studies")
db_studies_count = cur.fetchone()[0]
print(f"Total library_items: {db_items_count}, Total studies: {db_studies_count}")

conn.close()

print("\n--- CATALOG VERIFICATION ---")
for cat_path in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
    with open(cat_path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    print(f"{cat_path}: Total items = {len(catalog)}")
    c122 = catalog[122]
    print(f"  Index 122: ID={c122.get('id')}, Title='{c122.get('title')}', Type={c122.get('item_type')}, has_study={c122.get('has_study')}, study_id={c122.get('study_id')}")
    derivs = [it for it in catalog if it.get('id') in range(3765, 3770)]
    print(f"  Found {len(derivs)} derivatives in catalog: {[d.get('id') for d in derivs]}")

print("\nVerification successfully finished!")
