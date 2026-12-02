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

def apply_campaign_assets_patch():
    print("🚀 Iniciando Patch de Banco de Dados: CAMPAIGN ASSETS (Passo 3)...")
    
    queries = [
        """
        CREATE TABLE IF NOT EXISTS campaign_assets (
            id SERIAL PRIMARY KEY,
            campaign_id INTEGER NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
            tenant_id INTEGER NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
            
            -- Classificação e Posicionamento no Funil
            asset_type VARCHAR(50) NOT NULL, -- email, ad_video, ad_image, ad_carousel, landing_page, vsl_script, sales_page, whatsapp_script, organic_reel, organic_carousel
            asset_name VARCHAR(255) NOT NULL,
            funnel_stage VARCHAR(100) NOT NULL,
            awareness_level VARCHAR(50) NOT NULL,
            intent_tags JSONB DEFAULT '[]'::jsonb,
            priority VARCHAR(20) DEFAULT 'high', -- critical, high, medium, low
            
            -- Conteúdo Polimórfico (O coração flexível)
            -- Ex para Email: {"subject": "...", "preview": "...", "body": "...", "cta_text": "...", "cta_url": "..."}
            -- Ex para Ad Video: {"hook": "...", "video_script": "...", "visual_cues": "...", "caption": "...", "cta": "..."}
            -- Ex para Landing Page: {"headline": "...", "subheadline": "...", "bullet_points": [...], "offer_box": "...", "faq": [...]}
            content JSONB DEFAULT '{}'::jsonb,
            
            -- Instruções e Referências
            copy_brief TEXT,
            reference_script_ids JSONB DEFAULT '[]'::jsonb,
            
            -- Ciclo de Vida e Auditoria
            status VARCHAR(50) DEFAULT 'draft', -- draft, generating, review, approved, published
            ai_model_used VARCHAR(50),
            
            created_at TIMESTAMPTZ DEFAULT NOW(),
            updated_at TIMESTAMPTZ DEFAULT NOW()
        );
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_campaign_assets_campaign_id ON campaign_assets(campaign_id);
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_campaign_assets_tenant_id ON campaign_assets(tenant_id);
        """
    ]
    
    with engine.connect() as conn:
        for q in queries:
            try:
                conn.execute(text(q))
                conn.commit()
            except Exception as e:
                print(f"⚠️ Erro ao executar query: {e}")
                
    print("✅ Tabela campaign_assets criada e indexada com sucesso!")

if __name__ == "__main__":
    apply_campaign_assets_patch()
    print("🎉 Patch CAMPAIGN ASSETS concluído.")
