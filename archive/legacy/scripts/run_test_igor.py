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
from modules.workers.worker_alchemist import AlchemistWorker
from modules.workers.worker_digital_strategist import DigitalStrategistWorker
from modules.scrapers.social_aggregator import SocialAggregator
from modules.brand_lock.persona_engineer import PersonaEngineer

load_dotenv()
if not os.getenv("OPENAI_API_KEY"):
    print("ERRO: OPENAI_API_KEY não encontrada no .env")
    exit(1)

# fix possible space in env var
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY").strip()

print("Iniciando Teste do Pipeline Completo para Igor ...")

try:
    init_db()
except:
    pass

db = SessionLocal()

user = db.query(User).filter_by(email="igor@test.com").first()
if not user:
    user = User(name="Igor", email="igor@test.com", hashed_password="xxx")
    db.add(user)
    db.commit()

tenant = db.query(Tenant).filter_by(social_handle="@igorvrtice").first()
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
    db.delete(tenant)
    db.commit()

tenant = Tenant(
    owner_id=user.id,
    name="Igor",
    social_handle="@igorvrtice",
    niche="Negócios e Marketing",
    keywords="como criar um siste, site de alta conversão, link da bio, como vender no instagram, como crescer no instagram",
    falsa_crenca="Virar especialista em Redes Sociais, Marketing é custo",
    maior_medo="O fracasso, ver o concorrente menos qualificado ter sucesso e a pessoa não",
    transformacao_desejada="Obter mais liberdade, paz e se sentir o profissional que realmente é, fugindo da sindrome de impostor"
)
db.add(tenant)
db.commit()

concorrentes_arrobas = ["betoaltenhofen", "soudaviribas", "augustobraga"]
for arroba in concorrentes_arrobas:
    comp = TrackedProfile(tenant_id=tenant.id, username=arroba, is_client_account=False)
    db.add(comp)
db.commit()

print("Cliente e Concorrentes cadastrados.")

print("Iniciando SocialAggregator (Web Sweep e Reddit)...")
ai = AIEngine()
scraper = SocialAggregator(db)
scraper.run_full_sweep(tenant.id)

print("Iniciando RMBC Profiling (Persona - Jungian Shadow)...")
try:
    persona_engine = PersonaEngineer(db)
    persona_json = persona_engine.engineer_persona(tenant.id)
    if not persona_json:
        raise Exception("Persona vazia")
    print(f"Persona Gerada. Sombra: {persona_json.get('jungian_shadow', {}).get('secret_shame', 'N/A')}")
except Exception as e:
    print(f"Erro ao instanciar PersonaEngineer: {e}. Usando mock.")
    persona_json = {
        "psychographics": {"identity_narrative": "Sou um profissional competente, mas não sei me vender e tenho síndrome do impostor."},
        "jungian_shadow": {"secret_shame": "Ver os concorrentes com piores produtos ganhando mais dinheiro.", "primal_desire": "Paz e validação profissional"},
        "enemy_matrix": {"internal_enemy": "Síndrome do impostor", "external_enemy": "Concorrentes barulhentos", "institutional_enemy": "Algoritmo"},
        "pain_and_friction": {"3am_nightmare": "Quebrar e ter que voltar para um emprego CLT", "failed_solutions": "Fazer curso de marketing que só ensina dancinha"},
        "job_to_be_done": "Criar uma estrutura profissional para vender sem parecer blogueirinho"
    }

new_dossier = PersonaDossier(
    tenant_id=tenant.id,
    macro_sentiment=persona_json.get("psychographics", {}).get("identity_narrative", "N/A"),
    core_desire=persona_json.get("jungian_shadow", {}).get("primal_desire", "N/A"),
    hidden_objection=persona_json.get("enemy_matrix", {}).get("external_enemy", "N/A"),
    awareness_level="Problem Aware",
    golden_quotes=persona_json
)
db.add(new_dossier)
db.commit()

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

print("Iniciando OODA Loop de Espionagem nos Concorrentes...")
tracked = db.query(TrackedProfile).filter_by(tenant_id=tenant.id, is_client_account=False).all()
for comp in tracked:
    fake_caption = "Aprenda a fazer marketing que dá resultado. Arrasta pra cima!"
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

product_brief = "Serviço 'Done-For-You' (DFY) de Construção de Link Pages. Não é um curso, mentoria ou guia. Nós faremos todo o trabalho técnico e entregaremos a Link Page pronta e profissional para o cliente usar, por um pagamento único de R$ 50,00, sem taxas de hospedagem ou domínio."
campaign_goal = "Vender exclusivamente o serviço DFY de Construção de Link Pages, enfatizando que faremos tudo para o cliente."

print("Iniciando Definição de Estratégia (CMO)...")
strategy_worker = StrategyWorker(os.getenv("OPENAI_API_KEY"))
strategy_worker.define_acquisition_strategy(tenant.id, product_brief=product_brief)
print("Estratégia de Funil definida.")

print("Iniciando The Showrunner (Copy Final)...")
showrunner = ShowrunnerWorker(os.getenv("OPENAI_API_KEY"))
showrunner.generate_master_narrative(tenant.id, product_brief=product_brief)

print("Iniciando The Alchemist Closer (Pilar 6)...")
alchemist = AlchemistWorker(os.getenv("OPENAI_API_KEY"))
alchemist.build_funnel_blueprint(tenant.id, product_brief=product_brief)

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

print("\nIniciando O Estrategista Digital (Delegação e Kanban)...")
strategist = DigitalStrategistWorker(os.getenv("OPENAI_API_KEY"))
strategist.build_and_deploy_strategy(tenant.id, campaign_goal)

print("TESTE DO PIPELINE COMPLETO CONCLUÍDO COM SUCESSO!")
