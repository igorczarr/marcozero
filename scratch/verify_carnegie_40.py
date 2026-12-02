import json
import sys
from database.connection import engine
from sqlalchemy import text

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with engine.connect() as conn:
    print("=== DATABASE VERIFICATION ===")
    r3422 = conn.execute(text("SELECT id, title, category, item_type, original_author, length(body_text), tags, metadata_json FROM library_items WHERE id = 3422")).fetchone()
    print("Item 3422:", r3422[0], r3422[1], r3422[2], r3422[3], r3422[4], f"body_len={r3422[5]}")
    print("Tags 3422:", r3422[6])
    
    study = conn.execute(text("""
        SELECT id, title, length(study_text), length(practical_implementation),
               json_array_length(key_takeaways::json),
               json_array_length(actionable_steps::json),
               json_array_length(target_niches::json)
        FROM library_item_studies WHERE library_item_id = 3422
    """)).fetchone()
    print("Study 3422:", study)
    
    derivatives = conn.execute(text("""
        SELECT id, title, category, item_type, length(body_text)
        FROM library_items WHERE id >= 3715 AND id <= 3719 ORDER BY id
    """)).fetchall()
    print("\nDerivatives in DB:")
    for d in derivatives:
        print(f"  ID {d[0]}: {d[1]} | {d[2]} ({d[3]}) | len={d[4]}")

print("\n=== CATALOG VERIFICATION ===")
for path in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
    with open(path, 'r', encoding='utf-8') as f:
        cat = json.load(f)
    print(f"{path}: {len(cat)} items total.")
    item_18 = cat[18]
    print(f"  Index 18: id={item_18.get('id')}, title={item_18.get('title')}, full_text_len={len(item_18.get('full_text', ''))}, study_len={len(item_18.get('commented_study', ''))}, practical_len={len(item_18.get('practical_implementation', ''))}")
    last_5 = [x.get('id') for x in cat[-5:]]
    print(f"  Last 5 IDs: {last_5}")
