from database.connection import engine
from sqlalchemy import text

with engine.connect() as conn:
    row_item = conn.execute(text("SELECT id, title, length(body_text), metadata_json->>'author', metadata_json->>'commented_study' IS NOT NULL FROM library_items WHERE id = 3436")).fetchone()
    print("Item:", row_item)
    row_study = conn.execute(text("SELECT id, library_item_id, title, length(study_text), length(practical_implementation) FROM library_item_studies WHERE library_item_id = 3436")).fetchone()
    print("Study:", row_study)
