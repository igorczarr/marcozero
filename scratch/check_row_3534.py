import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

conn = psycopg2.connect(db_url)
cur = conn.cursor()

cur.execute("SELECT id, title, item_type, original_author, category, length(body_text), is_active FROM library_items WHERE id = 3534;")
row = cur.fetchone()
print(f"Row 3534 in library_items: {row}")

cur.close()
conn.close()
