import sys
import re
import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

with open('scratch/hsi_46_raw.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print(f"Total length: {len(text)} characters")

# Find key module headers
mod1 = text.find("MÓDULO 1")
mod2 = text.find("MÓDULO 2")
mod3 = text.find("MÓDULO 3")

print(f"MÓDULO 1 at pos: {mod1}")
print(f"MÓDULO 2 at pos: {mod2}")
print(f"MÓDULO 3 at pos: {mod3}")

# Connect to database and look for existing Carta 46
db_url = os.getenv("DATABASE_URL")
conn = psycopg2.connect(db_url)
cur = conn.cursor()

cur.execute("""
    SELECT id, title, item_type, metadata_json->>'source_file' as source_file
    FROM library_items
    WHERE title ILIKE '%46%' OR title ILIKE '%Health Sciences%' OR metadata_json::text ILIKE '%cw_46%'
    ORDER BY id;
""")
rows = cur.fetchall()
print("\nMatching library_items rows:")
for r in rows:
    print(r)

cur.execute("SELECT MAX(id) FROM library_items;")
max_id = cur.fetchone()[0]
print(f"\nMax ID in library_items: {max_id}")

cur.execute("SELECT id, library_item_id, title FROM library_item_studies ORDER BY id DESC LIMIT 5;")
print("\nRecent studies:")
for r in cur.fetchall():
    print(r)

cur.close()
conn.close()
