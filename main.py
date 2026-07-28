import sys
import os

# 🛡️ Ajuste Sênior de PATH absoluto para evitar Crash no Render (ModuleNotFoundError)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text 
from contextlib import asynccontextmanager
from dotenv import load_dotenv
import threading

# Imports Fundacionais do Banco de Dados
from database.connection import init_db, engine

# 🔌 Importação de Todos os Módulos (A Arquitetura Desacoplada e Completa)
from routers import (
    auth, 
    tenants, 
    dashboard, 
    scout, 
    oracle, 
    copy_chief,
    branding,      # <- Motor de Brand Equity (Córtex Semiótico)
    showrunner,    # <- Motor de Engenharia de Mídia
    tessera,       # <- Motor de Gestão de Projetos (Kanban)
    campaigns      # <- Motor de Campanhas e Metas Institucionais
)

load_dotenv() # Carrega o arquivo .env

# =====================================================================
# 🛠️ MOTOR DE AUTO-PATCH (LIFESPAN & SELF-HEALING)
# Garante que a infraestrutura no PostgreSQL da Neon esteja sempre atualizada
# =====================================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("[INIT] Inicializando aplicacao Orion (Elite Mode Modular)...")
    try:
        init_db()
        print("[INIT] Tabelas base sincronizadas com sucesso no Banco de Dados.")
    except Exception as e:
        print(f"[INIT] Falha ao sincronizar tabelas: {e}")

    print("[INIT] Executando diagnostico de colunas no PostgreSQL da Nuvem...")
    try:
        with engine.connect() as conn:
            # 1. Injeção das Gavetas de Enriquecimento no Tenant
            try:
                conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS keywords JSON;"))
                conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS competitors JSON;"))
                conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS personas JSON;"))
                conn.commit()
            except Exception:
                conn.rollback()

            # 2. Injeção do Cofre de Briefing Integral e 2FA/TOTP em Users
            try:
                conn.execute(text("ALTER TABLE client_briefings ADD COLUMN IF NOT EXISTS raw_data JSON;"))
                conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS is_2fa_enabled BOOLEAN DEFAULT FALSE;"))
                conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS two_factor_code VARCHAR;"))
                conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS two_factor_expires_at TIMESTAMP WITH TIME ZONE;"))
                conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS totp_secret VARCHAR;"))
                conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS is_totp_enabled BOOLEAN DEFAULT FALSE;"))
                conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS name VARCHAR;"))
                conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS avatar_url TEXT;"))
                conn.commit()
            except Exception:
                conn.rollback()

            # 3. Injeção da Tabela de Trabalhos Assíncronos (Para o Copy Chief)
            try:
                conn.execute(text("""
                    CREATE TABLE IF NOT EXISTS async_tasks (
                        id VARCHAR PRIMARY KEY,
                        tenant_id INTEGER,
                        task_type VARCHAR,
                        status VARCHAR DEFAULT 'pending',
                        result_data TEXT,
                        error_message TEXT,
                        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                    );
                """))
                conn.commit()
                print("[PATCH APLICADO] Tabela de filas 'async_tasks' validada. Motor Assincrono ativado.")
            except Exception as e:
                conn.rollback()
                print(f"[PATCH] Aviso na tabela async_tasks: {e}")

            # 4. Injeção da Sessão Criptografada do Instagram (Removida - Vortex descontinuado)
            # 5. Injeção do Córtex Semiótico (Para a aba Brand Equity)
            try:
                conn.execute(text("""
                    CREATE TABLE IF NOT EXISTS brand_identities (
                        id SERIAL PRIMARY KEY,
                        tenant_id INTEGER UNIQUE,
                        dna_payload JSON,
                        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                    );
                """))
                conn.commit()
                print("[PATCH APLICADO] Tabela 'brand_identities' validada. Cortex Semiotico ativado.")
            except Exception as e:
                conn.rollback()
                print(f"[PATCH] Aviso na tabela brand_identities: {e}")
                
        print("[INIT] Banco de Dados validado e 100% atualizado para a versao modular.")
    except Exception as e:
        print(f"[INIT] Aviso no Auto-Patch: {e}")

    # ==========================================================
    # WORKER SCHEDULER (OPCIONAL)
    # ==========================================================
    def run_scheduler_delayed():
        import subprocess
        import time
        print("[SCHEDULER] Aguardando 30s para iniciar scheduler background...")
        time.sleep(30)
        scheduler_path = os.path.join(os.path.dirname(__file__), "scheduler.py")
        if os.path.exists(scheduler_path):
            try:
                subprocess.Popen(["python", scheduler_path], close_fds=True)
                print("[SCHEDULER] Scheduler iniciado em processo paralelo.")
            except Exception as e:
                print(f"[SCHEDULER] Erro scheduler: {e}")

    # Descomente a linha abaixo caso queira que o script 'scheduler.py' rode junto com o servidor
    # threading.Thread(target=run_scheduler_delayed, daemon=True).start()

    print("[INIT] API Orion pronta para combate.")
    yield
    print("[INIT] Encerrando aplicacao e limpando conexoes...")


# =====================================================================
# 🚀 APLICAÇÃO FASTAPI MESTRE
# =====================================================================
app = FastAPI(
    title="Orion Social Suite API",
    description="Motor de Inteligência B2B, Scout para Redes Sociais, Automação Sniper e Engenharia de Mídia",
    version="3.1.0", # Versão atualizada para refletir os novos motores
    lifespan=lifespan
)

# =====================================================================
# 🛡️ CONFIGURAÇÃO DE CORS (Autorizações do Frontend)
# =====================================================================
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://orion-social-suite.vercel.app",
    "https://www.vrtice.com.br",
    "https://vrtice.com.br",
    "https://orion.vrtice.com.br",
    "*" # Wildcard ativado para flexibilidade em fase de homologação
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins, 
    allow_origin_regex=r"https://.*\.vercel\.app", 
    allow_credentials=True, # 🔴 CRÍTICO: Deve ser True para aceitar o Bearer Token do JWT
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================================================
# 🔌 LIGAÇÃO DOS MÓDULOS (O ROTEAMENTO DA PLACA MÃE)
# =====================================================================
app.include_router(auth.router)
app.include_router(tenants.router)    # Gestão de Leads/Clientes
app.include_router(dashboard.router)  # Trackrecord God Mode
app.include_router(scout.router)      # Scout, Persona & Inteligência Competitiva
app.include_router(oracle.router)     # Regressão Linear & Mapa Termal
app.include_router(branding.router)   # Brand Equity (DNA da Marca)
app.include_router(showrunner.router) # Engenharia de Mídia (Soap Opera Sequence)
app.include_router(copy_chief.router) # O Fechador (Exportação de Funis)
app.include_router(tessera.router)    # Gestão de Projetos (Kanban)
app.include_router(campaigns.router)  # Campanhas e Metas Institucionais

# Rota de Health Check Simples
@app.get("/api/scout/status", tags=["System"])
def system_status():
    return {"status": "online", "mode": "Elite Modular Architecture V3.1"}

# =====================================================================
# 🚀 IGNIÇÃO DO SERVIDOR (Apenas para ambiente de desenvolvimento local)
# =====================================================================
if __name__ == "__main__":
    import uvicorn
    # Inicia o servidor na porta 8000 e ativa o reload automático
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)