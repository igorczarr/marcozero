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

def apply_campaign_blueprint_patch():
    print("🚀 Iniciando Patch de Banco de Dados: CAMPAIGN BLUEPRINT (Passo 2)...")
    
    queries = [
        """
        CREATE TABLE IF NOT EXISTS campaign_blueprints (
            id SERIAL PRIMARY KEY,
            campaign_id INTEGER UNIQUE NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
            tenant_id INTEGER NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
            
            -- Output 1: Big Idea (A Tese Central)
            big_idea JSONB DEFAULT '{}'::jsonb,
            
            -- Output 2: Funnel Blueprint (Plano de Funil Etapa por Etapa)
            funnel_blueprint JSONB DEFAULT '{}'::jsonb,
            
            -- Output 3: Asset Manifest (Inventário de Peças a Produzir)
            asset_manifest JSONB DEFAULT '[]'::jsonb,
            
            -- Metadados da IA
            ai_model_used VARCHAR(50) DEFAULT 'gpt-4o-mini',
            generation_status VARCHAR(50) DEFAULT 'pending', -- pending, generating, completed, failed
            ai_reasoning TEXT,
            
            created_at TIMESTAMPTZ DEFAULT NOW(),
            updated_at TIMESTAMPTZ DEFAULT NOW()
        );
        """
    ]
    
    with engine.connect() as conn:
        for q in queries:
            try:
                conn.execute(text(q))
                conn.commit()
                print("✅ Tabela campaign_blueprints criada/verificada com sucesso!")
            except Exception as e:
                print(f"⚠️ Erro ao executar query: {e}")

if __name__ == "__main__":
    apply_campaign_blueprint_patch()
    print("🎉 Patch CAMPAIGN BLUEPRINT concluído.")
