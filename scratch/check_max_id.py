import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()
cur.execute("SELECT MAX(id) FROM library_items")
print("Max ID in library_items:", cur.fetchone()[0])

cur.execute("SELECT id, title, item_type FROM library_items WHERE id >= 3730 ORDER BY id")
rows = cur.fetchall()
for r in rows:
    print(r)

cur.close()
conn.close()
