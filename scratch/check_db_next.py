import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

cur.execute("""
    SELECT id, title, metadata_json->>'source_file' as sf, length(body_text) as blen
    FROM library_items
    WHERE id >= 3520 AND id <= 3540
    ORDER BY id ASC;
""")
rows = cur.fetchall()
for r in rows:
    print(r)
cur.close()
conn.close()
