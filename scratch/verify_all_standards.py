import os
import json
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
        s.key_takeaways IS NOT NULL AND jsonb_array_length(s.key_takeaways::jsonb) > 0 AS has_takeaways,
        s.actionable_steps IS NOT NULL AND jsonb_array_length(s.actionable_steps::jsonb) > 0 AS has_steps,
        s.framework_breakdown IS NOT NULL AS has_framework,
        i.metadata_json->>'letter_number' AS letter_num,
        i.metadata_json->>'carta_number' AS carta_num
    FROM library_item_studies s
    JOIN library_items i ON s.library_item_id = i.id
    ORDER BY s.id;
""")

rows = cur.fetchall()
print(f"Total curated studies in DB: {len(rows)}")

failing = []
for r in rows:
    study_id, item_id, title, b_len, s_len, p_len, has_takeaways, has_steps, has_framework, letter_num, carta_num = r
    # Check 3 modules standard: b_len >= 1000, s_len >= 1000, p_len >= 1000
    is_3mod_compliant = (b_len >= 1000 and s_len >= 1000 and p_len >= 1000)
    if not is_3mod_compliant or not (has_takeaways and has_steps and has_framework):
        failing.append(r)

print(f"Compliant studies (3 modules >= 1000 chars, structured takeaways, steps, framework): {len(rows) - len(failing)} / {len(rows)}")
if failing:
    print(f"FAILING STUDIES ({len(failing)}):")
    for f in failing:
        print(f"  Study {f[0]} (Item {f[1]}): '{f[2]}' | B={f[3]} S={f[4]} P={f[5]}")
else:
    print("🎉 100% OF ALL 71 CURATED STUDIES MEET THE FULL 3-MODULE STANDARD!")

cur.close()
conn.close()
