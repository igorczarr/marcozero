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

def check_igor_campaign():
    init_db()
    db = SessionLocal()
    
    campaigns = db.query(Campaign).filter(Campaign.tenant_id == 4).all()
    print(f"Campanhas do Igor (Tenant 4): {len(campaigns)}")
    
    for c in campaigns:
        print(f"\n--- CAMPAIGN ID: {c.id} | Nome: {c.name} | Status: {c.status} ---")
        briefing = db.query(CampaignBriefing).filter(CampaignBriefing.campaign_id == c.id).first()
        if briefing:
            print(f"• Oferta: {briefing.offer_name} ({briefing.offer_type}) | Preço: R$ {briefing.price_point:,.2f}")
            print(f"• Mecanismo: {briefing.unique_mechanism}")
            print(f"• Promessa: {briefing.transformation_promise}")
            print(f"• Avatar: {briefing.persona_name} ({briefing.sophistication_level})")
            print(f"• Meta Faturamento: R$ {briefing.revenue_goal:,.2f}")
        
        assets = db.query(CampaignAsset).filter(CampaignAsset.campaign_id == c.id).all()
        print(f"• Total de Ativos no Banco: {len(assets)}")
        for a in assets:
            has_content = "Redigido ✅" if a.content else "Pendente ⏳"
            print(f"   [{a.id:02d}] {a.asset_name} ({a.asset_type}) -> Status: {a.status.upper()} | {has_content}")
            
    db.close()

if __name__ == "__main__":
    check_igor_campaign()
