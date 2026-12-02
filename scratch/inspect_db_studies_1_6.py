import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')
conn = psycopg2.connect(db_url)
cur = conn.cursor()

ids = [3408, 3431, 3436, 3406, 3438, 3404]
cur.execute("SELECT id, title, length(body_text) FROM library_items WHERE id = ANY(%s)", (ids,))
for row in cur.fetchall():
    print("library_items:", row)

cur.execute("SELECT id, library_item_id, study_title, length(study_text), length(practical_implementation) FROM library_item_studies WHERE library_item_id = ANY(%s)", (ids,))
for row in cur.fetchall():
    print("library_item_studies:", row)

cur.close()
conn.close()
