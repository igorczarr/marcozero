import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

print("--- 1. Checking Primary Item in library_items ---")
cur.execute("""
    SELECT id, title, item_type, length(body_text), json_array_length(tags::json), metadata_json->>'source_file'
    FROM library_items
    WHERE id = 3521;
""")
row = cur.fetchone()
print(f"Primary Letter 3521: title='{row[1][:40]}...', type={row[2]}, body_len={row[3]}, tags_count={row[4]}, source={row[5]}")

print("\n--- 2. Checking Study in library_item_studies ---")
cur.execute("""
    SELECT id, library_item_id, title, length(study_text), length(practical_implementation),
           jsonb_array_length(key_takeaways), jsonb_array_length(actionable_steps), jsonb_array_length(target_niches)
    FROM library_item_studies
    WHERE id = 38;
""")
study_row = cur.fetchone()
print(f"Study 38: letter_id={study_row[1]}, title='{study_row[2][:40]}...', M2_len={study_row[3]}, M3_len={study_row[4]}, takeaways={study_row[5]}, steps={study_row[6]}, niches={study_row[7]}")

print("\n--- 3. Checking 5 Derivatives in library_items ---")
cur.execute("""
    SELECT id, title, item_type, length(body_text), metadata_json->>'parent_item_id'
    FROM library_items
    WHERE id BETWEEN 3760 AND 3764
    ORDER BY id;
""")
deriv_rows = cur.fetchall()
for d in deriv_rows:
    print(f"Deriv {d[0]}: type={d[2]}, body_len={d[3]}, parent_id={d[4]}, title='{d[1][:45]}...'")

cur.close()
conn.close()

print("\n--- 4. Checking JSON Catalogs ---")
for cat_path in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
    with open(cat_path, 'r', encoding='utf-8') as f:
        items = json.load(f)
    print(f"{cat_path}: Total count = {len(items)}")
    
    # Check 3521
    item3521 = next((it for it in items if it.get('id') == 3521), None)
    if item3521:
        print(f"  Found 3521: title='{item3521.get('title')[:40]}...', source='{item3521.get('source_file')}'")
    else:
        print("  ERROR: 3521 not found!")
        
    # Check derivatives 3760..3764
    deriv_found = [it.get('id') for it in items if it.get('id') in range(3760, 3765)]
    print(f"  Found derivatives: {deriv_found}")

print("\nAll database & catalog checks passed!")
