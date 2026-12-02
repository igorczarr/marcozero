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
from database.models import Campaign, CampaignBriefing, CampaignBlueprint, CampaignAsset
from modules.campaign_engine.forge_orchestrator import CampaignForgeOrchestrator

def execute_full_campaign_for_igor():
    init_db()
    db = SessionLocal()
    
    print("🚀 INICIANDO EXECUÇÃO COMPLETA DA CAMPANHA REAL PARA IGOR / VRTICE (TENANT 4)...")
    
    campaign = db.query(Campaign).filter(Campaign.tenant_id == 4).order_by(Campaign.id.desc()).first()
    if not campaign:
        print("❌ Nenhuma campanha encontrada para Tenant 4.")
        db.close()
        return
        
    print(f"🎯 Campanha: '{campaign.name}' (ID: {campaign.id})")
    
    orchestrator = CampaignForgeOrchestrator()
    
    # 1. Forjar todos os ativos pendentes (status='draft')
    print("\n🔨 Executando Forja em Massa dos ativos pendentes...")
    forged = orchestrator.forge_all_campaign_assets(campaign_id=campaign.id, only_drafts=True, db=db)
    print(f"✅ Forjados com sucesso: {len(forged)} novos ativos!")
    
    # 2. Obter Progresso e Listar todos os 13 Ativos com seus conteúdos
    progress = orchestrator.get_campaign_progress(campaign_id=campaign.id, db=db)
    all_assets = db.query(CampaignAsset).filter(CampaignAsset.campaign_id == campaign.id).order_by(CampaignAsset.id.asc()).all()
    
    print("\n" + "=" * 80)
    print(f"🏛️ RELATÓRIO EXECUTIVO DA CAMPANHA 100% FORJADA ({progress['completed_count']}/{progress['total_assets']} ATIVOS CONCLUÍDOS):")
    print("=" * 80)
    
    for idx, a in enumerate(all_assets, 1):
        content = a.content or {}
        print(f"\n--------------------------------------------------------------------------------")
        print(f"📌 ATIVO {idx:02d} | [{a.asset_type.upper()}] {a.asset_name}")
        print(f"   Etapa: {a.funnel_stage} | Consciência: {a.awareness_level} | Status: {a.status.upper()}")
        print(f"   Tags: {a.intent_tags}")
        
        if a.asset_type in ['ad_creative_video', 'ad_creative_image', 'ad_creative_carousel', 'retargeting_ads', 'ad_carousel']:
            if content.get('headline_display'):
                print(f"   • Headline: {content.get('headline_display')}")
            if content.get('hook_3s'):
                print(f"   • Gancho 3s: {content.get('hook_3s')}")
            if content.get('hook_variants'):
                print(f"   • Variações: {content.get('hook_variants')}")
            if content.get('video_script'):
                print(f"   • Roteiro: {content.get('video_script')[:200]}...")
            if content.get('caption'):
                print(f"   • Legenda: {content.get('caption')[:150]}...")
            if content.get('cta_button'):
                print(f"   • CTA: {content.get('cta_button')}")
                
        elif a.asset_type in ['email_sequence', 'email', 'nurture_email']:
            print(f"   • Assuntos: {content.get('subject_lines')}")
            print(f"   • Preview: {content.get('preview_text')}")
            print(f"   • Corpo: {content.get('body_markdown', '')[:250]}...")
            print(f"   • CTA: {content.get('cta_text')}")
            print(f"   • P.S.: {content.get('postscript')}")
            
        elif a.asset_type == 'vsl_script':
            print(f"   • Duração: {content.get('estimated_duration_minutes')} min")
            print(f"   • Lead (0-2m): {content.get('lead_section', '')[:200]}...")
            print(f"   • Mecanismo: {content.get('mechanism_reveal', '')[:200]}...")
            print(f"   • Stack de Bônus: {content.get('bonus_stack')}")
            print(f"   • Teleprompter: {content.get('full_teleprompter_script', '')[:250]}...")
            
        elif a.asset_type in ['landing_page', 'sales_page']:
            if content.get('headline'):
                print(f"   • Headline: {content.get('headline')}")
            if content.get('subheadline'):
                print(f"   • Subheadline: {content.get('subheadline')}")
            if content.get('bullet_points'):
                print(f"   • Bullets: {content.get('bullet_points')}")
            if content.get('optin_button_text'):
                print(f"   • Botão: {content.get('optin_button_text')}")
            if content.get('hero_headline'):
                print(f"   • Hero Headline: {content.get('hero_headline')}")
            if content.get('deliverables_modules'):
                print(f"   • Módulos Entregáveis: {content.get('deliverables_modules')}")
            if content.get('bonus_stack_section'):
                print(f"   • Bônus Ancorados: {content.get('bonus_stack_section')}")
            if content.get('final_cta_button'):
                print(f"   • Botão Final: {content.get('final_cta_button')}")
                
        elif a.asset_type in ['organic_reel', 'organic_carousel']:
            if content.get('hook_3s'):
                print(f"   • Gancho 3s: {content.get('hook_3s')}")
            if content.get('full_script_or_content'):
                print(f"   • Conteúdo: {content.get('full_script_or_content', '')[:200]}...")
            if content.get('carousel_slides'):
                print(f"   • Slides: {content.get('carousel_slides')}")
            if content.get('cta'):
                print(f"   • CTA: {content.get('cta')}")
                
    print("\n" + "=" * 80)
    print("🎉 EXECUÇÃO COMPLETA DA CAMPANHA CONCLUÍDA COM SUCESSO TOTAL!")
    print("=" * 80 + "\n")
    
    db.close()

if __name__ == "__main__":
    execute_full_campaign_for_igor()
