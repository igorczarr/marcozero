import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

with engine.connect() as conn:
    row = conn.execute(text("""
        SELECT i.id, i.title, i.original_author, length(i.body_text), s.title, length(s.study_text), length(s.practical_implementation)
        FROM library_items i
        JOIN library_item_studies s ON s.library_item_id = i.id
        WHERE i.id = 3439
    """)).fetchone()
    print("Database verification:")
    print("Item ID:", row[0])
    print("Title:", row[1])
    print("Author:", row[2])
    print("Letter chars:", row[3])
    print("Study title:", row[4])
    print("Study chars:", row[5])
    print("Practical chars:", row[6])
