import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')
conn = psycopg2.connect(db_url)
cur = conn.cursor()

cur.execute("SELECT id, title, item_type, metadata_json FROM library_items WHERE id = 3526")
row = cur.fetchone()
print("Library Item 3526:", row[0], row[1], row[2], row[3] if row else "NOT FOUND")

cur.execute("SELECT id, library_item_id, title FROM library_item_studies WHERE id = 39 OR library_item_id = 3526")
study_rows = cur.fetchall()
print("Studies for 3526 or id 39:", study_rows)

cur.execute("SELECT id, title, item_type FROM library_items WHERE id BETWEEN 3765 AND 3769 ORDER BY id")
deriv_rows = cur.fetchall()
print("Derivatives 3765-3769:", deriv_rows)

cur.execute("SELECT count(*) FROM library_items")
print("Total library_items in DB:", cur.fetchone()[0])

cur.execute("SELECT count(*) FROM library_item_studies")
print("Total studies in DB:", cur.fetchone()[0])

conn.close()
