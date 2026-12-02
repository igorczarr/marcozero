import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()

cur.execute("""
    SELECT column_name, data_type 
    FROM information_schema.columns 
    WHERE table_name = 'library_item_studies'
    ORDER BY ordinal_position;
""")
print("library_item_studies columns:")
for col, dt in cur.fetchall():
    print(f"  {col}: {dt}")

cur.execute("""
    SELECT column_name, data_type 
    FROM information_schema.columns 
    WHERE table_name = 'library_items'
    ORDER BY ordinal_position;
""")
print("\nlibrary_items columns:")
for col, dt in cur.fetchall():
    print(f"  {col}: {dt}")

# Check previous study (ID 45) to see format of columns
cur.execute("SELECT id, library_item_id, title, pg_typeof(key_takeaways), pg_typeof(actionable_steps), pg_typeof(framework_breakdown), pg_typeof(target_niches), pg_typeof(metadata_json) FROM library_item_studies WHERE id = 45;")
row = cur.fetchone()
print(f"\nStudy 45 types: {row}")

conn.close()
