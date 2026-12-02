from database.connection import engine
from sqlalchemy import text

with engine.connect() as conn:
    row = conn.execute(text("SELECT id, title, category, body_text, metadata_json FROM library_items WHERE id = 3408")).fetchone()
    print("ID:", row[0])
    print("Title:", row[1])
    print("Category:", row[2])
    print("Body length:", len(row[3]))
    print("Body preview:", row[3][:200])
    print("Metadata:", row[4])
