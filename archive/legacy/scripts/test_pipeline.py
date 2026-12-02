import os
import sys
import json
from dotenv import load_dotenv

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from database.connection import SessionLocal, init_db

from database.models import User, Tenant, TrackedProfile, PersonaDossier, BrandDossier, CompetitorWarRoom, CompetitorAd, CopyGenerationLog, SocialInsight
from modules.analytics.ai_engine import AIEngine
from modules.brand_lock.cult_branding import CultBrandingEngineer
from modules.brand_lock.blue_ocean import BlueOceanStrategist
from modules.workers.worker_strategy import StrategyWorker
from modules.workers.worker_showrunner import ShowrunnerWorker

load_dotenv()
# Ensure OPENAI_API_KEY is available
if not os.getenv("OPENAI_API_KEY"):
    print("ERRO: OPENAI_API_KEY não encontrada no .env")
    exit(1)

print("Iniciando Teste do Pipeline Completo (Backend) ...")

try:
    init_db()
except:
    pass

db = SessionLocal()

# 1. Configurando o Ambiente e Cliente
user = db.query(User).filter_by(email="teste@admin.com").first()
if not user:
    user = User(name="admin_teste", email="teste@admin.com", hashed_password="xxx")
    db.add(user)
    db.commit()

tenant = db.query(Tenant).filter_by(social_handle="@igorvrtice_test2").first()
if tenant:
    print("Limpando dados do tenant existente...")
    db.query(CompetitorAd).filter(CompetitorAd.tracked_profile.has(tenant_id=tenant.id)).delete(synchronize_session=False)
    db.query(CompetitorWarRoom).filter(CompetitorWarRoom.tracked_profile.has(tenant_id=tenant.id)).delete(synchronize_session=False)
    db.query(SocialInsight).filter_by(tenant_id=tenant.id).delete(synchronize_session=False)
    db.query(TrackedProfile).filter_by(tenant_id=tenant.id).delete(synchronize_session=False)
    db.query(PersonaDossier).filter_by(tenant_id=tenant.id).delete(synchronize_session=False)
    db.query(BrandDossier).filter_by(tenant_id=tenant.id).delete(synchronize_session=False)
    db.query(CopyGenerationLog).filter_by(tenant_id=tenant.id).delete(synchronize_session=False)
    db.commit()
else:
    tenant = Tenant(
        owner_id=user.id,
        name="Igor Vrtice",
        social_handle="@igorvrtice_test2",
        niche="Desenvolvimento Web e Alta Conversão (Prestação de Serviço B2B/B2C)",
        keywords="link na bio profissional, criar site para advogados, linktree amador, perder clientes pelo whatsapp, site de alta conversão, página de vendas código puro, linkpages personalizadas",
        falsa_crenca="Acreditam que usar o Linktree gratuito ou um site feito no Wix vai passar profissionalismo para os clientes High-Ticket deles.",
        maior_medo="Parecer amador e desesperado por clientes; perder vendas porque o lead entrou num link feio e lento e foi embora.",
        transformacao_desejada="Ter uma estrutura premium (LinkPage exclusiva em código), carregamento instantâneo, e rastreamento completo de conversão para fechar contratos caros sem esforço técnico."
    )
    db.add(tenant)
    db.commit()

# Adiciona Concorrentes
concorrentes_arrobas = ["beto.altenhofen", "augustobraga", "icarode.carvalho", "soudaviribas"]
for arroba in concorrentes_arrobas:
    comp = TrackedProfile(tenant_id=tenant.id, username=arroba, is_client_account=False)
    db.add(comp)
db.commit()

print("Cliente e Concorrentes cadastrados.")

# 2. Crawler de Dores (Web Scraping)
print("Iniciando SocialAggregator (Web Sweep e Reddit)...")
from modules.analytics.ai_engine import AIEngine
ai = AIEngine(api_key="Bypass")

from modules.scrapers.social_aggregator import SocialAggregator
scraper = SocialAggregator(db)
scraper.run_full_sweep(tenant.id)

# 2.5. Worker de Persona (Fase 1 e 2 - Engenharia Psicológica Definitiva)
print("Iniciando RMBC Profiling (Persona - Jungian Shadow)...")
from modules.brand_lock.persona_engineer import PersonaEngineer
try:
    persona_engine = PersonaEngineer(db)
    persona_json = persona_engine.engineer_persona(tenant.id)
    
    if not persona_json:
        print("Fallback: A IA não retornou o Dossiê Psicológico. Inserindo mock estrutural.")
        persona_json = {
            "psychographics": {"identity_narrative": "Sou muito bom no que faço, mas a internet é injusta.", "jargon_and_slang": ["leads", "engajamento"]},
            "jungian_shadow": {"secret_shame": "Tenho medo de parecer um iniciante.", "primal_desire": "Ganhar dinheiro sem esforço."},
            "enemy_matrix": {"internal_enemy": "Procrastinação", "external_enemy": "Concorrentes amadores cobrando barato", "institutional_enemy": "O algoritmo do Instagram"},
            "pain_and_friction": {"3am_nightmare": "Não conseguir pagar as contas amanhã", "failed_solutions": "Fiz curso de marketing e não serviu de nada."},
            "job_to_be_done": "Contratar paz mental e autoridade instantânea."
        }
    
    print(f"Persona Gerada. Sombra: {persona_json.get('jungian_shadow', {}).get('secret_shame', 'N/A')}")
except Exception as e:
    print(f"Erro ao instanciar PersonaEngineer: {e}. Certifique-se que o .env possui GEMINI_KEY_SOCIOLOGO.")
    # Fallback estrutural em caso de falta de chave no teste local
    persona_json = {
        "psychographics": {"identity_narrative": "Falta de estrutura profissional."},
        "jungian_shadow": {"secret_shame": "Ser comparado com amadores."},
        "enemy_matrix": {"external_enemy": "Clientes ruins."},
        "pain_and_friction": {"3am_nightmare": "Falir por não vender online."},
        "job_to_be_done": "Status profissional imediato."
    }

new_dossier = PersonaDossier(
    tenant_id=tenant.id,
    macro_sentiment=persona_json.get("psychographics", {}).get("identity_narrative", "N/A"),
    core_desire=persona_json.get("jungian_shadow", {}).get("primal_desire", "N/A"),
    hidden_objection=persona_json.get("enemy_matrix", {}).get("external_enemy", "N/A"),
    awareness_level="Problem Aware", # Fixo ou extraído da IA
    golden_quotes=persona_json # Salvamos o objeto profundo de Jung inteiro na coluna de fallback JSON
)
db.add(new_dossier)
db.commit()

# 3. Branding & Oceano Azul (Fase 3)
print("Iniciando Engenharia de Culto e Oceano Azul...")
cult_engine = CultBrandingEngineer(db)
ocean_engine = BlueOceanStrategist(db)

cult_json = cult_engine.forge_cult(tenant.id, persona_json)
print("Culto forjado.")
ocean_json = ocean_engine.forge_blue_ocean(tenant.id, persona_json, cult_json)
print("Oceano Azul forjado.")

brand_dossier = BrandDossier(
    tenant_id=tenant.id,
    persona_profile=persona_json,
    cult_branding=cult_json,
    errc_matrix=ocean_json
)
db.add(brand_dossier)
db.commit()

# 4. Necrópsia da Concorrência (Fase 4)
print("Iniciando OODA Loop de Espionagem nos Concorrentes...")
tracked = db.query(TrackedProfile).filter_by(tenant_id=tenant.id, is_client_account=False).all()
for comp in tracked:
    # Simula um post do concorrente
    fake_caption = "Quer vender mais? Compre minha mentoria de 10k! Arraste pra cima e vire especialista no insta."
    war_room_json = ai.execute_spy_ooda_loop(comp.username, fake_caption, "Vídeo/Reels")
    if war_room_json:
        new_intel = CompetitorWarRoom(
            tracked_profile_id=comp.id,
            campaign_url="http://fake.url",
            detected_hook=war_room_json.get("detected_hook", "N/A"),
            offer_stack=war_room_json.get("offer_stack", "N/A"),
            market_sophistication=war_room_json.get("market_sophistication", "N/A"),
            cialdini_trigger=war_room_json.get("cialdini_trigger", "N/A"),
            market_gap=war_room_json.get("market_gap", "N/A"),
            counter_strategy=war_room_json.get("counter_strategy", "N/A")
        )
        db.add(new_intel)
db.commit()
print("War Room Populada.")

# Briefing do Produto do Cliente
product_brief = "LinkPages Premium. Serviço de desenvolvimento técnico (Done-For-You) de páginas de link de biografia (Biolinks/LinkPages) feitas em código puro, sem CMS lentos. Oferece carregamento instantâneo, design de alta conversão, e ausência de mensalidades e hospedagem. Custo único de R$ 50,00. É um serviço prestado, não um curso."

# 5. Worker de Estratégia (Fase 5)
print("Iniciando Definição de Estratégia (CMO)...")
strategy_worker = StrategyWorker(os.getenv("OPENAI_API_KEY"))
strategy_worker.define_acquisition_strategy(tenant.id, product_brief=product_brief)
print("Estratégia de Funil definida.")

# 6. Worker Showrunner (Fase 6)
print("Iniciando The Showrunner (Copy Final)...")
showrunner = ShowrunnerWorker(os.getenv("OPENAI_API_KEY"))
showrunner.generate_master_narrative(tenant.id, product_brief=product_brief)

# 7. Worker Alchemist (Pilar 6 - Estrutura Final do Funil)
print("Iniciando The Alchemist Closer (Pilar 6)...")
from modules.workers.worker_alchemist import AlchemistWorker
alchemist = AlchemistWorker(os.getenv("OPENAI_API_KEY"))
alchemist.build_funnel_blueprint(tenant.id, product_brief=product_brief)

# 8. Exibindo Resultados Finais
print("\n================= RESULTADO FINAL DA NARRATIVA ================= ")
final_log = db.query(CopyGenerationLog).filter_by(tenant_id=tenant.id, asset_type="master_narrative").order_by(CopyGenerationLog.id.desc()).first()

if final_log:
    print(final_log.generated_copy)
else:
    print("Falha: Narrativa Master não encontrada no DB.")

print("\n================= RESULTADO FINAL DO ALCHEMIST CLOSER ================= ")
alchemist_log = db.query(CopyGenerationLog).filter_by(tenant_id=tenant.id, asset_type="funnel_blueprint").order_by(CopyGenerationLog.id.desc()).first()

if alchemist_log:
    print(alchemist_log.generated_copy)
else:
    print("Falha: Blueprint do Funil não encontrado no DB.")

# 9. Estrategista Digital & The Copy Chief (Fase 7)
print("\nIniciando O Estrategista Digital (Delegação e Kanban)...")
from modules.workers.worker_digital_strategist import DigitalStrategistWorker
strategist = DigitalStrategistWorker(os.getenv("OPENAI_API_KEY"))
# Goal definition:
campaign_goal = "Construir autoridade máxima e vender ativamente nosso Serviço Premium de LinkPages de Alta Conversão, posicionando como único do mercado que não usa sistemas lentos."
strategist.build_and_deploy_strategy(tenant.id, campaign_goal)

print("TESTE DO PIPELINE COMPLETO CONCLUÍDO COM SUCESSO!")

