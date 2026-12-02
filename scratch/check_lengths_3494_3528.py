import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()
cur.execute("SELECT id, length(body_text) FROM library_items WHERE id IN (3494, 3528)")
for r in cur.fetchall():
    print(f"ID {r[0]}: body_text length = {r[1]}")
conn.close()
