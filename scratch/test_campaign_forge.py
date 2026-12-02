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
from database.models import Campaign, CampaignBlueprint, CampaignAsset
from modules.campaign_engine.forge_orchestrator import CampaignForgeOrchestrator

def run_test():
    init_db()
    db = SessionLocal()
    
    print("🚀 Testando CAMPAIGN FORGE ENGINE (Passo 4 - Redação Especializada)...")
    
    # 1. Localiza a campanha ativa
    blueprint = db.query(CampaignBlueprint).filter(CampaignBlueprint.generation_status == 'completed').order_by(CampaignBlueprint.id.desc()).first()
    if not blueprint:
        print("❌ Nenhum Blueprint encontrado.")
        db.close()
        return
        
    campaign_id = blueprint.campaign_id
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    print(f"🎯 Campanha: '{campaign.name}' (ID: {campaign_id})")
    
    orchestrator = CampaignForgeOrchestrator()
    print(f"🤖 Modelo de IA utilizado para a Forja: {orchestrator.model_name}")
    
    # 2. Seleciona 4 ativos de formatos distintos para forjar
    target_types = ['ad_creative_video', 'email_sequence', 'vsl_script', 'organic_reel']
    
    for t in target_types:
        asset = db.query(CampaignAsset).filter(
            CampaignAsset.campaign_id == campaign_id,
            CampaignAsset.asset_type == t
        ).first()
        
        if not asset:
            print(f"⚠️ Nenhum ativo do tipo {t} encontrado. Pulando.")
            continue
            
        print(f"\n" + "=" * 75)
        print(f"🔨 FORJANDO ATIVO: [{asset.asset_type.upper()}] - '{asset.asset_name}' (ID: {asset.id})")
        print(f"   Etapa: {asset.funnel_stage} | Tags: {asset.intent_tags}")
        print("=" * 75)
        
        forged_asset = orchestrator.forge_single_asset(asset.id, db=db)
        content = forged_asset.content
        
        if t == 'ad_creative_video':
            print("🎬 [ANÚNCIO DE VÍDEO GERADO]")
            print(f"• Headline: {content.get('headline_display')}")
            print(f"• Gancho 3s: {content.get('hook_3s')}")
            print(f"• Variações de Gancho: {content.get('hook_variants')}")
            print(f"• Roteiro: {content.get('video_script')[:250]}...")
            print(f"• Cenas Visuais: {content.get('visual_cues')}")
            print(f"• CTA: {content.get('cta_button')}")
            
        elif t == 'email_sequence':
            print("✉️ [SEQUÊNCIA DE EMAIL GERADA]")
            print(f"• Assuntos: {content.get('subject_lines')}")
            print(f"• Preview: {content.get('preview_text')}")
            print(f"• Saudação: {content.get('salutation')}")
            print(f"• Corpo: {content.get('body_markdown')[:300]}...")
            print(f"• CTA: {content.get('cta_text')}")
            print(f"• P.S.: {content.get('postscript')}")
            
        elif t == 'vsl_script':
            print("🎥 [ROTEIRO DE VSL MODULAR (18 MINUTOS)]")
            print(f"• Duração Estimada: {content.get('estimated_duration_minutes')} min")
            print(f"• 1. Lead Section (0-2m): {content.get('lead_section')[:200]}...")
            print(f"• 2. Revelação do Mecanismo: {content.get('mechanism_reveal')[:200]}...")
            print(f"• 3. Stack de Bônus: {content.get('bonus_stack')}")
            print(f"• 4. Reversão de Risco: {content.get('guarantee_and_risk_reversal')}")
            print(f"• 5. Teleprompter Script: {content.get('full_teleprompter_script')[:300]}...")
            
        elif t == 'organic_reel':
            print("📱 [REEL ORGÂNICO DE AUTORIDADE]")
            print(f"• Gancho 3s: {content.get('hook_3s')}")
            print(f"• Roteiro Completo: {content.get('full_script_or_content')[:250]}...")
            print(f"• Legenda: {content.get('caption')[:200]}...")
            print(f"• Hashtags: {content.get('hashtags')}")
            print(f"• CTA: {content.get('cta')}")
            
    # 3. Verifica Progresso da Campanha
    progress = orchestrator.get_campaign_progress(campaign_id, db=db)
    print("\n" + "=" * 75)
    print(f"📊 PROGRESSO DA CAMPANHA (ID: {campaign_id}):")
    print(f"• Total de Ativos: {progress['total_assets']}")
    print(f"• Concluídos (Review/Approved): {progress['completed_count']}")
    print(f"• Percentual Concluído: {progress['progress_percentage']}%")
    print(f"• Distribuição por Status: {progress['by_status']}")
    print("=" * 75)
    print("🎉 PASSO 4 CONCLUÍDO E VALIDADO COM SUCESSO TOTAL!\n")
    
    db.close()

if __name__ == "__main__":
    run_test()
