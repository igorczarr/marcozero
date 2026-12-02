import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')
conn = psycopg2.connect(db_url)
cur = conn.cursor()

cur.execute("""
    SELECT 
        s.id AS study_id,
        s.library_item_id,
        i.title,
        length(i.body_text) AS b_len,
        length(s.study_text) AS s_len,
        length(s.practical_implementation) AS p_len,
        (i.body_text ILIKE '%MÓDULO 1%' OR i.body_text ILIKE '%Módulo 01%' OR i.body_text ILIKE '%Módulo 1%') AS m1_flag,
        (s.study_text ILIKE '%MÓDULO 2%' OR s.study_text ILIKE '%Módulo 02%' OR s.study_text ILIKE '%Módulo 2%') AS m2_flag,
        (s.practical_implementation ILIKE '%MÓDULO 3%' OR s.practical_implementation ILIKE '%Módulo 03%' OR s.practical_implementation ILIKE '%Módulo 3%') AS m3_flag
    FROM library_item_studies s
    JOIN library_items i ON s.library_item_id = i.id
    ORDER BY s.id;
""")

rows = cur.fetchall()
print(f"Total studies: {len(rows)}\n")
pending = []
for r in rows:
    sid, iid, title, b_len, s_len, p_len, m1, m2, m3 = r
    if not (m1 and m2 and m3):
        pending.append(r)
        print(f"Study {sid:2d} | Item {iid} | B={b_len:6d} S={s_len:6d} P={p_len:6d} | M1={int(m1)} M2={int(m2)} M3={int(m3)} | {title}")

print(f"\nTotal without all 3 explicit M1/M2/M3 markers: {len(pending)}")
cur.close()
conn.close()
