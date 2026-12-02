import sys
import os
import json
import time
import logging
from datetime import datetime, timezone
from typing import List, Optional

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from dotenv import load_dotenv
from openai import OpenAI
from sqlalchemy.orm import Session
from database.connection import SessionLocal
from database.models import (
    Tenant, Campaign, CampaignBriefing, CampaignBlueprint, CampaignAsset,
    BrandDossier, ContentScript
)
from modules.taxonomy import get_taxonomy_prompt
from modules.campaign_engine.forgers.forge_ads import forge_ad_asset
from modules.campaign_engine.forgers.forge_emails import forge_email_asset
from modules.campaign_engine.forgers.forge_sales_copy import forge_sales_copy_asset
from modules.campaign_engine.forgers.forge_messaging import forge_messaging_asset
from modules.campaign_engine.forgers.forge_organic_social import forge_organic_social_asset

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

class CampaignForgeOrchestrator:
    """
    O ORQUESTRADOR MESTRE DE REDAÇÃO DE ATIVOS (Passo 4).
    Coordena a forja especializada de cada peça da campanha, roteando para
    o sub-worker correto com base no tipo de ativo (Ads, E-mails, LPs/VSL, WhatsApp, Orgânicos).
    """

    def __init__(self, model_name: str = "gpt-4o-mini"):
        load_dotenv()
        self.model_name = os.getenv("CAMPAIGN_AI_MODEL", model_name)
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            logging.warning("OPENAI_API_KEY não configurada no ambiente.")
            self.client = None
        else:
            self.client = OpenAI(api_key=api_key)

    def forge_single_asset(self, asset_id: int, db: Session = None) -> CampaignAsset:
        should_close = False
        if db is None:
            db = SessionLocal()
            should_close = True

        try:
            asset = db.query(CampaignAsset).filter(CampaignAsset.id == asset_id).first()
            if not asset:
                raise ValueError(f"CampaignAsset ID {asset_id} não encontrado.")

            campaign = db.query(Campaign).filter(Campaign.id == asset.campaign_id).first()
            briefing = db.query(CampaignBriefing).filter(CampaignBriefing.campaign_id == asset.campaign_id).first()
            blueprint = db.query(CampaignBlueprint).filter(CampaignBlueprint.campaign_id == asset.campaign_id).first()
            dossier = db.query(BrandDossier).filter(BrandDossier.tenant_id == asset.tenant_id).first()

            if not briefing or not blueprint:
                raise ValueError("A campanha precisa ter o Briefing (Passo 1) e o Blueprint (Passo 2) preenchidos antes da forja.")

            logging.info(f"🔨 Forjando ativo [{asset.asset_type.upper()}] '{asset.asset_name}' (ID: {asset.id})...")

            # Atualiza status para generating
            asset.status = "generating"
            db.commit()

            # Coleta Scripts do Vault referenciados (se houver)
            ref_scripts_data = []
            if asset.reference_script_ids:
                scripts = db.query(ContentScript).filter(ContentScript.id.in_(asset.reference_script_ids)).all()
                for s in scripts:
                    ref_scripts_data.append({
                        "id": s.id,
                        "format_type": s.format_type,
                        "hook": s.hook,
                        "script_body": (s.script_body or "")[:600],
                        "retention_framework": s.retention_framework,
                        "intent_tags": s.intent_tags
                    })

            # Montagem dos Dicionários de Contexto
            asset_data = {
                "id": asset.id,
                "asset_type": asset.asset_type.lower(),
                "asset_name": asset.asset_name,
                "funnel_stage": asset.funnel_stage,
                "awareness_level": asset.awareness_level,
                "intent_tags": asset.intent_tags or [],
                "copy_brief": asset.copy_brief or "",
                "priority": asset.priority
            }

            briefing_data = {
                "offer_name": briefing.offer_name,
                "offer_type": briefing.offer_type,
                "price_point": briefing.price_point or 0.0,
                "price_anchor": briefing.price_anchor or 0.0,
                "unique_mechanism": briefing.unique_mechanism,
                "transformation_promise": briefing.transformation_promise,
                "origin_story": briefing.origin_story,
                "guarantee": briefing.guarantee,
                "bonus_stack": briefing.bonus_stack or [],
                "persona_name": briefing.persona_name,
                "sophistication_level": briefing.sophistication_level,
                "current_situation": briefing.current_situation,
                "failed_attempts": briefing.failed_attempts,
                "internal_dialogue": briefing.internal_dialogue,
                "false_beliefs": briefing.false_beliefs or [],
                "lethal_objections": briefing.lethal_objections or [],
                "market_narrative": briefing.market_narrative,
                "counter_narrative": briefing.counter_narrative,
                "specialist_name": briefing.specialist_name,
                "specialist_archetype": briefing.specialist_archetype,
                "specialist_philosophy": briefing.specialist_philosophy
            }

            blueprint_data = {
                "big_idea": blueprint.big_idea or {},
                "funnel_blueprint": blueprint.funnel_blueprint or {}
            }

            dossier_data = {
                "persona_profile": dossier.persona_profile if dossier else {},
                "cult_branding": dossier.cult_branding if dossier else {}
            }

            taxonomy_prompt = get_taxonomy_prompt()

            # Roteamento por Tipo de Ativo
            atype = asset.asset_type.lower()
            if atype in ['ad_creative_video', 'ad_creative_image', 'ad_creative_carousel', 'retargeting_ads', 'ad_carousel']:
                content = forge_ad_asset(
                    self.client, self.model_name, asset_data, briefing_data,
                    blueprint_data, dossier_data, ref_scripts_data, taxonomy_prompt
                )
            elif atype in ['email_sequence', 'email', 'nurture_email']:
                content = forge_email_asset(
                    self.client, self.model_name, asset_data, briefing_data,
                    blueprint_data, dossier_data, ref_scripts_data, taxonomy_prompt
                )
            elif atype in ['landing_page', 'sales_page', 'vsl_script']:
                content = forge_sales_copy_asset(
                    self.client, self.model_name, asset_data, briefing_data,
                    blueprint_data, dossier_data, ref_scripts_data, taxonomy_prompt
                )
            elif atype in ['whatsapp_script', 'messaging']:
                content = forge_messaging_asset(
                    self.client, self.model_name, asset_data, briefing_data,
                    blueprint_data, dossier_data, ref_scripts_data, taxonomy_prompt
                )
            elif atype in ['organic_reel', 'organic_carousel', 'organic_static']:
                content = forge_organic_social_asset(
                    self.client, self.model_name, asset_data, briefing_data,
                    blueprint_data, dossier_data, ref_scripts_data, taxonomy_prompt
                )
            else:
                # Fallback para sales copy genérico
                content = forge_sales_copy_asset(
                    self.client, self.model_name, asset_data, briefing_data,
                    blueprint_data, dossier_data, ref_scripts_data, taxonomy_prompt
                )

            # Persistência do Conteúdo Gerado
            asset.content = content
            asset.status = "review"
            asset.ai_model_used = self.model_name
            asset.updated_at = datetime.now(timezone.utc)

            db.commit()
            db.refresh(asset)

            logging.info(f"✅ Ativo ID {asset.id} forjado com sucesso! Status: 'review'")
            return asset

        except Exception as e:
            if db:
                db.rollback()
            logging.error(f"❌ Erro ao forjar ativo ID {asset_id}: {str(e)}")
            if asset:
                asset.status = "draft"
                db.commit()
            raise e
        finally:
            if should_close and db:
                db.close()

    def forge_all_campaign_assets(
        self,
        campaign_id: int,
        only_drafts: bool = True,
        db: Session = None
    ) -> List[CampaignAsset]:
        should_close = False
        if db is None:
            db = SessionLocal()
            should_close = True

        try:
            query = db.query(CampaignAsset).filter(CampaignAsset.campaign_id == campaign_id)
            if only_drafts:
                query = query.filter(CampaignAsset.status == 'draft')

            assets_to_forge = query.order_by(CampaignAsset.id.asc()).all()
            logging.info(f"🚀 Iniciando forja em massa de {len(assets_to_forge)} ativos para Campaign ID: {campaign_id}")

            forged_list = []
            for a in assets_to_forge:
                try:
                    forged = self.forge_single_asset(a.id, db=db)
                    forged_list.append(forged)
                    time.sleep(1.5) # Intervalo seguro para rate limiting
                except Exception as ex:
                    logging.error(f"⚠️ Falha ao forjar ativo {a.id}: {ex}. Continuando com os próximos...")

            logging.info(f"🎉 Forja concluída! {len(forged_list)}/{len(assets_to_forge)} ativos prontos para revisão.")
            return forged_list

        finally:
            if should_close and db:
                db.close()

    def get_campaign_progress(self, campaign_id: int, db: Session = None) -> dict:
        should_close = False
        if db is None:
            db = SessionLocal()
            should_close = True

        try:
            assets = db.query(CampaignAsset).filter(CampaignAsset.campaign_id == campaign_id).all()
            total = len(assets)
            if total == 0:
                return {
                    "campaign_id": campaign_id,
                    "total_assets": 0,
                    "completed_count": 0,
                    "progress_percentage": 0.0,
                    "by_status": {}
                }

            status_counts = {}
            for a in assets:
                status_counts[a.status] = status_counts.get(a.status, 0) + 1

            completed = status_counts.get("review", 0) + status_counts.get("approved", 0) + status_counts.get("published", 0)
            percentage = round((completed / total) * 100, 1)

            return {
                "campaign_id": campaign_id,
                "total_assets": total,
                "completed_count": completed,
                "progress_percentage": percentage,
                "by_status": status_counts
            }
        finally:
            if should_close and db:
                db.close()
