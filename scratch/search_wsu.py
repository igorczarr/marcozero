import os
import json
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
db_url = os.getenv("DATABASE_URL")
engine = create_engine(db_url)

with engine.connect() as conn:
    rows = conn.execute(text("""
        SELECT id, title, original_author, category, metadata_json->>'source_file' as source_file
        FROM library_items
        WHERE title ILIKE '%Underground%' 
           OR title ILIKE '%Guarino%' 
           OR original_author ILIKE '%Guarino%'
           OR metadata_json->>'source_file' ILIKE '%Underground%'
           OR metadata_json->>'source_file' ILIKE '%11.%'
    """)).fetchall()
    print("Database matches:")
    for r in rows:
        print(f"ID: {r[0]} | Title: {r[1]} | Author: {r[2]} | Source: {r[4]}")

with open("output/swipefile_catalog.json", "r", encoding="utf-8") as f:
    catalog = json.load(f)

print("\nCatalog matches:")
for idx, item in enumerate(catalog):
    t = item.get("title", "")
    s = item.get("source_file", "")
    a = item.get("author", "")
    if "underground" in t.lower() or "underground" in s.lower() or "guarino" in a.lower() or "11." in s:
        print(f"Catalog Index: {idx} | ID: {item.get('id')} | Title: {t} | Author: {a} | Source: {s}")
