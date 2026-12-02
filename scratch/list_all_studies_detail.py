import json
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ['DATABASE_URL'])
cur = conn.cursor()

# Get all studies with id, title, study_num, letter_num
cur.execute("""
    SELECT s.id, s.title, s.metadata_json, li.id, li.title, li.metadata_json,
           length(coalesce(li.body_text,'')), length(coalesce(s.study_text,'')), length(coalesce(s.practical_implementation,''))
    FROM library_item_studies s
    JOIN library_items li ON s.library_item_id = li.id
    ORDER BY s.id ASC;
""")
rows = cur.fetchall()

print(f"Total studies in DB: {len(rows)}")

studies_detail = []
for r in rows:
    s_id, s_title, s_meta, li_id, li_title, li_meta, b_len, s_len, p_len = r
    s_meta_d = s_meta if isinstance(s_meta, dict) else (json.loads(s_meta) if s_meta else {})
    li_meta_d = li_meta if isinstance(li_meta, dict) else (json.loads(li_meta) if li_meta else {})
    
    studies_detail.append({
        "study_id": s_id,
        "item_id": li_id,
        "study_title": s_title,
        "item_title": li_title,
        "b_len": b_len,
        "s_len": s_len,
        "p_len": p_len,
        "s_meta": s_meta_d,
        "li_meta": li_meta_d
    })

cur.close()
conn.close()

with open('scratch/studies_detail.json', 'w', encoding='utf-8') as out:
    json.dump(studies_detail, out, indent=2, ensure_ascii=False)

for s in studies_detail:
    c_num = s['s_meta'].get('letter_number') or s['li_meta'].get('letter_number')
    st_num = s['s_meta'].get('study_number') or s['li_meta'].get('study_number')
    print(f"[ID {s['study_id']:2d}] Estudo {str(st_num):>2} | Carta {str(c_num):>2} | M1={s['b_len']:6d} | M2={s['s_len']:5d} | M3={s['p_len']:5d} | {s['study_title'][:60]}")
