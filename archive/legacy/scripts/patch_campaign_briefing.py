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

def apply_campaign_briefing_patch():
    print("🚀 Iniciando Patch de Banco de Dados: CAMPAIGN ARCHITECT BRIEFING (Passo 1)...")
    
    queries = [
        # 1. Adiciona coluna campaign_type na tabela campaigns se não existir
        "ALTER TABLE campaigns ADD COLUMN IF NOT EXISTS campaign_type VARCHAR(50) DEFAULT 'perpetuo_vsl';",
        
        # 2. Cria a tabela campaign_briefings
        """
        CREATE TABLE IF NOT EXISTS campaign_briefings (
            id SERIAL PRIMARY KEY,
            campaign_id INTEGER UNIQUE NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
            tenant_id INTEGER NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
            
            -- Bloco 1: A Oferta (Nuclear)
            offer_name VARCHAR(255) NOT NULL,
            offer_type VARCHAR(50) DEFAULT 'mentoria',
            price_point FLOAT DEFAULT 0.0,
            price_anchor FLOAT,
            payment_options JSONB DEFAULT '{}'::jsonb,
            unique_mechanism TEXT NOT NULL,
            origin_story TEXT,
            transformation_promise TEXT NOT NULL,
            guarantee TEXT,
            
            -- Bloco 2: A Persona da Campanha
            persona_name VARCHAR(255),
            demographic_snapshot JSONB DEFAULT '{}'::jsonb,
            current_situation TEXT,
            dream_outcome TEXT,
            failed_attempts TEXT,
            false_beliefs JSONB DEFAULT '[]'::jsonb,
            lethal_objections JSONB DEFAULT '[]'::jsonb,
            internal_dialogue TEXT,
            sophistication_level VARCHAR(50) DEFAULT 'problem_aware',
            
            -- Bloco 3: Arquitetura do Funil
            funnel_model VARCHAR(50) DEFAULT 'perpetuo_vsl',
            funnel_stages JSONB DEFAULT '[]'::jsonb,
            traffic_sources JSONB DEFAULT '[]'::jsonb,
            retargeting_layers JSONB DEFAULT '[]'::jsonb,
            estimated_cpl FLOAT,
            estimated_cac FLOAT,
            target_roas FLOAT,
            total_budget FLOAT DEFAULT 0.0,
            
            -- Bloco 4: A Stack de Valor
            core_deliverable TEXT,
            bonus_stack JSONB DEFAULT '[]'::jsonb,
            total_perceived_value FLOAT,
            scarcity_element TEXT,
            urgency_element TEXT,
            risk_reversal TEXT,
            social_proof_assets JSONB DEFAULT '[]'::jsonb,
            
            -- Bloco 5: O Especialista
            specialist_name VARCHAR(255),
            specialist_authority TEXT,
            specialist_story TEXT,
            specialist_philosophy TEXT,
            specialist_archetype VARCHAR(50) DEFAULT 'o_arquiteto',
            communication_style TEXT,
            
            -- Bloco 6: Cronograma e Metas
            campaign_name VARCHAR(255),
            warmup_start TIMESTAMPTZ,
            traffic_start TIMESTAMPTZ,
            launch_event_date TIMESTAMPTZ,
            cart_open TIMESTAMPTZ,
            cart_close TIMESTAMPTZ,
            content_frequency JSONB DEFAULT '{}'::jsonb,
            revenue_goal FLOAT DEFAULT 0.0,
            leads_goal INTEGER DEFAULT 0,
            conversion_rate_target FLOAT DEFAULT 0.0,
            
            -- Bloco 7: Inteligência Competitiva e Contexto de Mercado
            market_temperature VARCHAR(50) DEFAULT 'aquecido',
            top_competitors JSONB DEFAULT '[]'::jsonb,
            market_narrative TEXT,
            counter_narrative TEXT,
            seasonal_context TEXT,
            intent_tags JSONB DEFAULT '[]'::jsonb,
            
            raw_data JSONB DEFAULT '{}'::jsonb,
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
                print(f"✅ Executado com sucesso!")
            except Exception as e:
                print(f"⚠️ Aviso/Erro na query: {e}")

if __name__ == "__main__":
    apply_campaign_briefing_patch()
    print("🎉 Patch CAMPAIGN ARCHITECT concluído.")
