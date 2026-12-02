import json
import sys
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

transcript_path = r'C:\Users\igorc\.gemini\antigravity\brain\47b2b713-6b2d-453c-9d68-d4fdecd3dc4b\.system_generated\logs\transcript_full.jsonl'

# 1. Extract from transcript
found = False
with open(transcript_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(reversed(f.readlines())):
        data = json.loads(line)
        content = str(data.get('content', ''))
        if "BOB BLY'S PHYSICIANS' DESK REFERENCE LETTER #49" in content and data.get('type') == 'USER_INPUT':
            print(f"Found USER_INPUT with PDR LETTER #49, length: {len(content)}")
            with open('scratch/pdr_49_raw.txt', 'w', encoding='utf-8') as out:
                out.write(content)
            found = True
            break

if not found:
    print("Searching any step...")
    with open(transcript_path, 'r', encoding='utf-8') as f:
        for idx, line in enumerate(reversed(f.readlines())):
            data = json.loads(line)
            content = str(data.get('content', ''))
            if "PHYSICIANS' DESK REFERENCE LETTER #49" in content and len(content) > 2000:
                print(f"Found step with PDR LETTER #49, type: {data.get('type')}, length: {len(content)}")
                with open('scratch/pdr_49_raw.txt', 'w', encoding='utf-8') as out:
                    out.write(content)
                found = True
                break

# 2. Check Database for Carta #49
conn = psycopg2.connect(os.getenv("DATABASE_URL"))
cur = conn.cursor()

cur.execute("""
    SELECT id, title, item_type, metadata_json->>'source_file' as source_file
    FROM library_items
    WHERE title ILIKE '%49%' OR metadata_json::text ILIKE '%cw_49%' OR title ILIKE '%Physicians%' OR metadata_json::text ILIKE '%PDR%'
    ORDER BY id;
""")
rows = cur.fetchall()
print("\nMatching library_items rows for Carta #49:")
for r in rows:
    print(r)

cur.execute("SELECT MAX(id) FROM library_items;")
print(f"Max ID in library_items: {cur.fetchone()[0]}")

cur.close()
conn.close()
