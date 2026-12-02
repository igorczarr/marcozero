import json
from database.connection import engine
from sqlalchemy import text

with engine.connect() as conn:
    print('=== DATABASE VERIFICATION ===')
    r3421 = conn.execute(text('SELECT id, title, category, item_type, original_author, length(body_text), tags, metadata_json FROM library_items WHERE id = 3421')).fetchone()
    print('Item 3421:', r3421[0], r3421[1], r3421[2], r3421[3], r3421[4], f'body_len={r3421[5]}')
    print('Tags 3421:', r3421[6])
    
    study = conn.execute(text('SELECT id, title, length(study_text), length(practical_implementation), json_array_length(key_takeaways::json), json_array_length(actionable_steps::json), json_array_length(target_niches::json) FROM library_item_studies WHERE library_item_id = 3421')).fetchone()
    print('Study 3421:', study)
    
    derivatives = conn.execute(text('SELECT id, title, category, item_type, length(body_text) FROM library_items WHERE id >= 3690 AND id <= 3694 ORDER BY id')).fetchall()
    print('\nDerivatives in DB:')
    for d in derivatives:
        print(f'  ID {d[0]}: {d[1]} | {d[2]} ({d[3]}) | len={d[4]}')

print('\n=== CATALOG VERIFICATION ===')
for path in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
    with open(path, 'r', encoding='utf-8') as f:
        cat = json.load(f)
    print(f'{path}: {len(cat)} items total.')
    item_17 = cat[17]
    print(f'  Index 17: id={item_17.get("id")}, title={item_17.get("title")}, full_text_len={len(item_17.get("full_text", ""))}, study_len={len(item_17.get("commented_study", ""))}')
    last_5 = [x.get('id') for x in cat[-5:]]
    print(f'  Last 5 IDs: {last_5}')
