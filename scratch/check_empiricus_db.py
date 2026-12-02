import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

cur.execute("SELECT id, title, item_type, metadata_json->>'source_file' FROM library_items WHERE title ILIKE '%carteira%' OR title ILIKE '%empiricus%' OR metadata_json::text ILIKE '%carteira%' OR metadata_json::text ILIKE '%empiricus%'")
rows = cur.fetchall()
print("Matching rows in library_items:")
for r in rows:
    print(r)

cur.execute("SELECT id, title, metadata_json->>'source_file' FROM library_items WHERE id >= 3420 AND id <= 3450 ORDER BY id")
rows_range = cur.fetchall()
print("\nRows in ID range 3420-3450:")
for r in rows_range:
    print(r)

cur.close()
conn.close()
