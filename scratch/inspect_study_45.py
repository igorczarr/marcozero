import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ['DATABASE_URL'])
cur = conn.cursor()

cur.execute("""
    SELECT id, library_item_id, title, length(study_text), length(practical_implementation),
           metadata_json
    FROM library_item_studies WHERE id = 45;
""")
s45 = cur.fetchone()
print("Study 45:", s45[0], s45[1], s45[2], s45[3], s45[4], s45[5])

# Also check all studies ordered by ID
cur.execute("SELECT id, library_item_id, title FROM library_item_studies ORDER BY id DESC LIMIT 15;")
recent_studies = cur.fetchall()
print("\nRecent studies:")
for s in recent_studies:
    print(s)

cur.close()
conn.close()
