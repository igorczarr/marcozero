import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

conn = psycopg2.connect(db_url)
cur = conn.cursor()

# Get all studies ordered by id
cur.execute("""
    SELECT s.id, s.library_item_id, s.title, 
           s.study_text,
           s.practical_implementation,
           s.metadata_json,
           li.title as item_title,
           li.body_text,
           li.metadata_json as item_meta
    FROM library_item_studies s
    JOIN library_items li ON s.library_item_id = li.id
    ORDER BY s.id ASC;
""")
studies = cur.fetchall()

print(f"Total studies in DB: {len(studies)}")

audit_results = []

for row in studies:
    s_id, li_id, s_title, study_text, practical_text, s_meta, li_title, body_text, li_meta = row
    
    study_text = study_text or ""
    practical_text = practical_text or ""
    body_text = body_text or ""
    
    s_meta_dict = s_meta if isinstance(s_meta, dict) else (json.loads(s_meta) if s_meta else {})
    li_meta_dict = li_meta if isinstance(li_meta, dict) else (json.loads(li_meta) if li_meta else {})
    
    letter_num = s_meta_dict.get('letter_number') or li_meta_dict.get('letter_number')
    study_num = s_meta_dict.get('study_number') or li_meta_dict.get('study_number')
    
    # Check markers
    has_m1 = ("MÓDULO 1" in body_text.upper()) or ("TRANSCRIÇÃO" in body_text.upper()) or ("TRADUÇÃO" in body_text.upper())
    has_m2 = ("MÓDULO 2" in study_text.upper()) or ("DEBRIEFING" in study_text.upper()) or (len(study_text) > 1000)
    has_m3 = ("MÓDULO 3" in practical_text.upper()) or ("APLICAÇÃO" in practical_text.upper()) or ("TEMPLATES" in practical_text.upper()) or (len(practical_text) > 1000)
    
    audit_results.append({
        "study_id": s_id,
        "item_id": li_id,
        "study_num": study_num,
        "letter_num": letter_num,
        "study_title": s_title,
        "item_title": li_title,
        "body_len": len(body_text),
        "study_len": len(study_text),
        "practical_len": len(practical_text),
        "has_m1": has_m1,
        "has_m2": has_m2,
        "has_m3": has_m3,
        "m1_marker": "MÓDULO 1" in body_text.upper(),
        "m2_marker": "MÓDULO 2" in study_text.upper(),
        "m3_marker": "MÓDULO 3" in practical_text.upper(),
        "s_meta": s_meta_dict
    })

cur.close()
conn.close()

with open('scratch/audit_studies.json', 'w', encoding='utf-8') as f:
    json.dump(audit_results, f, indent=2, ensure_ascii=False)

print("Saved audit to scratch/audit_studies.json")
