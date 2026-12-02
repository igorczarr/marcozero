import sys
import os

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv()

from database.connection import engine
from sqlalchemy import text

def apply_tagging_patch():
    print("🚀 Iniciando Patch de Banco de Dados: OMNI-TAGGING...")
    queries = [
        "ALTER TABLE tenants ADD COLUMN strategic_tags JSONB DEFAULT '[]'::jsonb;",
        "ALTER TABLE swipe_assets ADD COLUMN intent_tags JSONB DEFAULT '[]'::jsonb;",
        "ALTER TABLE content_scripts ADD COLUMN intent_tags JSONB DEFAULT '[]'::jsonb;",
        "ALTER TABLE content_plans ADD COLUMN focus_tags JSONB DEFAULT '[]'::jsonb;",
        "ALTER TABLE content_pieces ADD COLUMN intent_tags JSONB DEFAULT '[]'::jsonb;"
    ]
    
    with engine.connect() as conn:
        for q in queries:
            try:
                conn.execute(text(q))
                conn.commit()
                print(f"✅ Executado com sucesso: {q}")
            except Exception as e:
                print(f"⚠️ Aviso ignorado (provavelmente a coluna ja existe): {e}")

if __name__ == "__main__":
    apply_tagging_patch()
    print("🎉 Patch OMNI-TAGGING concluido.")
