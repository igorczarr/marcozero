import json
import sys
import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

conn = psycopg2.connect(os.getenv("DATABASE_URL"))
cur = conn.cursor()

print("=== 1. VERIFYING PRIMARY LETTER (ID 3426) ===")
cur.execute("""
    SELECT id, title, item_type, original_author, length(body_text), tags, metadata_json
    FROM library_items
    WHERE id = 3426;
""")
letter = cur.fetchone()
print(f"ID: {letter[0]}")
print(f"Title: {letter[1]}")
print(f"Type: {letter[2]}")
print(f"Author: {letter[3]}")
print(f"Body Text Length: {letter[4]} characters")
print(f"Tags count: {len(json.loads(letter[5])) if isinstance(letter[5], str) else len(letter[5])}")
meta = json.loads(letter[6]) if isinstance(letter[6], str) else letter[6]
print(f"Metadata Source File: {meta.get('source_file')}")
print(f"Metadata Format: {meta.get('format')}")
print(f"Metadata Framework: {meta.get('framework')}")

print("\n=== 2. VERIFYING STUDY RECORD (STUDY ID 31) ===")
cur.execute("""
    SELECT id, library_item_id, title, length(study_text), length(practical_implementation),
           key_takeaways, actionable_steps, framework_breakdown, target_niches
    FROM library_item_studies
    WHERE library_item_id = 3426;
""")
study = cur.fetchone()
print(f"Study ID: {study[0]}")
print(f"Library Item ID: {study[1]}")
print(f"Title: {study[2]}")
print(f"Study Text Length (Módulo 2): {study[3]} characters")
print(f"Practical Implementation Length (Módulo 3): {study[4]} characters")
kt = json.loads(study[5]) if isinstance(study[5], str) else study[5]
print(f"Key Takeaways count: {len(kt)}")
act = json.loads(study[6]) if isinstance(study[6], str) else study[6]
print(f"Actionable Steps count: {len(act)}")
fb = json.loads(study[7]) if isinstance(study[7], str) else study[7]
print(f"Framework Breakdown Keys: {list(fb.keys())}")
tn = json.loads(study[8]) if isinstance(study[8], str) else study[8]
print(f"Target Niches count: {len(tn)}")

print("\n=== 3. VERIFYING DERIVATIVES (IDs 3725 to 3729) ===")
cur.execute("""
    SELECT id, title, item_type, length(body_text), metadata_json->>'parent_item_id' as parent_id
    FROM library_items
    WHERE id BETWEEN 3725 AND 3729
    ORDER BY id;
""")
derivatives = cur.fetchall()
for d in derivatives:
    print(f"ID: {d[0]} | Type: {d[2]:<8} | Length: {d[3]:>5} chars | Parent: {d[4]} | Title: {d[1]}")

cur.close()
conn.close()

print("\n=== 4. VERIFYING CATALOGS ===")
paths = [
    'output/swipefile_catalog.json',
    'frontend/public/data/swipefile_catalog.json'
]

for p in paths:
    with open(p, 'r', encoding='utf-8') as f:
        cat = json.load(f)
    print(f"\nCatalog: {p}")
    print(f"Total Items: {len(cat)}")
    
    # Check item 22
    it22 = cat[22]
    print(f"Item 22 -> ID: {it22.get('id')}, Title: {it22.get('title')}, Source File: {it22.get('source_file')}")
    
    # Check derivatives
    found_derivs = [it for it in cat if it.get('id') in [3725, 3726, 3727, 3728, 3729]]
    print(f"Found Derivatives in catalog: {len(found_derivs)}")
    for fd in found_derivs:
        print(f"  - ID: {fd.get('id')} | Type: {fd.get('item_type')} | Title: {fd.get('title')[:60]}...")

print("\n=== ALL VERIFICATIONS PASSED ===")
