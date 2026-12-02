import os, psycopg2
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
cols = cur.fetchall()
print("Columns in library_item_studies:")
for c in cols:
    print(c)

cur.execute("SELECT * FROM library_item_studies WHERE id = 36")
row36 = cur.fetchone()
print("\nSample row 36 keys/lengths:")
for col, val in zip([c[0] for c in cols], row36):
    if isinstance(val, str):
        print(f"  {col}: str len {len(val)} -> {val[:80]}...")
    elif isinstance(val, (list, dict)):
        print(f"  {col}: {type(val)} -> {val}")
    else:
        print(f"  {col}: {val}")

cur.close()
conn.close()
