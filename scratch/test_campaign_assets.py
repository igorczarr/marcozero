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
from api.schemas import CampaignAssetResponse

def run_test():
    init_db()
    db = SessionLocal()
    
    print("🚀 Testando CAMPAIGN ASSET & MATERIALIZAÇÃO POLIMÓRFICA (Passo 3)...")
    
    # 1. Carrega a Campanha e seu Blueprint gerado no Passo 2
    blueprint = db.query(CampaignBlueprint).filter(CampaignBlueprint.generation_status == 'completed').order_by(CampaignBlueprint.id.desc()).first()
    if not blueprint:
        print("❌ Nenhum Blueprint concluído encontrado. Execute o Passo 2 primeiro.")
        db.close()
        return
        
    campaign_id = blueprint.campaign_id
    tenant_id = blueprint.tenant_id
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    print(f"🎯 Campanha: '{campaign.name}' (ID: {campaign_id}) | Tenant ID: {tenant_id}")
    print(f"📦 Manifest contém {len(blueprint.asset_manifest)} ativos planejados.")
    
    # 2. Materialização dos Ativos no Banco de Dados (Sync)
    print("\n⚡ Sincronizando e materializando ativos do Manifest na tabela campaign_assets...")
    
    # Limpa ativos anteriores do teste se existirem
    db.query(CampaignAsset).filter(CampaignAsset.campaign_id == campaign_id).delete()
    db.commit()
    
    created_assets = []
    for item in blueprint.asset_manifest:
        asset = CampaignAsset(
            campaign_id=campaign_id,
            tenant_id=tenant_id,
            asset_type=item.get("asset_type", "ad_creative_video"),
            asset_name=item.get("asset_name"),
            funnel_stage=item.get("funnel_stage", "Topo de Funil"),
            awareness_level=item.get("awareness_level", "FUNNEL_UNAWARE"),
            intent_tags=item.get("intent_tags", []),
            priority=item.get("priority", "high"),
            content={},
            copy_brief=item.get("copy_brief"),
            reference_script_ids=item.get("reference_script_ids", []),
            status="draft"
        )
        db.add(asset)
        created_assets.append(asset)
        
    db.commit()
    print(f"✅ {len(created_assets)} registros CampaignAsset criados com status='draft'!")
    
    # 3. Teste de Polimorfismo: Simulando injeção de cópias completas para formatos distintos
    print("\n🧪 Testando injeção de conteúdos polimórficos (Email vs Landing Page vs Ad)...")
    
    # Simula redação de um Email
    email_asset = db.query(CampaignAsset).filter(
        CampaignAsset.campaign_id == campaign_id,
        CampaignAsset.asset_type == 'email_sequence'
    ).first()
    
    if email_asset:
        email_asset.content = {
            "subject": "A mentira de postar 3x ao dia (e como sair dessa roda dos ratos)",
            "preview_text": "O marketing tradicional te ensinou a ser um criador de conteúdo exausto...",
            "body": "Se você ainda passa 4 horas do seu dia gravando vídeos rasos esperando que o algoritmo tenha piedade do seu faturamento, leia com atenção.\n\nO que ninguém te conta é que audiência desqualificada não paga contas. O Método do Fosso Competitivo foi desenhado para quem quer faturar alto sem ser escravo da tela.",
            "cta_text": "Acesse a Masterclass Secreta",
            "cta_url": "https://orion.com/masterclass-fosso"
        }
        email_asset.status = "review"
        email_asset.ai_model_used = "gpt-4o"
        db.commit()
        db.refresh(email_asset)
        print(f"  ✉️ Email [{email_asset.asset_name}] atualizado com conteúdo polimórfico (Status: {email_asset.status}).")
    
    # Simula redação de uma Landing Page
    lp_asset = db.query(CampaignAsset).filter(
        CampaignAsset.campaign_id == campaign_id,
        CampaignAsset.asset_type == 'landing_page'
    ).first()
    
    if lp_asset:
        lp_asset.content = {
            "headline": "PARE DE ALIMENTAR O ALGORITMO. CONSTRUA UM FOSSO COMPETITIVO INTRANSPONÍVEL.",
            "subheadline": "A engenharia exata para infoprodutores escalarem para 8 dígitos com previsibilidade e retenção de LTV.",
            "bullet_points": [
                "Como transformar leads céticos em compradores de alto ticket em menos de 18 minutos.",
                "O fim da dependência de dancinhas: o protocolo de retenção baseado em dados.",
                "A anatomia dos 500+ scripts testados em campo."
            ],
            "cta_text": "GARANTIR MEU ACESSO ANTECIPADO",
            "guarantee_badge": "Garantia Incondicional de 30 Dias"
        }
        lp_asset.status = "review"
        lp_asset.ai_model_used = "gpt-4o"
        db.commit()
        db.refresh(lp_asset)
        print(f"  📄 Landing Page [{lp_asset.asset_name}] atualizada com conteúdo polimórfico (Status: {lp_asset.status}).")
        
    # 4. Validação de Listagem e Serialização Pydantic
    all_assets = db.query(CampaignAsset).filter(CampaignAsset.campaign_id == campaign_id).order_by(CampaignAsset.id.asc()).all()
    
    print("\n" + "=" * 75)
    print(f"🏛️ INVENTÁRIO POLIMÓRFICO DE ATIVOS PERSISTIDOS ({len(all_assets)} Peças no Banco):")
    print("=" * 75)
    
    for a in all_assets:
        dto = CampaignAssetResponse.model_validate(a)
        content_preview = f" (Conteúdo Redigido: {list(dto.content.keys())})" if dto.content else " (Slot Vazio - Aguardando Redação)"
        print(f"• ID {dto.id:02d} | [{dto.asset_type.upper()}] {dto.asset_name}")
        print(f"    - Etapa: {dto.funnel_stage} | Nível: {dto.awareness_level} | Status: {dto.status.upper()}{content_preview}")
        if dto.reference_script_ids:
            print(f"    - 🔗 Scripts Conectados: {dto.reference_script_ids}")
            
    print("\n" + "=" * 75)
    print("🎉 PASSO 3 CONCLUÍDO E VALIDADO COM SUCESSO TOTAL!\n")
    db.close()

if __name__ == "__main__":
    run_test()
