import sys
import os

try:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

from dotenv import load_dotenv
load_dotenv()
# 🛡️ Ajuste Sênior de PATH absoluto para evitar Crash no Render (ModuleNotFoundError)

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy import text 
from contextlib import asynccontextmanager

# Imports Fundacionais do Banco de Dados
from database.connection import init_db, engine
from modules.prisma_engine.flags import is_prisma_enabled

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
    campaigns,     # <- Motor de Campanhas e Metas Institucionais
    campaign_architect, # <- Motor de Briefing Profundo de 8 Dígitos e Campanhas
    content_forge, # <- Motor de Criação de Conteúdo Social
    persona_engine, # <- Motor de Extração Massiva & Psicografia de Persona
    funnel,        # <- Motor de Funil de Vendas, Auditoria & Diagnóstico Orion (Desativado)
    checkup,       # <- Motor de Check-up Honesto de Presença Digital (D1)
    brand_memory_v2,  # <- Marco Zero 2.0: Brand Memory Governada (v2)
    decisions,        # <- Marco Zero 2.0: Decisões Estratégicas (v2)
    brand_health,     # <- Marco Zero 2.0: Brand Health 2 Camadas (v2)
    overview_v2,      # <- Marco Zero 2.0: Cockpit Overview & NBA (v2)
    copilot_v2,       # <- Marco Zero 2.0: Copilot Contextual (v2)
    asaas,
    client_portal,
    central,
    billing,
    radar,
    library,
    projects,
    content_studio,
    studio_calendar,
    studio_plans,
    studio_production,
    studio_extras,
    business_memory,
    integrations,
    instagram,
    community,
    prisma_study,
    prisma_research_core,
    copywriter_agent,
    conversion,
    scale,
    consultoria,
    public_simulator,
    market_xray,
    public_reports,
    whatsapp_attribution,
    public_research,
)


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
        from database.connection import SessionLocal
        from database.studio_v3_models import ensure_studio_v3_schema
        from modules.checkup.seed import seed_checkup_questionnaire_v1
        from modules.studio.calendar_engine import seed_official_calendar_events
        ensure_studio_v3_schema(engine)
        with SessionLocal() as db:
            seed_checkup_questionnaire_v1(db)
            seed_official_calendar_events(db)
        print("[INIT] Check-up Orion v1 e Calendario Comercial Estudio v3 verificados/semeados com sucesso.")
    except Exception as e:
        print(f"[INIT] Falha ao sincronizar tabelas/check-up: {e}")

    if is_prisma_enabled():
        try:
            from modules.prisma_engine.queue_manager import recover_orphaned_prisma_studies
            with SessionLocal() as prisma_db:
                rec = recover_orphaned_prisma_studies(
                    prisma_db,
                    start_worker="PYTEST_CURRENT_TEST" not in os.environ,
                )
            print(f"[INIT] PRISMA boot recovery: {rec}")
        except Exception as prisma_exc:
            print(f"[INIT] Aviso na recuperacao de fila PRISMA: {prisma_exc}")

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

            # 6. Injeção do Funil de Vendas, Auditoria & Diagnóstico Orion
            try:
                conn.execute(text("""
                    CREATE TABLE IF NOT EXISTS diagnostic_leads (
                        id SERIAL PRIMARY KEY,
                        lead_uuid VARCHAR(64) UNIQUE NOT NULL,
                        email VARCHAR(255) NOT NULL,
                        whatsapp VARCHAR(50),
                        q1_answer VARCHAR(10),
                        q2_answer VARCHAR(10),
                        q3_answer VARCHAR(10),
                        q4_answer VARCHAR(10),
                        q5_answer VARCHAR(10),
                        answers_payload JSON NOT NULL,
                        raw_score INTEGER NOT NULL,
                        final_score INTEGER NOT NULL,
                        benchmark_avg INTEGER DEFAULT 84,
                        risk_level VARCHAR(50) DEFAULT 'CRÍTICO',
                        estimated_leakage_pct INTEGER DEFAULT 68,
                        utm_source VARCHAR(100),
                        utm_medium VARCHAR(100),
                        utm_campaign VARCHAR(100),
                        utm_content VARCHAR(100),
                        utm_term VARCHAR(100),
                        referrer TEXT,
                        ip_address VARCHAR(50),
                        user_agent TEXT,
                        status VARCHAR(50) DEFAULT 'completed_diagnostic',
                        vsl_clicked_at TIMESTAMP WITH TIME ZONE,
                        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                    );
                """))
                conn.commit()
                print("[PATCH APLICADO] Tabela 'diagnostic_leads' validada. Funil de Auditoria ativado.")
            except Exception as e:
                conn.rollback()
                print(f"[PATCH] Aviso na tabela diagnostic_leads: {e}")
                
            # 7. Injeção da Arquitetura SaaS Orion (Drip Feed & Brand Assets & Chat)
            try:
                # Tenants Drip Feed
                conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS onboarding_completed_at TIMESTAMP WITH TIME ZONE;"))
                # Client Briefing Brand Assets
                conn.execute(text("ALTER TABLE client_briefings ADD COLUMN IF NOT EXISTS brand_colors JSON DEFAULT '[]'::json;"))
                conn.execute(text("ALTER TABLE client_briefings ADD COLUMN IF NOT EXISTS brand_typography JSON DEFAULT '{}'::json;"))
                conn.execute(text("ALTER TABLE client_briefings ADD COLUMN IF NOT EXISTS brand_logos JSON DEFAULT '[]'::json;"))
                conn.execute(text("ALTER TABLE client_briefings ADD COLUMN IF NOT EXISTS brand_references JSON DEFAULT '[]'::json;"))
                conn.execute(text("ALTER TABLE client_briefings ADD COLUMN IF NOT EXISTS brand_links JSON DEFAULT '[]'::json;"))
                
                # Direct Messages Table
                conn.execute(text("""
                    CREATE TABLE IF NOT EXISTS direct_messages (
                        id SERIAL PRIMARY KEY,
                        tenant_id INTEGER NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
                        sender_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                        content TEXT NOT NULL,
                        is_read BOOLEAN DEFAULT FALSE,
                        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                    );
                """))
                conn.commit()
                print("[PATCH APLICADO] Arquitetura SaaS Orion (Drip Feed, Assets, Chat) ativada.")
            except Exception as e:
                conn.rollback()
                print(f"[PATCH] Aviso na Arquitetura SaaS: {e}")
                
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
                subprocess.Popen([sys.executable, scheduler_path], close_fds=True)
                print("[SCHEDULER] Scheduler iniciado em processo paralelo.")
            except Exception as e:
                print(f"[SCHEDULER] Erro scheduler: {e}")

    # Descomente a linha abaixo caso queira que o script 'scheduler.py' rode junto com o servidor
    # threading.Thread(target=run_scheduler_delayed, daemon=True).start()

    print("[INIT] API Orion pronta para combate.")
    # [Bloco 7.1] Motor de Geração & Fila (Queue)
    try:
        with engine.connect() as conn:
            conn.execute(text("ALTER TABLE client_briefings ADD COLUMN IF NOT EXISTS generation_status VARCHAR(50) DEFAULT 'PENDING'"))
            conn.execute(text("ALTER TABLE client_briefings ADD COLUMN IF NOT EXISTS generation_started_at TIMESTAMP WITH TIME ZONE"))
            conn.execute(text("ALTER TABLE client_briefings ADD COLUMN IF NOT EXISTS generation_completed_at TIMESTAMP WITH TIME ZONE"))
            conn.execute(text("ALTER TABLE client_briefings ADD COLUMN IF NOT EXISTS generated_pdfs JSON"))
            conn.commit()
        print("[\u2713] Motor de Geração injetado (generation_status, timestamps, etc).")
    except Exception as e:
        print(f"[!] Erro ao injetar Motor de Geração: {e}")
        
    # 🚀 [Bloco 7.2] Dispara o Worker da Fila Assíncrono
    import subprocess
    queue_worker_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "queue_worker.py")
    if os.path.exists(queue_worker_path):
        try:
            subprocess.Popen([sys.executable, queue_worker_path], close_fds=True)
            print("[WORKER] Queue Worker do Motor V8 iniciado em background.")
        except Exception as e:
            print(f"[WORKER] Erro ao iniciar queue worker: {e}")
            
    yield
    print("[INIT] Encerrando aplicacao e limpando conexoes...")


# =====================================================================
# 🚀 APLICAÇÃO FASTAPI MESTRE
# =====================================================================
app = FastAPI(
    title="Marco Zero API",
    description="Plataforma de estudo de público, monitoramento de mercado e criação de conteúdo autoral",
    version="2.1.0",
    lifespan=lifespan
)

# =====================================================================
# 🛡️ CONFIGURAÇÃO DE CORS (Autorizações do Frontend — P0.5 Estrito)
# =====================================================================
_default_origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://orion-social-suite.vercel.app",
    "https://www.vrtice.com.br",
    "https://vrtice.com.br",
    "https://orion.vrtice.com.br",
    "https://marcozero.vrtice.com.br",
]
_extra_origins = [
    o.strip()
    for o in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",")
    if o.strip() and o.strip() != "*"
]
origins = list(dict.fromkeys(_default_origins + _extra_origins))

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"https://(.*\.vercel\.app|.*\.vrtice\.com\.br)",
    allow_credentials=True,  # 🔴 CRÍTICO: Deve ser True para aceitar o Bearer Token do JWT
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def _retired_prisma_endpoints_guard(request: Request, call_next):
    if not is_prisma_enabled():
        p = request.url.path
        if p.startswith("/api/business-memory/prisma-suggestions") or p.startswith("/api/studio/dossier/prisma"):
            return JSONResponse(status_code=410, content={"detail": "Módulo desativado."})
    return await call_next(request)


@app.exception_handler(Exception)
async def _unhandled_exception_with_cors(request, exc):
    import logging
    import re
    from fastapi.responses import JSONResponse

    logging.getLogger("marco_zero.api").exception("Unhandled exception on %s: %s", request.url.path, exc)
    origin = request.headers.get("origin", "")
    headers = {}
    if origin and (
        origin in origins
        or re.match(r"^https://(.*\.vercel\.app|.*\.vrtice\.com\.br)$", origin)
    ):
        headers["Access-Control-Allow-Origin"] = origin
        headers["Access-Control-Allow-Credentials"] = "true"
    return JSONResponse(status_code=500, content={"detail": "Erro interno no servidor."}, headers=headers)

# =====================================================================
# 🔌 LIGAÇÃO DOS MÓDULOS (O ROTEAMENTO DA PLACA MÃE)
# =====================================================================
app.include_router(auth.router)
app.include_router(tenants.router)    # Gestão de Leads/Clientes
app.include_router(dashboard.router)  # Trackrecord God Mode & Unit Economics (P0.2)
app.include_router(scout.router)      # Scout, Persona & Inteligência Competitiva
app.include_router(branding.router)   # Brand Equity (DNA da Marca)
app.include_router(campaigns.router)  # Campanhas e Metas Institucionais
app.include_router(campaign_architect.router) # Campaign Architect (Briefing e Campanhas)
if is_prisma_enabled():
    app.include_router(persona_engine.router) # Fachada depreciada RFC 8594 -> PRISMA v3
app.include_router(checkup.router)        # Check-up Honesto de Presença Digital (D1)

# P0.5: Routers legados desativados por padrão em produção (ative via ENABLE_LEGACY_ROUTERS=true se necessário)
if os.getenv("ENABLE_LEGACY_ROUTERS", "false").strip().lower() in {"1", "true", "yes", "on"}:
    app.include_router(oracle.router)
    app.include_router(showrunner.router)
    app.include_router(copy_chief.router)
    app.include_router(tessera.router)
    app.include_router(content_forge.router)
    app.include_router(funnel.router)
app.include_router(asaas.router)          # Asaas Webhook (Criação automática de usuários)
app.include_router(billing.router)        # Financeiro, Entitlements & Trial de 7 Dias
app.include_router(central.router)         # Central Orion (missoes e plano de 30 dias)
app.include_router(client_portal.router)  # Rotas do SaaS Orion para o Cliente Final
app.include_router(radar.router)          # Marco Zero: Radar de Mercado & Priorizacao
app.include_router(library.router)        # Marco Zero: Biblioteca Permanente & Swipe Files
app.include_router(projects.router)       # Marco Zero: Projetos, Kanban & Central de Execucao
app.include_router(content_studio.router) # Marco Zero: Estudio de Conteudo Estruturado
app.include_router(studio_calendar.router)# Marco Zero: Estudio v3 - Motor de Calendario Comercial & Ciclos de Venda
app.include_router(studio_plans.router)   # Marco Zero: Estudio v3 - Motor de Planejamento em 4 Horizontes
app.include_router(studio_production.router) # Marco Zero: Estudio v3 - Esteira de Producao em Lote Semanal
app.include_router(studio_extras.metrics_router)    # Estudio v3 - Metricas vivas / Plano vivo (Fase 5)
app.include_router(studio_extras.approvals_router)  # Estudio v3 - Aprovacao (Fase 6)
app.include_router(studio_extras.public_router)     # Estudio v3 - Link publico de aprovacao sem login (Fase 6)
app.include_router(studio_extras.exports_router)    # Estudio v3 - PDFs do plano e de avaliacao (Fase 6)
app.include_router(studio_extras.agency_router)     # Estudio v3 - Modo Agencia (Fase 7)
app.include_router(business_memory.router)# Marco Zero: Memoria Estrategica (Meu Negocio)
app.include_router(brand_memory_v2.router)  # Marco Zero 2.0: Brand Memory Governada (v2)
app.include_router(decisions.router)        # Marco Zero 2.0: Decisoes Estrategicas (v2)
app.include_router(brand_health.router)     # Marco Zero 2.0: Brand Health 2 Camadas (v2)
app.include_router(overview_v2.router)      # Marco Zero 2.0: Cockpit Overview & NBA (v2)
app.include_router(copilot_v2.router)       # Marco Zero 2.0: Copilot Contextual (v2)
app.include_router(integrations.router)   # Marco Zero: Auditoria de Conexoes & Integracoes
app.include_router(instagram.router)      # Marco Zero: Metricas & Sincronizacao Direta Apify
app.include_router(community.router)      # Marco Zero: Comunidade Exclusiva & Market de Networking
if is_prisma_enabled():
    app.include_router(prisma_study.router)   # Marco Zero: Motor PRISMA (Inteligencia de Mercado e Diferenciacao)
    app.include_router(prisma_research_core.router)  # PRISMA Research Core v1.1 (Etapa 3+: Ingestao Primaria & LGPD)
app.include_router(copywriter_agent.router) # Marco Zero Fase 3: Copywriter Dedicado por Cliente
app.include_router(conversion.router)     # Marco Zero: Conversao Pragmatica, Cofre de Provas & Relatorio Assinatura
app.include_router(scale.router)          # Marco Zero: Modo Partner White-Label, PMF Sean Ellis & Benchmarks LGPD
app.include_router(consultoria.router)    # Marco Zero: Consultoria Estratégica, Deck de Slides & 4 Dossiês em PDF
app.include_router(public_simulator.router) # Marco Zero: Simulador Público de Views em Tempo Real & Captura de Leads
app.include_router(market_xray.router)          # Marco Zero P1.1: Raio-X de Mercado Gratuito (Aquisição PLG)
app.include_router(public_reports.router)       # Marco Zero P1.2: Relatórios Compartilháveis (/r/[token])
app.include_router(whatsapp_attribution.router) # Marco Zero P1.4: Links WhatsApp (/w/[code]) & Métrica Norteadora (NSM)
app.include_router(public_research.router)      # Marco Zero P2.2: Marco Zero Research (/mercado/[slug])

@app.get("/api/growth/radar", include_in_schema=False)
def compat_growth_radar():
    return RedirectResponse(url="/api/radar/opportunities", status_code=307)

@app.get("/api/kanban/tasks", include_in_schema=False)
def compat_kanban_tasks():
    return RedirectResponse(url="/api/projects/tasks", status_code=307)

@app.get("/api/swipe", include_in_schema=False)
def compat_swipe():
    return RedirectResponse(url="/api/library/items", status_code=307)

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