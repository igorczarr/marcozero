from database.connection import engine
from sqlalchemy import text

with engine.connect() as conn:
    rows = conn.execute(text("SELECT id, title, category, item_type FROM library_items WHERE title ILIKE '%Wall Street%' OR title ILIKE '%WSJ%'")).fetchall()
    for r in rows:
        print(r)
