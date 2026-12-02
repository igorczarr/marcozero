import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()
cur.execute("SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'library_item_studies'")
cols = cur.fetchall()
for c in cols:
    print(c)

cur.execute("SELECT id, library_item_id, title, jsonb_array_length(key_takeaways), jsonb_array_length(actionable_steps), jsonb_array_length(target_niches) FROM library_item_studies WHERE id >= 30 ORDER BY id")
rows = cur.fetchall()
for r in rows:
    print(r)

cur.close()
conn.close()
