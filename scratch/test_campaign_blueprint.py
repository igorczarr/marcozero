import sys
import os
import json

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv()

from database.connection import SessionLocal, init_db
from database.models import Campaign, CampaignBriefing, CampaignBlueprint
from modules.campaign_engine.worker_campaign_architect import CampaignArchitectWorker
from api.schemas import CampaignBlueprintResponse

def run_test():
    init_db()
    db = SessionLocal()
    
    print("🚀 Testando CAMPAIGN ARCHITECT WORKER (Passo 2)...")
    
    # 1. Localiza a campanha que possui Briefing
    briefing = db.query(CampaignBriefing).order_by(CampaignBriefing.id.desc()).first()
    if not briefing:
        print("❌ Nenhum CampaignBriefing encontrado. Execute o teste do Passo 1 primeiro.")
        db.close()
        return
        
    campaign_id = briefing.campaign_id
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    print(f"🎯 Campanha encontrada: '{campaign.name}' (ID: {campaign.id}) | Tenant ID: {campaign.tenant_id}")
    print(f"📦 Oferta: {briefing.offer_name} | Modelo de Funil: {briefing.funnel_model}")
    
    # 2. Executa o Worker
    worker = CampaignArchitectWorker()
    print(f"🤖 Acionando CampaignArchitectWorker com o modelo: {worker.model_name}...")
    
    blueprint = worker.generate_blueprint(campaign_id=campaign.id, db=db)
    
    # 3. Validação de Serialização Pydantic
    response_dto = CampaignBlueprintResponse.model_validate(blueprint)
    
    print("\n" + "=" * 70)
    print("🏛️ RESULTADO DA ARQUITETURA DE CAMPANHA GERADA (PASSO 2):")
    print("=" * 70)
    
    big_idea = response_dto.big_idea
    print("\n🔥 [OUTPUT 1: A BIG IDEA & TESE CONTRARIAN]")
    print(f"• Tese Central: {big_idea.get('statement')}")
    print(f"• Inimigo do Mercado: {big_idea.get('enemy_narrative')}")
    print(f"• Mecanismo Herói: {big_idea.get('hero_mechanism')}")
    print(f"• Arco Emocional: {big_idea.get('emotional_arc')}")
    print(f"• Tags de Intenção: {big_idea.get('core_intent_tags')}")
    
    funnel = response_dto.funnel_blueprint
    stages = funnel.get('stages', [])
    print(f"\n📐 [OUTPUT 2: FUNNEL BLUEPRINT] ({len(stages)} Etapas Mapeadas)")
    for s in stages:
        print(f"  Stage {s.get('stage_number')}: {s.get('stage_name')}")
        print(f"    - Objetivo: {s.get('objective')}")
        print(f"    - Consciência: {s.get('awareness_level')}")
        print(f"    - Ativos: {len(s.get('assets_required', []))} tipos requisitados")
        print(f"    - Gatilhos: {s.get('psychological_triggers')}")
        print(f"    - KPIs: {s.get('kpis')}")
    
    manifest = response_dto.asset_manifest
    print(f"\n📦 [OUTPUT 3: ASSET MANIFEST] ({len(manifest)} Ativos Mapeados no Inventário)")
    for idx, asset in enumerate(manifest, 1):
        print(f"  [{idx:02d}] {asset.get('asset_name')} ({asset.get('asset_type').upper()}) - Prioridade: {asset.get('priority', '').upper()}")
        print(f"       Etapa: {asset.get('funnel_stage')} | Nível: {asset.get('awareness_level')}")
        print(f"       Tags: {asset.get('intent_tags')}")
        print(f"       Copy Brief: {asset.get('copy_brief')[:140]}...")
        if asset.get('reference_script_ids'):
            print(f"       🔗 Scripts do Vault Conectados: {asset.get('reference_script_ids')}")
    
    print("\n" + "=" * 70)
    print(f"Status no Banco: Campaign.status = '{campaign.status}' | Blueprint.generation_status = '{blueprint.generation_status}'")
    print("🎉 PASSO 2 CONCLUÍDO E VALIDADO COM SUCESSO TOTAL!\n")
    
    db.close()

if __name__ == "__main__":
    run_test()
