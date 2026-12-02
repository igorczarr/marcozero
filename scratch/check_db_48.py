import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')
conn = psycopg2.connect(db_url)
cur = conn.cursor()

cur.execute("SELECT id, title, item_type, metadata_json->>'source_file' FROM library_items WHERE id >= 3400 AND id <= 3445 ORDER BY id")
rows = cur.fetchall()
print("Matching library_items rows:")
for r in rows:
    print(r)

cur.execute("SELECT id, library_item_id, title FROM library_item_studies ORDER BY id DESC LIMIT 10")
studies = cur.fetchall()
print("\nRecent studies:")
for s in studies:
    print(s)

cur.close()
conn.close()
