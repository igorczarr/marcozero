import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

with engine.connect() as conn:
    row = conn.execute(text("SELECT id, title, category, original_author, length(body_text), metadata_json FROM library_items WHERE id = 3439")).fetchone()
    print("Item 3439:")
    print("ID:", row[0])
    print("Title:", row[1])
    print("Category:", row[2])
    print("Author:", row[3])
    print("Body len:", row[4])
    print("Metadata keys:", list(row[5].keys()) if row[5] else None)
    
    study = conn.execute(text("SELECT id, title, length(study_text), length(practical_implementation) FROM library_item_studies WHERE library_item_id = 3439")).fetchone()
    print("Existing study:", study)
