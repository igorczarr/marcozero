import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

# 1. Check letter 3524
cur.execute("SELECT id, title, item_type, length(body_text), json_array_length(tags), metadata_json->>'source_file' FROM library_items WHERE id = 3524")
row = cur.fetchone()
print(f"Letter 3524: id={row[0]}, title='{row[1]}', type={row[2]}, chars={row[3]}, tags={row[4]}, file={row[5]}")

# 2. Check study 36
cur.execute("""
    SELECT id, library_item_id, title, length(study_text), length(practical_implementation),
           jsonb_array_length(key_takeaways), jsonb_array_length(actionable_steps), jsonb_array_length(target_niches)
    FROM library_item_studies WHERE id = 36
""")
s_row = cur.fetchone()
print(f"Study 36: id={s_row[0]}, item_id={s_row[1]}, title='{s_row[2]}', study_chars={s_row[3]}, practical_chars={s_row[4]}, takeaways={s_row[5]}, steps={s_row[6]}, niches={s_row[7]}")

# 3. Check derivatives 3750-3754
cur.execute("SELECT id, title, item_type, length(body_text) FROM library_items WHERE id >= 3750 AND id <= 3754 ORDER BY id")
d_rows = cur.fetchall()
print("\nDerivatives in DB:")
for d in d_rows:
    print(f"  ID {d[0]}: {d[1]} | Type: {d[2]} | Chars: {d[3]}")

cur.close()
conn.close()

# 4. Check Catalogs
for cp in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
    with open(cp, 'r', encoding='utf-8') as f:
        cat = json.load(f)
    print(f"\nCatalog {cp}: total {len(cat)} items")
    item_120 = cat[120]
    print(f"  Index 120: id={item_120.get('id')}, title='{item_120.get('title')}'")
    derivs = [it for it in cat if it.get('id') in [3750, 3751, 3752, 3753, 3754]]
    print(f"  Found {len(derivs)} derivatives in catalog:")
    for it in derivs:
        print(f"    id={it.get('id')}, type={it.get('item_type')}, title='{it.get('title')}'")
