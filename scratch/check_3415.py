from database.connection import engine
from sqlalchemy import text

with engine.connect() as conn:
    item = conn.execute(text("SELECT id, title, category, item_type, original_author, length(body_text), tags, metadata_json FROM library_items WHERE id = 3415")).fetchone()
    print("Item 3415:", item[:5])
    print("Metadata:", item[7])
    
    study = conn.execute(text("SELECT id, title FROM library_item_studies WHERE library_item_id = 3415")).fetchone()
    print("Existing study:", study)
