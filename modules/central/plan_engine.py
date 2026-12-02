"""
CENTRAL ORION - Motor do plano e do ciclo de vida das missoes (Fase 3).

Fluxo:
    formulario + linkpage -> sinais -> regras -> plano de 30 dias -> missoes -> ativos

Principios da Fase 3 (Spec §6.2, §6.3, §7, §12.1):
  * Tres acoes primarias na tela: "Entendi e vou executar", "Preciso de ajuda"
    e "Nao se aplica ao meu negocio" (esta recalcula o plano).
  * Pedidos de ajuda com mensagem geram SupportRequest com contexto pre-anexado.
  * Conclusoes geram Asset duravel na tabela assets.
  * Criterio de ativacao (Spec §12.1): pagina publicada + 1 missao essencial com evidencia.
  * 7 Estados de interface da Spec §6.3 (primeiro_acesso, em_andamento, concluido,
    bloqueado, sem_dados, sem_tarefas_no_dia, falha_tecnica).
  * Sem chamadas a LLM nesta versao (protege a margem por cliente).
"""
import json
import os
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from database.models import ClientBriefing, Tenant, User
from database.mission_models import (
    Asset, ClientMission, ClientPlan, MissionEvent, MissionTemplate, SupportRequest
)
from modules.central.catalog import CATALOG, CATALOG_VERSION
from modules.central.journey_catalog import (
    JOURNEY_MISSIONS, JOURNEY_VERSION, MONTH_01_META, MONTH_02_META, MONTH_03_META, MONTH_04_META, MONTH_05_META, MONTH_06_META, MONTH_07_META, MONTH_08_META, MONTH_09_META, MONTH_10_META, MONTH_11_META, MONTH_12_META, PHASES
)
from modules.central.signals import compute_signals, evaluate_trigger, matched_signals

# Capacidades da plataforma. Missoes que dependem de uma capacidade
# ainda inexistente nao entram no plano. "analytics" liga na Fase 4.
CAPABILITIES = {"analytics": os.getenv("ORION_CAP_ANALYTICS", "0") == "1"}

MAX_PER_WEEK = 5
PLAN_WEEKS = 4
BLOCKER_CODES = {
    "nao_entendi": "Não entendi a instrução",
    "sem_material": "Não tenho o material necessário",
    "nao_sei_executar": "Não sei como executar",
    "discordo": "Discordo da recomendação",
    "nao_sei_como": "Não sei como fazer",
    "sem_tempo": "Não tenho tempo",
    "sem_participantes": "Não encontro participantes",
    "nao_entendi_utilidade": "Não entendi a utilidade",
    "dependo_terceiros": "Dependo de terceiros",
    "funcionalidade_inexistente": "A tarefa exige algo que a plataforma não oferece",
}
BLOCKER_RESPONSES = {
    "nao_sei_como": {
        "type": "capability",
        "response": "Exibir exemplo preenchido, reduzir a missão para uma versão menor e liberar o template guiado em 'Como fazer'.",
        "action": "show_how_to_do",
    },
    "sem_tempo": {
        "type": "opportunity",
        "response": "Ativar rota Essencial (15–20 min/semana) focando apenas na Missão Principal da semana.",
        "action": "suggest_essential_route",
    },
    "sem_participantes": {
        "type": "opportunity",
        "response": "Substituir entrevistas ao vivo por conversas reais recentes de WhatsApp, depoimentos já coletados e escuta digital assistida do PRISMA.",
        "action": "show_alternatives",
    },
    "nao_entendi_utilidade": {
        "type": "motivation",
        "response": "Mostrar na seção 'Por que agora' qual decisão comercial esta missão desbloqueia e qual risco ela reduz.",
        "action": "show_why_now",
    },
    "dependo_terceiros": {
        "type": "opportunity",
        "response": "Oferecer versão provisória aplicável na bio, mensagem de WhatsApp ou rascunho de página sem depender de terceiros.",
        "action": "snooze_and_advance",
    },
}

WEEKLY_REVIEW_QUESTIONS = [
    "Qual missão gerou mais clareza nesta semana?",
    "O que foi mais difícil de executar?",
    "O que mudamos no negócio a partir disso?",
    "Qual é a única prioridade inegociável da próxima semana?",
]

ACTIVE = ("CURRENT", "IN_PROGRESS")

MILESTONES = [
    ("imersao_arena", "Imersão & Arena Competitiva",
     ["m01.m1_1", "m01.m1_2", "m01.m1_3", "fundacao.confirmar_pagina", "fundacao.acao_principal", "fundacao.whatsapp_cta", "fundacao.bio_clareza"]),
    ("inteligencia_voz_publica", "Inteligência & Voz Pública (PVE)",
     ["m01.m1_4", "m01.m1_5", "m01.m1_6", "oferta.proposta_valor", "oferta.diferencial_demonstravel", "oferta.provas", "persona.mapear_objecoes", "copy.responder_objecoes", "copy.cta_revisao"]),
    ("publico_oferta_viabilidade", "Público, Oferta & Viabilidade",
     ["m01.m1_7", "m01.m1_8", "m01.m1_9", "fundacao.teste_celular", "editorial.pautas_duvidas", "editorial.publicacao_com_cta", "ativacao.repescagem_contatos"]),
    ("vantagem_dossie", "Vantagem Estratégica & Dossiê",
     ["m01.m1_10", "m01.m1_11", "m01.m1_12", "medicao.registrar_contatos", "medicao.conferir_eventos", "medicao.primeiro_ciclo"]),
]


JOURNEY_CODES = {m["code"] for m in JOURNEY_MISSIONS}
DAYS_PER_MONTH = 28  # 4 semanas por mes: 12 meses = 48 semanas


def _now() -> datetime:
    return datetime.now(timezone.utc)


# --------------------------------------------------------------------------- dados do cliente
def load_form(briefing: Optional[ClientBriefing]) -> Dict[str, Any]:
    """Consolida os dados reais do cliente a partir de answers, raw_data, business_profile e raw_form_data."""
    if not briefing:
        return {}

    raw_form = getattr(briefing, "raw_form_data", None)
    for _ in range(2):
        if isinstance(raw_form, str):
            try:
                raw_form = json.loads(raw_form)
            except ValueError:
                raw_form = {}
    raw_form = dict(raw_form) if isinstance(raw_form, dict) else {}

    raw_data = getattr(briefing, "raw_data", None)
    for _ in range(2):
        if isinstance(raw_data, str):
            try:
                raw_data = json.loads(raw_data)
            except ValueError:
                raw_data = {}
    raw_data = dict(raw_data) if isinstance(raw_data, dict) else {}

    bp = raw_data.get("business_profile")
    bp = dict(bp) if isinstance(bp, dict) else {}

    ans_flat: Dict[str, Any] = {}
    if hasattr(briefing, "answers") and isinstance(briefing.answers, dict) and briefing.answers:
        for block_key, block_val in briefing.answers.items():
            if isinstance(block_val, dict):
                for k, v in block_val.items():
                    if v is not None and str(v).strip() != "":
                        ans_flat[k] = v
            elif block_val is not None and str(block_val).strip() != "":
                ans_flat[block_key] = block_val

    # Se raw_form_data contiver dados de outro projeto antigo (ex.: seed legado), ignora raw_form_data
    real_project = (
        bp.get("brand_name")
        or raw_data.get("project_name")
        or ans_flat.get("project_name")
        or getattr(briefing, "project_name", None)
    )
    if real_project and raw_form.get("project_name") and str(raw_form.get("project_name")).strip().lower() != str(real_project).strip().lower():
        raw_form = {}

    merged: Dict[str, Any] = {}
    for src in (raw_form, raw_data):
        for k, v in src.items():
            if k != "business_profile" and v is not None and str(v).strip() != "":
                merged[k] = v

    bp_mapping = {
        "project_name": bp.get("brand_name"),
        "business_name": bp.get("brand_name") or bp.get("legal_name"),
        "expert_name": bp.get("founder_name"),
        "founder_name": bp.get("founder_name"),
        "expert_instagram": bp.get("instagram_handle"),
        "niche": bp.get("niche"),
        "subniche": bp.get("subniche"),
        "city_state": bp.get("city_state"),
        "offer_name": bp.get("flagship_offer_name"),
        "offer_description": bp.get("core_promise") or bp.get("flagship_offer_name") or bp.get("deliverables"),
        "ticket_price": bp.get("flagship_price") or bp.get("avg_ticket"),
        "differentiation": bp.get("unique_mechanism"),
        "problem_solved": bp.get("core_pain") or bp.get("hidden_problem"),
        "tangible_result": bp.get("core_desire") or bp.get("core_promise"),
        "goal_short": bp.get("core_desire"),
        "buyer_occupation": bp.get("target_buyer_role") or bp.get("demographics"),
        "voice_objections": bp.get("sales_objection") or bp.get("core_pain"),
        "attention_thief": bp.get("common_enemy"),
        "current_tone": bp.get("tone_of_voice"),
    }
    for k, v in bp_mapping.items():
        if v is not None and str(v).strip() != "":
            merged[k] = v

    for k, v in ans_flat.items():
        if v is not None and str(v).strip() != "":
            merged[k] = v

    return merged


def _clip(text: Any, limit: int = 220) -> str:
    value = " ".join(str(text or "").split())
    return value if len(value) <= limit else value[: limit - 1].rstrip() + "…"


def _first_item(text: Any) -> str:
    """Primeiro item de uma lista escrita em linhas, ponto e virgula ou barras."""
    value = str(text or "").strip()
    for sep in ("\n", ";", "|"):
        if sep in value:
            value = value.split(sep)[0]
    return value.strip(" \"'“”-•*")


def _first_name(full: str) -> str:
    parts = str(full or "").strip().split()
    return parts[0].capitalize() if parts else ""


_GENERIC_USER_PREFIXES = ("cliente", "admin", "administrador", "gestor", "colaborador", "operacao", "operação", "teste")


def build_context(tenant: Tenant, user: Optional[User], form: Dict[str, Any]) -> Dict[str, str]:
    lp = tenant.linkpage_data if isinstance(getattr(tenant, "linkpage_data", None), dict) else {}
    ig_real = lp.get("instagram_real") if isinstance(lp.get("instagram_real"), dict) else {}
    ig_full = str(ig_real.get("full_name") or "").split("|")[0].strip()

    expert = _first_name(form.get("founder_name") or form.get("expert_name"))
    if expert and expert.lower() in _GENERIC_USER_PREFIXES:
        expert = ""

    ig_first = _first_name(ig_full)
    user_first = _first_name(getattr(user, "name", ""))
    if user_first and user_first.lower() in _GENERIC_USER_PREFIXES:
        user_first = ""

    email_first = _first_name((getattr(user, "email", "") or "").split("@")[0].replace(".", " ").replace("_", " "))
    if email_first and (email_first.lower() in _GENERIC_USER_PREFIXES or email_first.lower().startswith("test")):
        email_first = ""

    nome = expert or ig_first or user_first or email_first or _first_name(tenant.name) or "Estrategista"

    competitors = [str(form.get(k)).strip() for k in ("competitor_1", "competitor_2", "competitor_3")
                   if str(form.get(k) or "").strip()]
    offer = _clip(
        form.get("offer_description")
        or form.get("offer_name")
        or getattr(tenant, "transformacao_desejada", None)
    ) or "sua oferta principal"
    publico = " ".join(x for x in (
        str(form.get("buyer_gender") or "").strip(),
        str(form.get("buyer_occupation") or "").strip(),
        (f"de {form.get('buyer_age')}" if form.get("buyer_age") else ""),
    ) if x).strip() or "seu cliente ideal"

    marca = _clip(form.get("project_name") or form.get("business_name") or tenant.name or "sua marca", 80)
    nicho = _clip(form.get("niche") or tenant.niche or form.get("subniche") or "o seu mercado", 80)

    return {
        "nome": nome,
        "marca": marca,
        "oferta": offer,
        "oferta_curta": _clip(offer, 90),
        "nicho": nicho,
        "publico": _clip(publico, 80),
        "objecao": _clip(_first_item(form.get("voice_objections") or getattr(tenant, "maior_medo", None)), 160)
                   or "o cliente hesita antes de fechar",
        "pergunta": _clip(_first_item(form.get("voice_common_question") or form.get("voice_dm_questions")), 160)
                    or "como funciona o serviço",
        "concorrentes": ", ".join(competitors) or "as principais opções do setor",
        "meta": _clip(form.get("goal_short") or form.get("primary_goal") or getattr(tenant, "transformacao_desejada", None), 160)
                or "aumentar seus contatos comerciais",
        "diferencial": _clip(form.get("differentiation"), 200) or "atendimento direto e comprovado",
        "adjetivos": _clip(form.get("adjectives_want") or form.get("current_tone"), 100) or "clara, profissional e confiável",
        "ticket": _clip(form.get("ticket_price"), 60) or "o seu ticket atual",
        "cidade": _clip(form.get("city_state") or form.get("location"), 60) or "sua região",
        "problema": _clip(form.get("problem_solved") or getattr(tenant, "maior_medo", None), 160)
                    or "o problema central que o cliente enfrenta",
        "dor_comprador": _clip(form.get("buyer_pain") or form.get("problem_solved") or getattr(tenant, "maior_medo", None), 160)
                         or "a principal dor ou hesitação do comprador",
        "expert_instagram": _clip(str(ig_real.get("username") or form.get("instagram") or form.get("expert_instagram") or getattr(tenant, "instagram_handle", "") or "").replace("@", "").strip(), 60)
                            or "seu perfil de contato",
        "resultado": _clip(form.get("tangible_result") or form.get("before_after") or getattr(tenant, "transformacao_desejada", None), 160)
                     or "a transformação e o alívio que o cliente busca",
    }


def build_continuity_panel(db: Session, tenant: Tenant) -> Dict[str, Any]:
    """Recupera automaticamente os ativos e decisões construídos nos meses anteriores (Mês 1, Mês 2 e PRISMA).

    Regra de Continuidade: Nenhuma missão começa sem mostrar o que já foi construído,
    e nenhuma missão termina sem registrar o que mudou.
    """
    from modules.prisma_engine.dossier_store import build_prisma_plan_summary

    assets = db.query(Asset).filter(
        Asset.tenant_id == tenant.id, Asset.is_active.is_(True)
    ).order_by(Asset.created_at.desc()).all()

    month1_assets = []
    month2_assets = []
    month3_assets = []
    month4_assets = []
    month5_assets = []
    month6_assets = []
    month7_assets = []
    month8_assets = []
    month9_assets = []
    month10_assets = []
    month11_assets = []
    month12_assets = []
    for a in assets:
        meta = a.metadata_json or {}
        week = meta.get("week", 0)
        item = {
            "id": a.id,
            "type": a.asset_type,
            "title": a.title,
            "content_preview": _clip(a.content or "", 180),
        }
        if not week or (1 <= int(week) <= 4):
            month1_assets.append(item)
        elif 5 <= int(week) <= 8:
            month2_assets.append(item)
        elif 9 <= int(week) <= 12:
            month3_assets.append(item)
        elif 13 <= int(week) <= 16:
            month4_assets.append(item)
        elif 17 <= int(week) <= 20:
            month5_assets.append(item)
        elif 21 <= int(week) <= 24:
            month6_assets.append(item)
        elif 25 <= int(week) <= 28:
            month7_assets.append(item)
        elif 29 <= int(week) <= 32:
            month8_assets.append(item)
        elif 33 <= int(week) <= 36:
            month9_assets.append(item)
        elif 37 <= int(week) <= 40:
            month10_assets.append(item)
        elif 41 <= int(week) <= 44:
            month11_assets.append(item)
        elif 45 <= int(week) <= 48:
            month12_assets.append(item)

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    form = load_form(briefing)

    prisma_summary = build_prisma_plan_summary(db, tenant.id)

    plan = db.query(ClientPlan).filter(ClientPlan.tenant_id == tenant.id).first()
    month1_missions_done = []
    month2_missions_done = []
    month3_missions_done = []
    month4_missions_done = []
    month5_missions_done = []
    month6_missions_done = []
    month7_missions_done = []
    month8_missions_done = []
    month9_missions_done = []
    month10_missions_done = []
    month11_missions_done = []
    month12_missions_done = []
    if plan:
        all_done = db.query(ClientMission).filter(
            ClientMission.plan_id == plan.id,
            ClientMission.status == "DONE"
        ).order_by(ClientMission.week, ClientMission.sequence).all()
        for m in all_done:
            c = m.content or {}
            m_item = {
                "code": m.template_code,
                "title": c.get("title"),
                "completed_at": m.completed_at.isoformat() if m.completed_at else None,
                "has_evidence": bool(m.evidence_url or m.completion_note or m.evidence_data),
            }
            if m.week <= 4:
                month1_missions_done.append(m_item)
            elif 5 <= m.week <= 8:
                month2_missions_done.append(m_item)
            elif 9 <= m.week <= 12:
                month3_missions_done.append(m_item)
            elif 13 <= m.week <= 16:
                month4_missions_done.append(m_item)
            elif 17 <= m.week <= 20:
                month5_missions_done.append(m_item)
            elif 21 <= m.week <= 24:
                month6_missions_done.append(m_item)
            elif 25 <= m.week <= 28:
                month7_missions_done.append(m_item)
            elif 29 <= m.week <= 32:
                month8_missions_done.append(m_item)
            elif 33 <= m.week <= 36:
                month9_missions_done.append(m_item)
            elif 37 <= m.week <= 40:
                month10_missions_done.append(m_item)
            elif 41 <= m.week <= 44:
                month11_missions_done.append(m_item)
            elif 45 <= m.week <= 48:
                month12_missions_done.append(m_item)

    return {
        "month1_assets": month1_assets[:6],
        "month2_assets": month2_assets[:6],
        "month3_assets": month3_assets[:6],
        "month4_assets": month4_assets[:6],
        "month5_assets": month5_assets[:6],
        "month6_assets": month6_assets[:6],
        "month7_assets": month7_assets[:6],
        "month8_assets": month8_assets[:6],
        "month9_assets": month9_assets[:6],
        "month10_assets": month10_assets[:6],
        "month11_assets": month11_assets[:6],
        "month12_assets": month12_assets[:6],
        "month1_missions_completed": month1_missions_done,
        "month2_missions_completed": month2_missions_done,
        "month3_missions_completed": month3_missions_done,
        "month4_missions_completed": month4_missions_done,
        "month5_missions_completed": month5_missions_done,
        "month6_missions_completed": month6_missions_done,
        "month7_missions_completed": month7_missions_done,
        "month8_missions_completed": month8_missions_done,
        "month9_missions_completed": month9_missions_done,
        "month10_missions_completed": month10_missions_done,
        "month11_missions_completed": month11_missions_done,
        "month12_missions_completed": month12_missions_done,
        "month2_transfer_to_month_3": {
            "positioning": form.get("differentiation") or "Posicionamento e mecanismo único validados no Mês 2",
            "priority_ceps": form.get("voice_common_question") or "Situações reais de compra mapeadas",
            "validated_message": form.get("offer_description") or "Mensagem comercial aprovada no teste de compreensão",
            "objection": form.get("voice_objections") or "Objeção principal mapeada nas entrevistas",
        },
        "month3_transfer_to_month_4": {
            "editorial_mission": f"Comunicar com clareza e utilidade a transformação de {form.get('offer_description') or 'sua oferta'}",
            "priority_territories": [
                form.get("problem_solved") or "Dores agudas e sintomas reais do comprador",
                form.get("differentiation") or "Mecanismo único e ponto de vista da marca",
                form.get("voice_objections") or "Quebra de objeções e critérios de escolha",
            ],
            "active_series": form.get("offer_name") or "Série Editorial Proprietária",
            "validated_formats": "Formato diagnóstico / Formato método prático",
            "workflow_installed": "Fluxo semanal em 7 etapas ativo com controle de qualidade em 8 critérios",
        },
        "month4_transfer_to_month_5": {
            "primary_channel": form.get("expert_instagram") or "Canal primário de busca/descoberta",
            "discovery_asset": form.get("offer_description") or "Ativo de descoberta otimizado",
            "origin_tracking": "UTMs padronizadas em minúsculas e pergunta de triagem no WhatsApp",
            "open_question": "Agora que sabemos por onde as pessoas chegam, o que acontece quando elas encontram nossa oferta? O que as ajuda ou impede de dar o próximo passo?",
        },
        "month5_transfer_to_month_6": {
            "priority_action": form.get("offer_name") or "Ação comercial prioritária e mensuração instalada",
            "primary_intervention": form.get("differentiation") or "Intervenção prioritária implementada",
            "baseline_conversion": "Taxa de avanço e leitura de atritos documentadas",
            "residual_objections": form.get("voice_objections") or "Dúvidas e hesitações restantes dos compradores",
            "open_question": "Agora que o caminho para agir está claro e o atrito foi reduzido, o que faz o comprador confiar que esta promessa é real e segura para ele?",
        },
        "month6_transfer_to_month_7": {
            "validated_evidence_library": "Biblioteca de Evidências v1.0 classificada por tipo (capacidade, processo, resultado, terceiros, segurança)",
            "case_study_and_demo": form.get("offer_name") or "Estudo de caso contextualizado e ativo de demonstração técnica",
            "objection_matrix": form.get("voice_objections") or "Matriz de objeções com respostas e provas correspondentes",
            "transparency_faq": "FAQ comercial e seção 'Para quem é / Para quem não é' formalizados",
            "feedback_protocol": "Procedimento ético instalado de coleta de feedback e consentimento conforme CDC e CONAR",
            "residual_pipeline_doubts": "Inventário de dúvidas e motivos de hesitação para alimentar o pipeline de oportunidades do Mês 7",
            "open_question": "Agora que a oferta possui evidências sólidas que reduzem a incerteza do comprador, como organizar o atendimento e o acompanhamento das oportunidades para que nenhuma conversa qualificada se perca?",
        },
        "month7_transfer_to_month_8": {
            "active_pipeline_summary": "Pipeline comercial de 6 estágios instalado e operando com próxima ação obrigatória",
            "conversion_rate_signals": "Taxa de avanço de qualificado para proposta e motivos de estagnação mapeados",
            "loss_reasons_breakdown": form.get("voice_objections") or "Análise factual dos 8 motivos de perda comercial (preço, escopo, prazo)",
            "unmet_customer_requests": "Inventário de pedidos e dores de clientes que a oferta atual não atendia",
            "open_question": "A partir dos motivos de recusa e das solicitações observadas no atendimento comercial, a oferta atual está com escopo, apresentação e preço adequados para o comprador e para a operação?",
        },
        "month8_transfer_to_month_9": {
            "consolidated_offer_v2": form.get("offer_description") or form.get("offer_name") or "Oferta v2.0 consolidada com escopo e limites",
            "financial_viability_signals": "Margem de contribuição calculada e ponto de equilíbrio mapeado",
            "operational_capacity": "Capacidade mensal de entrega e prazos realistas definidos",
            "expectations_to_deliver": "Promessas contratuais alinhadas para entrega no pós-venda",
            "open_question": "Agora que o cliente comprou uma oferta clara, viável e atraente, o que acontece dentro da empresa no pós-venda para garantir satisfação, retenção e recomendações espontâneas?",
        },
        "month9_transfer_to_month_10": {
            "post_sale_journey_v1": "Jornada Pós-Compra v1.0 instalada com onboarding ativo e canal de suporte dedicado",
            "open_issues_status": "Pendências de suporte auditadas e zeradas antes de qualquer expansão de volume",
            "time_to_value_result": "Primeiro valor percebido do cliente atingido dentro do prazo previsto",
            "readiness_gate_verdict": "Portão de Prontidão verificado: capacidade operacional, atendimento e margem validados para aquisição",
            "open_question": "Agora que entregamos com excelência e cuidamos de quem já comprou, a empresa está pronta para testar um experimento controlado de aquisição sem risco de colapso operacional?",
        },
        "month10_transfer_to_month_11": {
            "acquisition_experiment_summary": "Experimento de aquisição concluído com teto de risco e canais auditados",
            "cost_per_qualified_lead": "Custo por oportunidade qualificada (CPOQ) e CAC calculados com precisão",
            "top_creative_angle": "Ângulo criativo de melhor desempenho comercial documentado",
            "final_channel_decision": "Decisão executiva formalizada: Escalar, Revisar ou Encerrar o canal",
            "open_question": "Com os sinais e custos de aquisição validados no Mês 10, como transformar os melhores aprendizados em processos repetíveis de otimização contínua e expansão responsável?",
        },
        "month11_transfer_to_month_12": {
            "operational_history_summary": "Linha de Histórico Operacional consolidada dos 11 meses de jornada",
            "signals_map_status": "Mapa de Sinais classificado em Favoráveis, Desfavoráveis e Inconclusivos",
            "mcp_matrix_decision": "Matriz Manter, Corrigir ou Parar (MCP) implantada com capacidade liberada",
            "learning_library_status": "Biblioteca de Aprendizados documentada com padrões Testados e Promissores",
            "open_question": "Com o sistema otimizado, os desperdícios eliminados e os padrões documentados, como avaliar a evolução completa do primeiro ano e traçar o plano estratégico dos próximos 12 meses?",
        },
        "month12_transfer_to_cycle_2": {
            "annual_retrospective_summary": "Retrospectiva Anual Marco Zero concluída com 12 meses de aprendizados e dados fáticos",
            "strategic_memory_vault": "Memória Estratégica preservada com 10 ativos permanentes organizados",
            "primary_commercial_goal": "Objetivo comercial primário e 3 prioridades estratégicas definidas para o Ano 2",
            "first_mission_cycle_2": "Primeira missão do Ano 2 desenhada com responsáveis, recursos e critérios de conclusão",
            "open_question": "Com o ciclo inicial consolidado e a Memória Estratégica viva, como executar a primeira missão do novo ciclo com rigor e consistência?",
        },
        "briefing_hypotheses": {
            "target_audience": form.get("buyer_occupation") or form.get("publico") or "Público inicial em validação",
            "offer": form.get("offer_description") or form.get("offer_name") or "Oferta prioritária",
            "differentiation": form.get("differentiation") or "Mecanismo único",
            "main_objection": form.get("voice_objections") or "Objeção principal",
            "goal_short": form.get("goal_short") or "Meta de curto prazo",
        },
        "prisma_study": prisma_summary,
        "continuity_rule": "Nenhuma missão começa sem mostrar o que já foi construído, e nenhuma missão termina sem registrar o que mudou.",
    }


class _SafeDict(dict):
    def __missing__(self, key):
        return "{" + key + "}"


def _fmt(text: Any, ctx: Dict[str, str]) -> Any:
    if isinstance(text, str):
        return text.format_map(_SafeDict(ctx))
    if isinstance(text, list):
        return [_fmt(t, ctx) for t in text]
    if isinstance(text, dict):
        return {k: _fmt(v, ctx) for k, v in text.items()}
    return text


def _infer_asset_type(area: str, code: str) -> str:
    """Classifica a entrega em um tipo de ativo legivel."""
    if "whatsapp" in code or "cta" in code:
        return "cta"
    if "proposta_valor" in code or "oferta" in code:
        return "offer"
    if "bio" in code:
        return "bio"
    if "objecao" in code:
        return "objection_response"
    if "checklist" in code or "teste" in code:
        return "checklist"
    if "pauta" in code or "editorial" in code:
        return "content_piece"
    if "diferencial" in code:
        return "positioning"
    return "custom"


# --------------------------------------------------------------------------- catalogo
def _template_fields(t: Dict[str, Any]) -> Dict[str, Any]:
    return dict(
        area=t["area"], week=t["week"], priority=t["priority"], title=t["title"],
        summary=t["summary"], estimated_minutes=t.get("estimated_minutes", 10),
        context_template=t["context"], instructions=t["instructions"],
        resource=t.get("resource", {}),
        completion_criteria=t.get("completion_criteria") or t.get("completion", ""),
        expected_result=t.get("expected_result"), indicator=t.get("indicator"),
        help=t.get("help", {}), next_code=t.get("next_code"), trigger=t.get("trigger", {}),
        volume_ref=t.get("volume_ref"),
        prerequisites=t.get("prerequisites", []),
        evidence_type=t.get("evidence_type", "text"),
        result_window_days=t.get("result_window_days", 7),
        recommendation_ref=t.get("recommendation_ref"),
        active=True,
    )


def seed_catalog(db: Session) -> int:
    """Grava o catalogo no banco em lote unico. So altera (e sobe a versao) quando os campos mudam."""
    changed = 0
    existing = {r.code: r for r in db.query(MissionTemplate).all()}
    seen = set()
    for item in list(CATALOG) + list(JOURNEY_MISSIONS):
        code = item["code"]
        if code in seen:
            continue
        seen.add(code)
        fields = _template_fields(item)
        row = existing.get(code)
        if row is None:
            new_row = MissionTemplate(code=code, version=1, **fields)
            db.add(new_row)
            existing[code] = new_row
            changed += 1
            continue
        if any(getattr(row, k) != v for k, v in fields.items()):
            for k, v in fields.items():
                setattr(row, k, v)
            row.version = (row.version or 1) + 1
            changed += 1
    if changed:
        db.commit()
    return changed


# --------------------------------------------------------------------------- plano
def _log(db: Session, mission: ClientMission, event_type: str, payload: Optional[dict] = None):
    db.add(MissionEvent(
        mission_id=mission.id,
        tenant_id=mission.tenant_id,
        event_type=event_type,
        payload=payload or {}
    ))


def _render(template: MissionTemplate, ctx: Dict[str, str]) -> Dict[str, Any]:
    return {
        "title": _fmt(template.title, ctx),
        "summary": _fmt(template.summary, ctx),
        "context": _fmt(template.context_template, ctx),
        "instructions": _fmt(template.instructions or [], ctx),
        "resource": _fmt(template.resource or {}, ctx),
        "completion": _fmt(template.completion_criteria, ctx),
        "expected_result": _fmt(template.expected_result or "", ctx),
        "indicator": template.indicator,
        "help": _fmt(template.help or {}, ctx),
        "estimated_minutes": template.estimated_minutes,
        "volume_ref": template.volume_ref,
        "next_code": template.next_code,
        "prerequisites": template.prerequisites or [],
        "evidence_type": template.evidence_type or "text",
        "result_window_days": template.result_window_days or 7,
        "recommendation_ref": template.recommendation_ref,
    }


def _select(templates: List[MissionTemplate], signals: Dict[str, float]):
    """Escolhe as missoes ativadas e calcula a prioridade considerando os sinais observados."""
    chosen = []
    for t in templates:
        trigger = t.trigger or {}
        needs = trigger.get("requires")
        if needs and not CAPABILITIES.get(needs):
            continue
        if not evaluate_trigger({k: v for k, v in trigger.items() if k != "requires"}, signals):
            continue
        why = matched_signals(trigger, signals)
        boost = round(max(why.values()) * 10) if why else 0
        chosen.append((t, why, t.priority - boost))
    return chosen


def generate_plan(db: Session, tenant: Tenant, user: Optional[User] = None,
                  force: bool = False) -> ClientPlan:
    """Gera o plano de 30 dias. Idempotente: so refaz se force=True."""
    plan = db.query(ClientPlan).filter(ClientPlan.tenant_id == tenant.id).first()
    if plan and not force:
        return plan

    seed_catalog(db)
    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    form = load_form(briefing)
    signals = compute_signals(form, tenant.linkpage_data, {"tracking_active": CAPABILITIES["analytics"]})
    ctx = build_context(tenant, user, form)

    kept: Dict[str, ClientMission] = {}
    if plan:  # replanejamento: preserva o que o cliente ja resolveu
        for m in list(plan.missions):
            if m.status in ("DONE", "NOT_APPLICABLE"):
                kept[m.template_code] = m
            else:
                db.delete(m)
        plan.signals, plan.generated_at, plan.catalog_version = signals, _now(), CATALOG_VERSION
        db.flush()
    else:
        plan = ClientPlan(tenant_id=tenant.id, signals=signals, catalog_version=CATALOG_VERSION)
        db.add(plan)
        db.flush()

    templates = db.query(MissionTemplate).filter(
        MissionTemplate.active.is_(True), MissionTemplate.week <= PLAN_WEEKS).all()
    chosen = [c for c in _select(templates, signals) if c[0].code not in kept]
    chosen.sort(key=lambda c: (c[0].week, c[2], c[0].code))

    load = {w: sum(1 for m in kept.values() if m.week == w) for w in range(1, PLAN_WEEKS + 2)}
    layout = []
    for t, why, _ in chosen:
        week = t.week
        while week <= PLAN_WEEKS and load.get(week, 0) >= MAX_PER_WEEK:
            week += 1
        load[week] = load.get(week, 0) + 1
        layout.append((t, why, week))
    layout.sort(key=lambda x: (x[2], x[0].week != x[2], x[0].priority))

    sequence = max([m.sequence for m in kept.values()] + [0])
    for t, why, week in layout:
        sequence += 1
        db.add(ClientMission(
            plan_id=plan.id,
            tenant_id=tenant.id,
            template_code=t.code,
            template_version=t.version,
            area=t.area,
            week=min(week, PLAN_WEEKS),
            sequence=sequence,
            status="BACKLOG" if week > PLAN_WEEKS else "PLANNED",
            content=_render(t, ctx),
            reason={"signals": why, "always": bool((t.trigger or {}).get("always"))},
            evidence_type=t.evidence_type or "text",
            evidence_data={},
            checklist_state=[],
        ))
    db.flush()
    _promote_next(db, plan)
    db.commit()
    return plan


# --------------------------------------------------------------------------- ciclo de vida
def _promote_next(db: Session, plan: ClientPlan) -> Optional[ClientMission]:
    """Garante que exista uma unica missao em foco e avanca a trilha quando a etapa atual e concluida."""
    missions = db.query(ClientMission).filter(ClientMission.plan_id == plan.id).order_by(ClientMission.sequence).all()
    now = _now()
    for m in missions:
        if m.status == "SNOOZED" and m.available_from and m.available_from <= now:
            m.status = "PLANNED"
    active = [m for m in missions if m.status in ACTIVE]
    if active:
        return active[0]
    for m in missions:
        if m.status == "PLANNED":
            m.status = "CURRENT"
            db.flush()
            _log(db, m, "presented")
            return m
    # Se todas as missoes liberadas foram concluidas, desbloqueia a proxima semana do BACKLOG
    has_done = any(m.status in ("DONE", "NOT_APPLICABLE") for m in missions)
    backlog = [m for m in missions if m.status == "BACKLOG"]
    if has_done and backlog:
        next_week = min(m.week for m in backlog)
        next_batch = [m for m in backlog if m.week == next_week]
        for m in next_batch:
            m.status = "PLANNED"
        first = next_batch[0]
        first.status = "CURRENT"
        db.flush()
        _log(db, first, "presented")
        return first
    return None


def _plan_of(db: Session, mission: ClientMission) -> ClientPlan:
    return db.query(ClientPlan).filter(ClientPlan.id == mission.plan_id).one()


def start_mission(db: Session, mission: ClientMission) -> ClientMission:
    """Acao 1: 'Entendi e vou executar' (Spec §6.2)."""
    if mission.status not in ("CURRENT", "IN_PROGRESS", "PLANNED"):
        raise ValueError("Só é possível iniciar missões disponíveis na etapa atual.")
    if mission.status != "IN_PROGRESS":
        mission.status = "IN_PROGRESS"
        mission.started_at = mission.started_at or _now()
        _log(db, mission, "started")
        db.commit()
    return mission


def complete_mission(
    db: Session,
    mission: ClientMission,
    note: str = "",
    evidence_url: str = "",
    evidence_data: Optional[Dict[str, Any]] = None,
    create_asset: bool = True,
    asset_title: Optional[str] = None,
    asset_content: Optional[str] = None
) -> Optional[ClientMission]:
    """
    Conclui a missao com registro de evidencia e criacao de ativo concreto (Spec §7, §12.1).
    Avalia o criterio de ativacao da conta: pagina publicada + 1 missao essencial com evidencia.
    """
    allowed_statuses = ("CURRENT", "IN_PROGRESS", "PLANNED", "BLOCKED", "SNOOZED", "READY")
    if mission.status not in allowed_statuses:
        raise ValueError("Só é possível concluir missões disponíveis ou em andamento.")

    c = mission.content or {}
    ev_type = mission.evidence_type or c.get("evidence_type", "text")

    # Validacao de evidencia
    has_evidence = bool(
        (note and note.strip())
        or (evidence_url and evidence_url.strip())
        or (evidence_data and any(evidence_data.values()))
        or (mission.checklist_state and any(mission.checklist_state))
    )
    if not has_evidence and ev_type in ("text", "link", "checklist"):
        raise ValueError("Por favor, registre a evidência da conclusão (texto, link ou passos concluídos).")

    mission.status = "DONE"
    mission.completed_at = _now()
    mission.started_at = mission.started_at or mission.completed_at
    mission.completion_note = note.strip() if note else None
    mission.evidence_url = evidence_url.strip() if evidence_url else None
    if evidence_data:
        mission.evidence_data = evidence_data

    # Criar ou atualizar Asset duravel
    if create_asset:
        raw_content = (
            asset_content
            or note
            or (evidence_data.get("text") if isinstance(evidence_data, dict) else "")
            or evidence_url
            or "Missão concluída com evidência verificada."
        )
        asset_name = asset_title or f"Ativo: {c.get('title', mission.template_code)}"
        asset_category = _infer_asset_type(mission.area, mission.template_code)

        asset = Asset(
            tenant_id=mission.tenant_id,
            mission_id=mission.id,
            asset_type=asset_category,
            title=asset_name,
            content=str(raw_content).strip(),
            metadata_json={"mission_code": mission.template_code, "week": mission.week, "evidence_type": ev_type},
        )
        db.add(asset)

    _log(db, mission, "completed", {
        "note": bool(note),
        "evidence_url": bool(evidence_url),
        "evidence_data": bool(evidence_data),
        "evidence_type": ev_type
    })

    # Criterio de Ativacao (Spec §12.1):
    # activated = pagina publicada + 1 missao essencial concluida com evidencia verificavel
    tenant = db.query(Tenant).filter(Tenant.id == mission.tenant_id).first()
    if tenant and not tenant.activated_at:
        page_published = bool(tenant.linkpage_completed or tenant.linkpage_data)
        is_essential = mission.area in ("fundacao", "oferta", "copy") and mission.week == 1
        if page_published and is_essential:
            tenant.activated_at = _now()
            if tenant.lifecycle_stage in ("paid", "onboarding_started", "brief_in_progress", "brief_complete", "page_draft"):
                tenant.lifecycle_stage = "activated"
            _log(db, mission, "account_activated", {"activated_at": tenant.activated_at.isoformat()})

    nxt = _promote_next(db, _plan_of(db, mission))
    db.commit()
    return nxt


def request_help(
    db: Session,
    mission: ClientMission,
    message: Optional[str] = None,
    user: Optional[User] = None
) -> Dict[str, Any]:
    """
    Acao 2: 'Preciso de ajuda' (Spec §6.2).
    Abre ajuda contextual da missao. Se mensagem for informada, gera SupportRequest pre-anexado.
    """
    help_data = (mission.content or {}).get("help", {})
    _log(db, mission, "help_opened")

    ticket_id = None
    if message and message.strip():
        tenant = db.query(Tenant).filter(Tenant.id == mission.tenant_id).first()
        briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == mission.tenant_id).first()
        form = load_form(briefing)

        context_snapshot = {
            "mission_id": mission.id,
            "mission_code": mission.template_code,
            "mission_title": (mission.content or {}).get("title"),
            "area": mission.area,
            "week": mission.week,
            "project_name": tenant.name if tenant else None,
            "niche": tenant.niche if tenant else None,
            "user_email": getattr(user, "email", None),
            "briefing_offer": form.get("offer_description"),
        }

        ticket = SupportRequest(
            tenant_id=mission.tenant_id,
            user_id=getattr(user, "id", None),
            mission_id=mission.id,
            category="mission_help",
            status="open",
            message=message.strip(),
            context_snapshot=context_snapshot,
        )
        db.add(ticket)
        db.flush()
        ticket_id = ticket.id
        _log(db, mission, "support_requested", {"ticket_id": ticket_id, "message_len": len(message)})

    db.commit()
    return {
        "help": help_data,
        "support_request_id": ticket_id,
        "ticket_created": bool(ticket_id)
    }


def dismiss_mission(db: Session, mission: ClientMission, reason: str) -> Optional[ClientMission]:
    """
    Acao 3: 'Nao se aplica ao meu negocio' (Spec §6.2, AC-06).
    Exige justificativa e recalcula a sequencia subsequente do plano.
    """
    if not (reason or "").strip() or len(reason.strip()) < 5:
        raise ValueError("Por favor, conte por que isso não se aplica ao seu negócio (mínimo 5 caracteres).")
    if mission.status not in ACTIVE:
        raise ValueError("Só é possível dispensar a missão em foco.")

    mission.status = "NOT_APPLICABLE"
    mission.blocker_note = reason.strip()
    _log(db, mission, "not_applicable", {"reason": reason.strip(), "code": mission.template_code})

    # Recalcula a sequencia do plano
    plan = _plan_of(db, mission)
    subsequent = db.query(ClientMission).filter(
        ClientMission.plan_id == plan.id,
        ClientMission.status == "PLANNED"
    ).all()
    for sub in subsequent:
        prereqs = (sub.content or {}).get("prerequisites", [])
        if mission.template_code in prereqs:
            sub.reason = {**(sub.reason or {}), "dependency_dismissed": mission.template_code}

    nxt = _promote_next(db, plan)
    db.commit()
    return nxt


def update_checklist(db: Session, mission: ClientMission, checklist_state: List[Any]) -> ClientMission:
    """Salva o progresso interativo dos passos da missao (Spec: passos com checklist salvo)."""
    if mission.status not in ("CURRENT", "IN_PROGRESS", "PLANNED"):
        raise ValueError("Só é possível atualizar o checklist de missões disponíveis na etapa atual.")
    mission.checklist_state = checklist_state
    if mission.status in ("CURRENT", "PLANNED"):
        mission.status = "IN_PROGRESS"
        mission.started_at = mission.started_at or _now()
        _log(db, mission, "started")
    _log(db, mission, "checklist_updated", {"items_checked": sum(1 for x in checklist_state if x)})
    db.commit()
    return mission


def block_mission(db: Session, mission: ClientMission, code: str, note: str = "") -> Optional[ClientMission]:
    if code not in BLOCKER_CODES:
        raise ValueError("Motivo de bloqueio inválido.")
    if mission.status not in ACTIVE:
        raise ValueError("Só é possível sinalizar bloqueio na missão em foco.")
    mission.status, mission.blocker_code, mission.blocker_note = "BLOCKED", code, (note or None)
    _log(db, mission, "blocked", {"code": code, "note": note})
    nxt = _promote_next(db, _plan_of(db, mission))
    db.commit()
    return nxt


def snooze_mission(db: Session, mission: ClientMission, days: int) -> Optional[ClientMission]:
    if mission.status not in ACTIVE:
        raise ValueError("Só é possível adiar a missão em foco.")
    days = max(1, min(int(days), 14))
    mission.status, mission.available_from = "SNOOZED", _now() + timedelta(days=days)
    _log(db, mission, "snoozed", {"days": days})
    nxt = _promote_next(db, _plan_of(db, mission))
    db.commit()
    return nxt


def reopen_mission(db: Session, mission: ClientMission) -> ClientMission:
    if mission.status not in ("BLOCKED", "SNOOZED", "NOT_APPLICABLE"):
        raise ValueError("Esta missão não pode ser reaberta.")
    plan = _plan_of(db, mission)
    in_progress = db.query(ClientMission).filter(
        ClientMission.plan_id == plan.id, ClientMission.status == "IN_PROGRESS").first()
    for other in db.query(ClientMission).filter(ClientMission.plan_id == plan.id, ClientMission.status == "CURRENT"):
        other.status = "PLANNED"
    mission.status = "PLANNED" if in_progress else "CURRENT"
    mission.available_from = mission.blocker_code = mission.blocker_note = None
    _log(db, mission, "reopened")
    db.commit()
    return mission


# --------------------------------------------------------------------------- visoes e estados
def _brt_now() -> datetime:
    return datetime.now(timezone(timedelta(hours=-3)))


def greeting_period() -> str:
    hour = _brt_now().hour
    return "Bom dia" if hour < 12 else "Boa tarde" if hour < 18 else "Boa noite"


def mission_dict(m: ClientMission, full: bool = False) -> Dict[str, Any]:
    c = m.content or {}
    ev_type = m.evidence_type or c.get("evidence_type", "text")
    is_essential = m.area in ("fundacao", "oferta", "copy") and m.week == 1
    data = {
        "id": m.id,
        "code": m.template_code,
        "area": m.area,
        "week": m.week,
        "status": m.status,
        "title": c.get("title"),
        "summary": c.get("summary"),
        "estimated_minutes": c.get("estimated_minutes"),
        "available_from": m.available_from.isoformat() if m.available_from else None,
        "evidence_type": ev_type,
        "checklist_state": m.checklist_state or [],
        "is_essential": is_essential,
        "month": (m.week - 1) // 4 + 1,
        "mission_role": (c.get("help") or {}).get("mission_role") if isinstance(c.get("help"), dict) else None,
        "intensity_tier": (c.get("help") or {}).get("intensity_tier") if isinstance(c.get("help"), dict) else None,
        "month": (m.week - 1) // 4 + 1,
    }
    if full:
        indicator = c.get("indicator")
        if indicator and not CAPABILITIES.get(indicator.get("requires", "")):
            indicator = None
        data.update({
            "context": c.get("context"),
            "instructions": c.get("instructions", []),
            "resource": c.get("resource", {}),
            "completion": c.get("completion"),
            "expected_result": c.get("expected_result"),
            "indicator": indicator,
            "has_help": bool(c.get("help")),
            "volume_ref": c.get("volume_ref"),
            "next_code": c.get("next_code"),
            "reason": m.reason,
            "prerequisites": c.get("prerequisites", []),
            "result_window_days": c.get("result_window_days", 7),
            "recommendation_ref": c.get("recommendation_ref"),
            "evidence_data": m.evidence_data or {},
            "started_at": m.started_at.isoformat() if m.started_at else None,
            "completed_at": m.completed_at.isoformat() if m.completed_at else None,
            "completion_note": m.completion_note,
            "evidence_url": m.evidence_url,
            "blocker_code": m.blocker_code,
            "blocker_label": BLOCKER_CODES.get(m.blocker_code or ""),
            "blocker_note": m.blocker_note,
        })
        res_meta = c.get("resource") if isinstance(c.get("resource"), dict) else {}
        help_meta = c.get("help") if isinstance(c.get("help"), dict) else {}
        data.update({
            "mission_role": help_meta.get("mission_role"),
            "intensity_tier": help_meta.get("intensity_tier"),
            "implementation_intention": help_meta.get("implementation_intention"),
            "business_type_adaptations": help_meta.get("business_type_adaptations"),
            "why_now": res_meta.get("why_now") or c.get("context"),
            "what_to_do": res_meta.get("what_to_do") or c.get("summary"),
            "how_to_do": res_meta.get("how_to_do") or res_meta.get("body"),
            "deliverable": res_meta.get("deliverable") or c.get("expected_result"),
            "completion_criteria_detail": res_meta.get("completion_criteria_detail") or c.get("completion"),
            "next_step_unlocks": res_meta.get("next_step_unlocks"),
        })
    return data


def milestones(missions: List[ClientMission]) -> List[Dict[str, Any]]:
    live = [m for m in missions if m.status != "BACKLOG"]
    result, found_current = [], False
    for key, label, codes in MILESTONES:
        group = [m for m in live if m.template_code in codes]
        done = [m for m in group if m.status in ("DONE", "NOT_APPLICABLE")]
        complete = (not group) or len(done) == len(group)
        if complete:
            state = "done"
        elif not found_current:
            state, found_current = "current", True
        else:
            state = "upcoming"
        result.append({
            "key": key,
            "label": label,
            "state": state,
            "done": len(done),
            "total": len(group)
        })
    return result


def _plan_missions(db: Session, plan: ClientPlan) -> List[ClientMission]:
    return db.query(ClientMission).filter(ClientMission.plan_id == plan.id).order_by(ClientMission.sequence).all()


def determine_interface_state(
    briefing: Optional[ClientBriefing],
    current: Optional[ClientMission],
    missions: List[ClientMission],
    week_missions: List[ClientMission]
) -> str:
    """
    Os 7 estados de interface da Spec §6.3:
    1. primeiro_acesso
    2. em_andamento
    3. concluido
    4. bloqueado
    5. sem_dados
    6. sem_tarefas_no_dia
    7. falha_tecnica
    """
    # 5. Sem dados
    if not briefing or getattr(briefing, "completeness", 0.0) < 0.15:
        return "sem_dados"

    live = [m for m in missions if m.status != "BACKLOG"]
    done = [m for m in live if m.status in ("DONE", "NOT_APPLICABLE")]

    # 3. Concluido
    if live and len(done) == len(live):
        return "concluido"

    # 4. Bloqueado
    if any(m.status == "BLOCKED" for m in live) and (not current or current.status == "BLOCKED"):
        return "bloqueado"

    # 1. Primeiro acesso
    if len(done) == 0 and current and current.status == "CURRENT":
        return "primeiro_acesso"

    # 6. Sem tarefas no dia (semana concluida ou adiada sem missao ativa)
    week_done = [m for m in week_missions if m.status in ("DONE", "NOT_APPLICABLE")]
    if week_missions and len(week_done) == len(week_missions) and not current:
        return "sem_tarefas_no_dia"

    # 2. Em andamento
    if current:
        return "em_andamento"

    return "sem_tarefas_no_dia"


def today_view(db: Session, tenant: Tenant, user: User) -> Dict[str, Any]:
    plan = generate_plan(db, tenant, user)
    sync_journey(db, tenant, user)
    nxt = _promote_next(db, plan)
    db.commit()
    missions = _plan_missions(db, plan)
    live = [m for m in missions if m.status != "BACKLOG"]
    done = [m for m in live if m.status in ("DONE", "NOT_APPLICABLE")]
    week_no = nxt.week if nxt else max([m.week for m in live] + [1])
    week_missions = [m for m in live if m.week == week_no]
    first_win = next((m for m in live if m.status == "DONE"), None)
    start = plan.cycle_started_at or plan.generated_at or _now()
    if start.tzinfo is None:
        start = start.replace(tzinfo=timezone.utc)
    form = load_form(tenant.client_briefing)
    ctx = build_context(tenant, user, form)

    interface_state = determine_interface_state(
        tenant.client_briefing, nxt, missions, week_missions
    )

    # Buscar ativos gerados para exibir valor acumulado
    tenant_assets = db.query(Asset).filter(
        Asset.tenant_id == tenant.id, Asset.is_active.is_(True)
    ).order_by(Asset.created_at.desc()).limit(10).all()

    return {
        "greeting": {"period": greeting_period(), "nome": ctx["nome"], "marca": ctx["marca"]},
        "interface_state": interface_state,
        "tenant_activated": bool(tenant.activated_at),
        "current": mission_dict(nxt, full=True) if nxt else None,
        "week": {
            "number": week_no,
            "done": len([m for m in week_missions if m in done]),
            "total": len(week_missions),
            "missions": [mission_dict(m) for m in week_missions],
        },
        "progress": {
            "done": len(done),
            "total": len(live),
            "percent": round(100 * len(done) / len(live)) if live else 0,
        },
        "attention": [mission_dict(m, full=True) for m in live if m.status == "BLOCKED"],
        "snoozed": [mission_dict(m) for m in live if m.status == "SNOOZED"],
        "milestones": milestones(missions),
        "cycle": {
            "number": plan.cycle,
            "day": max(1, (_now() - start).days + 1),
            "total_days": 30,
        },
        "first_win_done": first_win is not None,
        "plan_complete": nxt is None and bool(live) and all(
            m.status in ("DONE", "NOT_APPLICABLE", "BLOCKED") for m in live
        ),
        "assets": [
            {
                "id": a.id,
                "asset_type": a.asset_type,
                "title": a.title,
                "content": a.content,
                "version": a.version,
                "created_at": a.created_at.isoformat(),
            }
            for a in tenant_assets
        ],
    }


def plan_view(db: Session, tenant: Tenant, user: User) -> Dict[str, Any]:
    plan = generate_plan(db, tenant, user)
    missions = _plan_missions(db, plan)
    weeks = []
    titles = {
        1: "Fundação e Caminho Claro",
        2: "Oferta e Provas Reais",
        3: "Conteúdo e Ativação",
        4: "Medição e Otimização",
    }
    names = {1: "Fundação", 2: "Oferta", 3: "Ativação", 4: "Otimização"}
    for w in range(1, PLAN_WEEKS + 1):
        items = [m for m in missions if m.week == w and m.status != "BACKLOG"]
        weeks.append({
            "number": w,
            "name": names[w],
            "title": titles.get(w, f"Semana {w}"),
            "done": len([m for m in items if m.status in ("DONE", "NOT_APPLICABLE")]),
            "total": len(items),
            "missions": [mission_dict(m) for m in items],
        })
    return {
        "weeks": weeks,
        "backlog": [mission_dict(m) for m in missions
                    if m.status == "BACKLOG" and m.template_code not in JOURNEY_CODES],
        "milestones": milestones(missions),
        "signals": plan.signals,
    }


# --------------------------------------------------------------------------- trilha de 12 meses
def _plan_start(plan: ClientPlan) -> datetime:
    start = plan.cycle_started_at or plan.generated_at or _now()
    return start if start.tzinfo else start.replace(tzinfo=timezone.utc)


def current_week(plan: ClientPlan) -> int:
    return max(1, (_now() - _plan_start(plan)).days // 7 + 1)


def refresh_plan_context(db: Session, tenant: Tenant, user: Optional[User], plan: ClientPlan) -> None:
    """Sincroniza o texto renderizado de todas as missoes do plano com os dados reais atuais do cliente no banco."""
    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    ctx = build_context(tenant, user, load_form(briefing))
    ctx_sig = json.dumps(ctx, sort_keys=True, ensure_ascii=False)
    sigs = dict(plan.signals or {})
    if sigs.get("_ctx_sig") == ctx_sig:
        return
    templates = {t.code: t for t in db.query(MissionTemplate).all()}
    missions = db.query(ClientMission).filter(ClientMission.plan_id == plan.id).all()
    for m in missions:
        t = templates.get(m.template_code)
        if t:
            rendered = _render(t, ctx)
            if m.content != rendered:
                m.content = rendered
    sigs["_ctx_sig"] = ctx_sig
    plan.signals = sigs


def sync_journey(db: Session, tenant: Tenant, user: Optional[User] = None) -> ClientPlan:
    """Materializa as missoes dos meses 2-12 (idempotente) e libera as que ja chegaram na data.

    Missoes futuras ficam em BACKLOG (invisiveis na tela Hoje); ao chegar a semana
    delas viram PLANNED e entram na fila de foco e no Kanban.
    """
    plan = generate_plan(db, tenant, user)
    seed_catalog(db)
    refresh_plan_context(db, tenant, user, plan)
    # Limpa missoes de jornada antigas (Meses 2-12) que nao existem mais na JOURNEY_VERSION atual e nao foram concluidas
    for old_m in db.query(ClientMission).filter(
        ClientMission.plan_id == plan.id,
        ClientMission.week > PLAN_WEEKS,
        ~ClientMission.template_code.in_(JOURNEY_CODES),
    ).all():
        if old_m.status != "DONE":
            db.delete(old_m)
    db.flush()
    existing = {m.template_code: m for m in db.query(ClientMission).filter(
        ClientMission.plan_id == plan.id, ClientMission.template_code.in_(JOURNEY_CODES)).all()}
    missing = [c for c in JOURNEY_CODES if c not in existing]
    if missing:
        briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
        ctx = build_context(tenant, user, load_form(briefing))
        templates = db.query(MissionTemplate).filter(MissionTemplate.code.in_(missing)).all()
        for t in sorted(templates, key=lambda x: (x.week, x.priority)):
            db.add(ClientMission(
                plan_id=plan.id, tenant_id=tenant.id, template_code=t.code,
                template_version=t.version, area=t.area, week=t.week,
                sequence=1000 + t.week * 100 + t.priority, status="BACKLOG",
                content=_render(t, ctx), reason={"journey": True},
                evidence_type=t.evidence_type or "text", evidence_data={}, checklist_state=[],
            ))
        db.flush()
    week_now = current_week(plan)
    released = False
    for m in db.query(ClientMission).filter(
            ClientMission.plan_id == plan.id, ClientMission.status == "BACKLOG",
            ClientMission.template_code.in_(JOURNEY_CODES)).all():
        if m.week <= week_now:
            m.status = "PLANNED"
            released = True
    if released or missing:
        db.flush()
        _promote_next(db, plan)
    db.commit()
    return plan


def journey_view(db: Session, tenant: Tenant, user: User) -> Dict[str, Any]:
    """Visao macro da jornada: 12 fases, missoes de cada uma, estado e proxima acao."""
    plan = sync_journey(db, tenant, user)
    missions = _plan_missions(db, plan)
    start = _plan_start(plan)
    week_now = current_week(plan)
    focus = next((m for m in missions if m.status in ACTIVE), None)
    focus_month = ((focus.week - 1) // 4 + 1) if focus else 1
    month_now = min(12, max((week_now - 1) // 4 + 1, focus_month))
    by_month: Dict[int, List[ClientMission]] = {}
    for m in missions:
        if m.status == "NOT_APPLICABLE" and m.template_code not in JOURNEY_CODES and m.week > PLAN_WEEKS:
            continue
        by_month.setdefault((m.week - 1) // 4 + 1, []).append(m)

    finished = ("DONE", "NOT_APPLICABLE")
    phases = []
    for ph in PHASES:
        n = ph["month"]
        items = sorted(by_month.get(n, []), key=lambda x: (x.week, x.sequence, x.id))
        done = len([m for m in items if m.status in finished])
        if items and done == len(items):
            state = "done"
        elif n == month_now:
            state = "current"
        elif n < month_now:
            state = "overdue"
        else:
            state = "locked"
        phases.append({
            **ph,
            "state": state,
            "unlock_date": (start + timedelta(days=(n - 1) * DAYS_PER_MONTH)).isoformat(),
            "done": done, "total": len(items),
            "percent": round(100 * done / len(items)) if items else 0,
            "missions": [mission_dict(m, full=True) for m in items],
        })

    all_items = [m for items in by_month.values() for m in items]
    done_all = len([m for m in all_items if m.status in finished])
    tenant_assets = db.query(Asset).filter(
        Asset.tenant_id == tenant.id, Asset.is_active.is_(True)
    ).order_by(Asset.created_at.desc()).limit(20).all()
    return {
        "current_month": month_now,
        "current_week": max(week_now, focus.week if focus else 1),
        "day": max(1, (_now() - start).days + 1),
        "total_months": 12,
        "overall": {"done": done_all, "total": len(all_items),
                    "percent": round(100 * done_all / len(all_items)) if all_items else 0},
        "next_action": mission_dict(focus, full=True) if focus else None,
        "intensity_route": (plan.signals or {}).get("intensity_route", "regular") if isinstance(plan.signals, dict) else "regular",
        "continuity_panel": build_continuity_panel(db, tenant),
        "month_meta": MONTH_12_META if month_now == 12 else (MONTH_11_META if month_now == 11 else (MONTH_10_META if month_now == 10 else (MONTH_09_META if month_now == 9 else (MONTH_08_META if month_now == 8 else (MONTH_07_META if month_now == 7 else (MONTH_06_META if month_now == 6 else (MONTH_05_META if month_now == 5 else (MONTH_04_META if month_now == 4 else (MONTH_03_META if month_now == 3 else (MONTH_02_META if month_now == 2 else MONTH_01_META)))))))))),
        "all_month_metas": {"1": MONTH_01_META, "2": MONTH_02_META, "3": MONTH_03_META, "4": MONTH_04_META, "5": MONTH_05_META, "6": MONTH_06_META, "7": MONTH_07_META, "8": MONTH_08_META, "9": MONTH_09_META, "10": MONTH_10_META, "11": MONTH_11_META, "12": MONTH_12_META},
        "blocker_responses": BLOCKER_RESPONSES,
        "weekly_review_questions": WEEKLY_REVIEW_QUESTIONS,
        "weekly_reviews": (plan.signals or {}).get("weekly_reviews", {}) if isinstance(plan.signals, dict) else {},
        "phases": phases,
        "assets": [
            {
                "id": a.id,
                "mission_id": a.mission_id,
                "asset_type": a.asset_type,
                "title": a.title,
                "content": a.content,
                "version": a.version,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in tenant_assets
        ],
    }
