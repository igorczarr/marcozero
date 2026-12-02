import os
import json
import psycopg2
import re
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

conn = psycopg2.connect(db_url)
cur = conn.cursor()

# Query all studies with their titles, study_text, practical_implementation, and linked item body_text
cur.execute("""
    SELECT s.id, s.library_item_id, s.title, s.study_text, s.practical_implementation, s.metadata_json,
           li.title, li.body_text, li.metadata_json
    FROM library_item_studies s
    JOIN library_items li ON s.library_item_id = li.id
    ORDER BY s.id ASC;
""")
rows = cur.fetchall()

print(f"Total rows: {len(rows)}")

# Also look at user uploaded docx files or transcript to see which letters exist
carta_map = {}

for r in rows:
    s_id, li_id, s_title, s_text, p_text, s_meta, li_title, b_text, li_meta = r
    s_text = s_text or ""
    p_text = p_text or ""
    b_text = b_text or ""
    
    # Check for Carta number in titles or text
    combined_text = f"{s_title} {li_title} {b_text[:500]} {s_text[:500]}"
    match = re.search(r'CARTA\s+(\d+)', combined_text, re.IGNORECASE)
    carta_num = int(match.group(1)) if match else None
    
    # Also check Estudo number
    match_estudo = re.search(r'ESTUDO\s+(\d+)', s_title, re.IGNORECASE)
    estudo_num = int(match_estudo.group(1)) if match_estudo else None
    
    # Check structure
    has_m1 = "MÓDULO 1" in b_text.upper() or "MODULO 1" in b_text.upper() or "TRANSCRIÇÃO" in b_text.upper() or "TRADUÇÃO" in b_text.upper()
    has_m2 = "MÓDULO 2" in s_text.upper() or "MODULO 2" in s_text.upper() or "DEBRIEFING" in s_text.upper()
    has_m3 = "MÓDULO 3" in p_text.upper() or "MODULO 3" in p_text.upper() or "APLICAÇÃO" in p_text.upper() or "TEMPLATES" in p_text.upper() or "DESDOBRAMENTOS" in p_text.upper()
    
    carta_map[s_id] = {
        "study_id": s_id,
        "item_id": li_id,
        "carta_num": carta_num,
        "estudo_num": estudo_num,
        "study_title": s_title,
        "item_title": li_title,
        "b_len": len(b_text),
        "s_len": len(s_text),
        "p_len": len(p_text),
        "has_m1": has_m1,
        "has_m2": has_m2,
        "has_m3": has_m3,
        "m1_marker": "MÓDULO 1" in b_text.upper(),
        "m2_marker": "MÓDULO 2" in s_text.upper(),
        "m3_marker": "MÓDULO 3" in p_text.upper()
    }

cur.close()
conn.close()

# Also let's check artifacts and user uploads to see what .docx files were uploaded throughout the conversation
uploaded_dir = r"C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.user_uploaded"
uploaded_files = []
if os.path.exists(uploaded_dir):
    for f in os.listdir(uploaded_dir):
        if f.endswith('.docx'):
            uploaded_files.append(f)

print(f"Total uploaded docx files: {len(uploaded_files)}")

with open('scratch/carta_mapping.json', 'w', encoding='utf-8') as f:
    json.dump(carta_map, f, indent=2, ensure_ascii=False)
