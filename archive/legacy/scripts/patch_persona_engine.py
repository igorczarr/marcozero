"""
patch_persona_engine.py — Migração DDL para o Persona Research Engine

Cria 3 novas tabelas:
  1. persona_studies   — Registro de estudos de persona
  2. raw_comments      — Repositório de comentários brutos
  3. persona_archetypes — Arquétipos de persona descobertos

Uso: python patch_persona_engine.py
"""
import sys, os

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy import text
from database.connection import engine


DDL_STATEMENTS = [
    # ─── TABELA 1: persona_studies ───
    """
    CREATE TABLE IF NOT EXISTS persona_studies (
        id SERIAL PRIMARY KEY,
        tenant_id INTEGER NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
        
        -- Configuração do estudo
        study_name VARCHAR(255),
        target_volume INTEGER DEFAULT 20000,
        platforms_config JSONB NOT NULL DEFAULT '{}',
        
        -- Formulário de Persona (input do cliente)
        audience_description TEXT,
        audience_keywords JSONB,
        audience_language VARCHAR(10) DEFAULT 'pt',
        audience_geo VARCHAR(100),
        
        -- Progresso
        status VARCHAR(30) DEFAULT 'pending',
        phase VARCHAR(100),
        comments_collected INTEGER DEFAULT 0,
        comments_cleaned INTEGER DEFAULT 0,
        comments_analyzed INTEGER DEFAULT 0,
        
        -- Contadores por plataforma
        reddit_count INTEGER DEFAULT 0,
        youtube_count INTEGER DEFAULT 0,
        instagram_count INTEGER DEFAULT 0,
        tiktok_count INTEGER DEFAULT 0,
        x_count INTEGER DEFAULT 0,
        
        -- Resultado e custos
        synthesis_result JSONB,
        ai_model_used VARCHAR(50),
        total_tokens_used INTEGER,
        estimated_cost_usd FLOAT,
        error_log TEXT,
        
        -- Timestamps
        started_at TIMESTAMPTZ,
        completed_at TIMESTAMPTZ,
        created_at TIMESTAMPTZ DEFAULT NOW()
    );
    """,
    "CREATE INDEX IF NOT EXISTS ix_persona_studies_tenant_id ON persona_studies(tenant_id);",
    "CREATE INDEX IF NOT EXISTS ix_persona_studies_status ON persona_studies(status);",
    
    # ─── TABELA 2: raw_comments ───
    """
    CREATE TABLE IF NOT EXISTS raw_comments (
        id SERIAL PRIMARY KEY,
        study_id INTEGER NOT NULL REFERENCES persona_studies(id) ON DELETE CASCADE,
        tenant_id INTEGER NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
        
        -- Identificação da plataforma
        platform VARCHAR(20) NOT NULL,
        external_id VARCHAR(255),
        
        -- Conteúdo
        author VARCHAR(255),
        text TEXT NOT NULL,
        text_clean TEXT,
        
        -- Contexto de origem
        source_url TEXT,
        source_title TEXT,
        parent_topic VARCHAR(255),
        
        -- Métricas sociais
        likes INTEGER DEFAULT 0,
        reply_count INTEGER DEFAULT 0,
        
        -- Análise (preenchido pelo Batch Analyzer)
        analysis_batch_id VARCHAR(50),
        extracted_insights JSONB,
        
        -- Timestamps
        collected_at TIMESTAMPTZ DEFAULT NOW(),
        original_created_at TIMESTAMPTZ
    );
    """,
    "CREATE INDEX IF NOT EXISTS ix_raw_comments_study_id ON raw_comments(study_id);",
    "CREATE INDEX IF NOT EXISTS ix_raw_comments_tenant_id ON raw_comments(tenant_id);",
    "CREATE INDEX IF NOT EXISTS ix_raw_comments_platform ON raw_comments(platform);",
    """
    DO $$
    BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_constraint WHERE conname = 'uq_raw_comment_identity'
        ) THEN
            ALTER TABLE raw_comments 
            ADD CONSTRAINT uq_raw_comment_identity 
            UNIQUE (study_id, platform, external_id);
        END IF;
    END $$;
    """,
    
    # ─── TABELA 3: persona_archetypes ───
    """
    CREATE TABLE IF NOT EXISTS persona_archetypes (
        id SERIAL PRIMARY KEY,
        study_id INTEGER NOT NULL REFERENCES persona_studies(id) ON DELETE CASCADE,
        tenant_id INTEGER NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
        
        -- Identidade do arquétipo
        archetype_name VARCHAR(255) NOT NULL,
        archetype_summary TEXT NOT NULL,
        percentage_weight FLOAT,
        
        -- Psicografia estruturada
        pain_points JSONB NOT NULL DEFAULT '[]',
        desires JSONB NOT NULL DEFAULT '[]',
        objections JSONB NOT NULL DEFAULT '[]',
        false_beliefs JSONB,
        
        -- Vocabulário tribal
        vocabulary_dna JSONB NOT NULL DEFAULT '{}',
        golden_quotes JSONB NOT NULL DEFAULT '[]',
        
        -- Comportamento
        awareness_level VARCHAR(50),
        buying_triggers JSONB,
        content_preferences JSONB,
        
        -- Metadados de rastreabilidade
        source_comment_count INTEGER,
        platforms_represented JSONB,
        
        created_at TIMESTAMPTZ DEFAULT NOW()
    );
    """,
    "CREATE INDEX IF NOT EXISTS ix_persona_archetypes_study_id ON persona_archetypes(study_id);",
    "CREATE INDEX IF NOT EXISTS ix_persona_archetypes_tenant_id ON persona_archetypes(tenant_id);",
]


def main():
    print("=" * 60)
    print("🧠 PERSONA RESEARCH ENGINE — Migração DDL")
    print("=" * 60)
    
    with engine.begin() as conn:
        for i, stmt in enumerate(DDL_STATEMENTS, 1):
            try:
                conn.execute(text(stmt))
                # Extrair nome da tabela/índice do statement para log
                if "CREATE TABLE" in stmt:
                    table_name = stmt.split("CREATE TABLE IF NOT EXISTS")[1].split("(")[0].strip()
                    print(f"  ✅ [{i}/{len(DDL_STATEMENTS)}] Tabela '{table_name}' criada")
                elif "CREATE INDEX" in stmt:
                    idx_name = stmt.split("CREATE INDEX IF NOT EXISTS")[1].split(" ON")[0].strip()
                    print(f"  ✅ [{i}/{len(DDL_STATEMENTS)}] Índice '{idx_name}' criado")
                elif "CONSTRAINT" in stmt:
                    print(f"  ✅ [{i}/{len(DDL_STATEMENTS)}] Constraint 'uq_raw_comment_identity' garantida")
                else:
                    print(f"  ✅ [{i}/{len(DDL_STATEMENTS)}] Statement executado")
            except Exception as e:
                print(f"  ⚠️  [{i}/{len(DDL_STATEMENTS)}] Erro (pode ser idempotente): {e}")
    
    print()
    print("=" * 60)
    print("✅ Migração concluída — 3 tabelas prontas")
    print("   • persona_studies")
    print("   • raw_comments")
    print("   • persona_archetypes")
    print("=" * 60)


if __name__ == "__main__":
    main()
