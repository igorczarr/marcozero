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

def export_dossier():
    init_db()
    db = SessionLocal()
    
    campaign = db.query(Campaign).filter(Campaign.tenant_id == 4).order_by(Campaign.id.desc()).first()
    briefing = db.query(CampaignBriefing).filter(CampaignBriefing.campaign_id == campaign.id).first()
    blueprint = db.query(CampaignBlueprint).filter(CampaignBlueprint.campaign_id == campaign.id).first()
    assets = db.query(CampaignAsset).filter(CampaignAsset.campaign_id == campaign.id).order_by(CampaignAsset.id.asc()).all()
    
    dossier = {
        "campaign": {
            "id": campaign.id,
            "name": campaign.name,
            "objective": campaign.objective,
            "budget": campaign.budget,
            "status": campaign.status
        },
        "briefing": {
            "offer_name": briefing.offer_name,
            "offer_type": briefing.offer_type,
            "price_point": briefing.price_point,
            "price_anchor": briefing.price_anchor,
            "unique_mechanism": briefing.unique_mechanism,
            "transformation_promise": briefing.transformation_promise,
            "persona_name": briefing.persona_name,
            "revenue_goal": briefing.revenue_goal,
            "bonus_stack": briefing.bonus_stack,
            "guarantee": briefing.guarantee
        },
        "blueprint": {
            "big_idea": blueprint.big_idea,
            "funnel_blueprint": blueprint.funnel_blueprint
        },
        "assets": [
            {
                "id": a.id,
                "asset_name": a.asset_name,
                "asset_type": a.asset_type,
                "funnel_stage": a.funnel_stage,
                "awareness_level": a.awareness_level,
                "intent_tags": a.intent_tags,
                "copy_brief": a.copy_brief,
                "content": a.content,
                "status": a.status
            }
            for a in assets
        ]
    }
    
    out_path = os.path.join(BASE_DIR, "scratch", "campaign_dossier.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(dossier, f, ensure_ascii=False, indent=2)
        
    print(f"✅ Dossiê completo exportado para: {out_path} ({len(assets)} peças)")
    db.close()

if __name__ == "__main__":
    export_dossier()
