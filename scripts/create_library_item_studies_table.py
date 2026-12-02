import os
import sys
from dotenv import load_dotenv

load_dotenv()

from database.connection import engine
from sqlalchemy import text, inspect

def main():
    print("Checking database connection...")
    with engine.connect() as conn:
        print("Creating table library_item_studies if not exists...")
        create_sql = text("""
        CREATE TABLE IF NOT EXISTS library_item_studies (
            id SERIAL PRIMARY KEY,
            library_item_id INTEGER NOT NULL REFERENCES library_items(id) ON DELETE CASCADE,
            title VARCHAR(255),
            study_text TEXT NOT NULL,
            practical_implementation TEXT,
            actionable_steps JSONB NOT NULL DEFAULT '[]'::jsonb,
            key_takeaways JSONB NOT NULL DEFAULT '[]'::jsonb,
            framework_breakdown JSONB NOT NULL DEFAULT '{}'::jsonb,
            target_niches JSONB NOT NULL DEFAULT '[]'::jsonb,
            metadata_json JSONB NOT NULL DEFAULT '{}'::jsonb,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            CONSTRAINT uq_library_item_studies_item_id UNIQUE (library_item_id)
        );
        CREATE INDEX IF NOT EXISTS ix_library_item_studies_item_id ON library_item_studies(library_item_id);
        """)
        conn.execute(create_sql)
        conn.commit()
        print("Table library_item_studies created or already exists!")

        # Verify table
        insp = inspect(engine)
        columns = [c['name'] for c in insp.get_columns('library_item_studies')]
        print("Columns in library_item_studies:", columns)

if __name__ == '__main__':
    main()
