from database.connection import engine
from sqlalchemy import text

def apply_database_patch():
    try:
        with engine.connect() as conn:
            conn.execute(text("ALTER TABLE async_tasks ADD COLUMN updated_at TIMESTAMP WITH TIME ZONE;"))
            conn.commit()
            print("✅ Coluna 'updated_at' injetada na tabela async_tasks com sucesso.")
    except Exception as e:
        print(f"⚠️ Aviso: {e}")

if __name__ == "__main__":
    apply_database_patch()
