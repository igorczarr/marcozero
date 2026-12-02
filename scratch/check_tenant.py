import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

cur.execute("SELECT id, tenant_id FROM library_items WHERE id IN (3532, 3830, 3831, 3834);")
for r in cur.fetchall():
    print(r)

cur.close()
conn.close()
