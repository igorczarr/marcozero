import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
cur = conn.cursor()
cur.execute("SELECT key_takeaways, actionable_steps, framework_breakdown, target_niches, metadata_json FROM library_item_studies WHERE id = 33")
row = cur.fetchone()
print("Study 33 structure:")
print("key_takeaways:", json.dumps(row[0], indent=2, ensure_ascii=False))
print("actionable_steps:", json.dumps(row[1], indent=2, ensure_ascii=False))
print("framework_breakdown:", json.dumps(row[2], indent=2, ensure_ascii=False))
print("target_niches:", json.dumps(row[3], indent=2, ensure_ascii=False))
cur.close()
conn.close()
