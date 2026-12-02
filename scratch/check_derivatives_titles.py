import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')
conn = psycopg2.connect(db_url)
cur = conn.cursor()

cur.execute("""
    SELECT count(*), count(distinct metadata_json->>'parent_item_id')
    FROM library_items 
    WHERE metadata_json->>'parent_item_id' IS NOT NULL;
""")
print("Derivative count:", cur.fetchone())

cur.execute("""
    SELECT id, title, metadata_json->>'parent_item_id'
    FROM library_items 
    WHERE metadata_json->>'parent_item_id' IS NOT NULL
    LIMIT 5;
""")
for row in cur.fetchall():
    print("Derivative sample:", row)

cur.close()
conn.close()
