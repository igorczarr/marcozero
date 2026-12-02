import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.environ.get('DATABASE_URL')

conn = psycopg2.connect(db_url)
cur = conn.cursor()

# Check columns of library_items
cur.execute("""
    SELECT column_name, data_type 
    FROM information_schema.columns 
    WHERE table_name = 'library_items'
    ORDER BY ordinal_position;
""")
cols = cur.fetchall()
print("Columns in library_items:")
for c in cols:
    print(f"  {c[0]} ({c[1]})")

# Check rows matching contrarian or tática
cur.execute("""
    SELECT id, title, item_type, original_author 
    FROM library_items 
    WHERE title ILIKE '%contrarian%' 
       OR title ILIKE '%tática simples%' 
       OR title ILIKE '%serious trader%'
       OR title ILIKE '%sergio oba%'
       OR title ILIKE '%sérgio oba%';
""")
rows = cur.fetchall()
print("\nMatching rows in library_items:")
for r in rows:
    print(r)

# Check max IDs
cur.execute("SELECT max(id) FROM library_items;")
print(f"\nMax ID in library_items: {cur.fetchone()[0]}")

cur.execute("SELECT max(id) FROM library_item_studies;")
print(f"Max ID in library_item_studies: {cur.fetchone()[0]}")

# Also check recent studies
cur.execute("SELECT id, library_item_id, title FROM library_item_studies ORDER BY id DESC LIMIT 5;")
print("\nRecent studies:")
for s in cur.fetchall():
    print(s)

cur.close()
conn.close()
