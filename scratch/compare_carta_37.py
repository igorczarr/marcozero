# Check if the incoming text matches what is in DB or if it has refinements
import psycopg2, os, json
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ['DATABASE_URL'])
cur = conn.cursor()

cur.execute("SELECT body_text FROM library_items WHERE id = 3495;")
old_body = cur.fetchone()[0]

cur.execute("SELECT study_text, practical_implementation FROM library_item_studies WHERE id = 45;")
old_study, old_impl = cur.fetchone()

print(f"Old body length: {len(old_body)}")
print(f"Old study length: {len(old_study)}")
print(f"Old impl length: {len(old_impl)}")

cur.close()
conn.close()
