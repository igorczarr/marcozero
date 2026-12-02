import sys
import os
import json
import logging
from datetime import datetime, timezone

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
    Tenant, Campaign, CampaignBriefing, CampaignBlueprint,
    BrandDossier, AudienceIntel, ContentScript
)
from modules.taxonomy import get_taxonomy_prompt, get_all_tag_keys

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

class CampaignArchitectWorker:
    """
    O CÉREBRO ESTRATÉGICO DE CAMPANHAS (Passo 2).
    Consome o Briefing de 8 Dígitos + Brand Dossier + Vault de Scripts + Taxonomia
    e gera a Big Idea, o Funnel Blueprint e o Asset Manifest completo.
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

    def _call_llm_json(self, system_prompt: str, user_prompt: str, temperature: float = 0.6) -> dict:
        """Executa chamada com enforce de JSON estruturado."""
        if not self.client:
            raise RuntimeError("Cliente OpenAI não inicializado. Verifique a chave OPENAI_API_KEY.")
        
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"},
            temperature=temperature
        )
        content = response.choices[0].message.content
        return json.loads(content)

    def generate_blueprint(self, campaign_id: int, db: Session = None) -> CampaignBlueprint:
        should_close = False
        if db is None:
            db = SessionLocal()
            should_close = True

        try:
            logging.info(f"🏛️ Iniciando Arquitetura de Campanha para Campaign ID: {campaign_id}")

            # 1. Carregar Campanha e Briefing
            campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
            if not campaign:
                raise ValueError(f"Campanha ID {campaign_id} não encontrada.")

            briefing = db.query(CampaignBriefing).filter(CampaignBriefing.campaign_id == campaign_id).first()
            if not briefing:
                raise ValueError(f"CampaignBriefing não encontrado para a Campanha ID {campaign_id}. Complete o Passo 1 primeiro.")

            tenant_id = campaign.tenant_id
            tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()

            # 2. Carregar Contexto Auxiliar (Brand Dossier, Audience Intel, Vault Scripts)
            dossier = db.query(BrandDossier).filter(BrandDossier.tenant_id == tenant_id).first()
            dossier_data = {
                "persona_profile": dossier.persona_profile if dossier else {},
                "cult_branding": dossier.cult_branding if dossier else {}
            }

            intel_records = db.query(AudienceIntel).filter(AudienceIntel.tenant_id == tenant_id).order_by(AudienceIntel.relevance_score.desc()).limit(15).all()
            intel_data = [
                {"type": i.intel_type, "topic": i.topic, "description": i.description, "score": i.relevance_score}
                for i in intel_records
            ]

            vault_scripts = db.query(ContentScript).filter(
                ContentScript.tenant_id == tenant_id,
                ContentScript.status == 'vault'
            ).all()
            vault_summary = [
                {
                    "id": s.id,
                    "format_type": s.format_type,
                    "hook": s.hook[:120],
                    "framework": s.retention_framework,
                    "intent_tags": s.intent_tags or []
                }
                for s in vault_scripts
            ]

            taxonomy_prompt = get_taxonomy_prompt()

            # Atualiza status para generating
            blueprint = db.query(CampaignBlueprint).filter(CampaignBlueprint.campaign_id == campaign_id).first()
            if not blueprint:
                blueprint = CampaignBlueprint(
                    campaign_id=campaign_id,
                    tenant_id=tenant_id,
                    generation_status="generating",
                    ai_model_used=self.model_name
                )
                db.add(blueprint)
                db.flush()
            else:
                blueprint.generation_status = "generating"
                blueprint.ai_model_used = self.model_name
                db.flush()

            # =========================================================================
            # FASE 1: GERAÇÃO DA BIG IDEA (A Tese Central Inquebrável)
            # =========================================================================
            logging.info("🧠 [FASE 1/3] Sintetizando a Big Idea e a Tese Contrarian...")
            
            sys_prompt_big_idea = f"""Você é o Diretor Criativo e Mestre em Copywriting de Campanhas de 8 Dígitos do Orion Social Suite.
Sua missão é sintetizar a BIG IDEA inquebrável da campanha. A Big Idea é a tese central que conecta a dor profunda, a falsa crença, o mecanismo único do produto e a contra-narrativa de mercado.

DIRETRIZES FUNDAMENTAIS:
1. ZERO CLICHÊS DE GURU: Proibido usar jargões fáceis. O tom deve ser de alta sofisticação intelectual, direto, técnico e cirúrgico.
2. POLARIZAÇÃO ESTRATÉGICA: Defina com clareza o INIMIGO COMUM (a narrativa padrão/errada do mercado) e estabeleça o MECANISMO ÚNICO como a única saída lógica.
3. CONEXÃO RIGOROSA: Amarre as dores não ditas da persona à promessa de transformação.

{taxonomy_prompt}

Retorne OBRIGATORIAMENTE um JSON com esta estrutura:
{{
  "statement": "A frase-tese nuclear da campanha (forte, memorável, contrarian)",
  "rationale": "Justificativa estratégica detalhada: por que essa tese destrói a inércia e convence a persona?",
  "enemy_narrative": "A mentira/narrativa dominante do mercado que estamos combatendo friamente",
  "hero_mechanism": "Como o Mecanismo Único do especialista atua como a solução definitiva",
  "emotional_arc": "A jornada de estados emocionais do prospect: Início (Desconfiança/Ceticismo) -> Meio (Iluminação/Tensão) -> Fim (Certeza/Ação)",
  "core_intent_tags": ["Lista de 3 a 5 tags da taxonomia acima que definem a Big Idea"]
}}"""

            user_prompt_big_idea = f"""
--- DADOS DA OFERTA (BRIEFING) ---
Nome da Oferta: {briefing.offer_name} ({briefing.offer_type})
Preço: R$ {briefing.price_point:,.2f} (Âncora: R$ {briefing.price_anchor or 0:,.2f})
Mecanismo Único: {briefing.unique_mechanism}
Promessa Central: {briefing.transformation_promise}
História de Origem: {briefing.origin_story or 'N/A'}
Garantia: {briefing.guarantee or 'Padrão'}

--- PERSONA & MERCADO ---
Avatar: {briefing.persona_name} (Nível: {briefing.sophistication_level})
Situação Atual: {briefing.current_situation}
Tentativas Frustradas: {briefing.failed_attempts}
Monólogo Interior: {briefing.internal_dialogue}
Falsas Crenças: {json.dumps(briefing.false_beliefs or [], ensure_ascii=False)}
Objeções Letais: {json.dumps(briefing.lethal_objections or [], ensure_ascii=False)}

--- POSICIONAMENTO E CONCORRÊNCIA ---
Narrativa Dominante do Mercado: {briefing.market_narrative or 'N/A'}
Contra-Narrativa Proposta: {briefing.counter_narrative or 'N/A'}
Especialista: {briefing.specialist_name} ({briefing.specialist_archetype})
Filosofia: {briefing.specialist_philosophy or 'N/A'}

--- DOSSIÊ DA MARCA ---
{json.dumps(dossier_data, ensure_ascii=False)[:1000]}
"""

            big_idea_result = self._call_llm_json(sys_prompt_big_idea, user_prompt_big_idea, temperature=0.7)
            logging.info(f"✅ Big Idea sintetizada: '{big_idea_result.get('statement')}'")

            # =========================================================================
            # FASE 2: ARQUITETURA DO FUNNEL BLUEPRINT (Etapa por Etapa)
            # =========================================================================
            logging.info("📐 [FASE 2/3] Construindo o Funnel Blueprint com métricas e etapas...")

            sys_prompt_funnel = f"""Você é o Arquiteto de Funis Sênior de Campanhas Milionárias.
Com base no modelo de funil selecionado ({briefing.funnel_model}) e na Big Idea gerada, construa o BLUEPRINT COMPLETO do funil de conversão.

DIRETRIZES:
1. Mapeie todas as fases do funil ({briefing.funnel_model}) cobrindo Topo, Meio, Fundo e Remarketing.
2. Cada etapa deve listar os ativos necessários, nível de consciência de Schwartz, gatilhos psicológicos e KPIs.
3. Respeite os orçamentos e prazos definidos no Briefing.

{taxonomy_prompt}

Retorne OBRIGATORIAMENTE um JSON com esta estrutura:
{{
  "funnel_summary": "Resumo executivo do fluxo do funil e arquitetura de tráfego",
  "total_estimated_reach": "Estimativa de alcance total com o orçamento",
  "stages": [
    {{
      "stage_number": 1,
      "stage_name": "Nome da Etapa (ex: Interrupção e Doutrinação Topo)",
      "objective": "Objetivo tático específico",
      "awareness_level": "Nível de Consciência (ex: FUNNEL_PROBLEM_AWARE)",
      "traffic_sources": ["Fontes de tráfego aplicáveis nesta etapa"],
      "assets_required": [
        {{"type": "ad_creative_video", "quantity": 3, "description": "Descrição específica da peça"}},
        {{"type": "landing_page", "quantity": 1, "description": "LP de captura com headline contrarian"}}
      ],
      "psychological_triggers": ["PSY_COMMON_ENEMY", "PSY_CURIOSITY"],
      "kpis": {{"primary_metric": "CPL", "target_value": "R$ 12,00"}},
      "copy_brief": "Instruções diretas para a equipe de redação sobre o tom e ângulo desta etapa"
    }}
  ]
}}"""

            user_prompt_funnel = f"""
--- BIG IDEA DA CAMPANHA ---
Tese: {big_idea_result.get('statement')}
Vilão (Enemy): {big_idea_result.get('enemy_narrative')}
Mecanismo: {big_idea_result.get('hero_mechanism')}
Arco Emocional: {big_idea_result.get('emotional_arc')}

--- DADOS DO FUNIL & METAS ---
Modelo: {briefing.funnel_model}
Orçamento Total: R$ {briefing.total_budget:,.2f}
Meta de Faturamento: R$ {briefing.revenue_goal:,.2f}
Meta de Leads: {briefing.leads_goal}
Fontes de Tráfego: {json.dumps(briefing.traffic_sources or [], ensure_ascii=False)}
Camadas de Retargeting: {json.dumps(briefing.retargeting_layers or [], ensure_ascii=False)}
Stack de Valor (Bônus & Provas): {json.dumps(briefing.bonus_stack or [], ensure_ascii=False)}
Cronograma: Aquecimento em {briefing.warmup_start} | Abertura: {briefing.cart_open} | Fechamento: {briefing.cart_close}
"""

            funnel_result = self._call_llm_json(sys_prompt_funnel, user_prompt_funnel, temperature=0.6)
            logging.info(f"✅ Funnel Blueprint construído com {len(funnel_result.get('stages', []))} etapas.")

            # =========================================================================
            # FASE 3: INVENTÁRIO DO ASSET MANIFEST (Cruzamento com Vault de Scripts)
            # =========================================================================
            logging.info("📦 [FASE 3/3] Forjando o Asset Manifest e cruzando com o Vault de Scripts...")

            sys_prompt_manifest = f"""Você é o Diretor de Produção e Copy Chief de Elite.
Sua missão é desdobrar o Funnel Blueprint e a Big Idea em uma LISTA EXAUSTIVA E PRECISA DE TODOS OS ATIVOS (Asset Manifest) que devem ser forjados para a campanha.

TIPOS DE ATIVOS PERMITIDOS:
- 'ad_creative_video' (Anúncio em vídeo)
- 'ad_creative_carousel' (Anúncio em carrossel)
- 'ad_creative_image' (Anúncio estático)
- 'landing_page' (Página de Captura / Opt-in)
- 'vsl_script' (Script de Vídeo de Vendas)
- 'sales_page' (Página de Vendas / Checkout)
- 'email_sequence' (E-mail de Aquecimento / Vendas / Recuperação)
- 'whatsapp_script' (Mensagem de Fechamento / Recuperação)
- 'organic_reel' (Reel Orgânico de Aquecimento / Prova)
- 'organic_carousel' (Carrossel Orgânico de Autoridade)

DIRETRIZES DE RETENÇÃO E MATCHING:
1. Para cada ativo, defina com precisão o objetivo, o gancho/briefing, o nível de consciência e as Omni-Tags.
2. Analise os scripts disponíveis no VAULT do cliente ({len(vault_summary)} scripts disponíveis) e indique IDs de scripts que servem de esqueleto narrativo quando houver afinidade temática.
3. Atribua prioridades claras ('critical', 'high', 'medium').

{taxonomy_prompt}

Retorne OBRIGATORIAMENTE um JSON com esta estrutura:
{{
  "total_assets_count": 15,
  "asset_manifest": [
    {{
      "asset_type": "ad_creative_video",
      "asset_name": "Ad #01 - Quebra de Padrão Contra Dancinhas",
      "funnel_stage": "Topo de Funil - Tráfego Frio",
      "awareness_level": "FUNNEL_PROBLEM_AWARE",
      "intent_tags": ["MACRO_DIRECT_SALES", "ARC_ANTI_HERO", "PSY_COMMON_ENEMY"],
      "copy_brief": "Gancho agressivo atacando a futilidade das dancinhas e introduzindo a engenharia de retenção. CTA: Baixar o diagnóstico.",
      "priority": "critical",
      "reference_script_ids": [12, 15]
    }}
  ]
}}"""

            user_prompt_manifest = f"""
--- BIG IDEA ---
{json.dumps(big_idea_result, ensure_ascii=False)}

--- FUNNEL BLUEPRINT (ETAPAS) ---
{json.dumps(funnel_result, ensure_ascii=False)}

--- SCRIPTS DISPONÍVEIS NO VAULT DO CLIENTE ---
{json.dumps(vault_summary, ensure_ascii=False)[:3000]}
"""

            manifest_result = self._call_llm_json(sys_prompt_manifest, user_prompt_manifest, temperature=0.5)
            assets_list = manifest_result.get("asset_manifest", [])
            logging.info(f"✅ Asset Manifest forjado com {len(assets_list)} peças mapeadas.")

            # =========================================================================
            # PERSISTÊNCIA NO BANCO DE DADOS
            # =========================================================================
            blueprint.big_idea = big_idea_result
            blueprint.funnel_blueprint = funnel_result
            blueprint.asset_manifest = assets_list
            blueprint.generation_status = "completed"
            blueprint.ai_reasoning = f"Campanha gerada com sucesso via {self.model_name}. Big Idea: {big_idea_result.get('statement')}"
            blueprint.updated_at = datetime.now(timezone.utc)

            campaign.status = "blueprint_ready"

            db.commit()
            db.refresh(blueprint)
            logging.info(f"🎉 Blueprint persistido com sucesso para Campaign ID: {campaign_id} (Blueprint ID: {blueprint.id})")

            return blueprint

        except Exception as e:
            if db:
                db.rollback()
            logging.error(f"❌ Falha crítica ao gerar Blueprint para Campaign ID {campaign_id}: {str(e)}")
            if blueprint:
                blueprint.generation_status = "failed"
                blueprint.ai_reasoning = f"Erro: {str(e)}"
                db.commit()
            raise e
        finally:
            if should_close and db:
                db.close()

def process_campaign(campaign_id: int):
    worker = CampaignArchitectWorker()
    return worker.generate_blueprint(campaign_id)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Executa o Campaign Architect Worker para gerar o Blueprint.")
    parser.add_argument("--campaign_id", type=int, default=2, help="ID da Campanha")
    args = parser.parse_args()

    print(f"🚀 Rodando CampaignArchitectWorker para Campaign ID: {args.campaign_id}...")
    bp = process_campaign(args.campaign_id)
    print("✅ Execução concluída!")
