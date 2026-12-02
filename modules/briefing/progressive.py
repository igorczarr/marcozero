"""Motor de Onboarding Progressivo, Cálculo de Completude e Resiliência de Rascunho.

Especificação Funcional (§5.2, §15, AC-03, AC-12):
- Duas camadas: Mínimo para começar (~5 min) e Aprofundamento contextual.
- Autosave persistente: nada é perdido em recarregamentos.
- Pré-preenchimento inteligente: dados da Linkpage e Tenant não são solicitados duas vezes.
- Lacunas explícitas com rótulos amigáveis.
"""
from typing import Dict, Any, Tuple, List
from datetime import datetime, timezone
from database.models import Tenant, ClientBriefing


ESSENTIAL_FIELDS = [
    {"code": "project_name", "label": "Nome do Negócio ou Marca", "category": "essential", "weight": 12.5},
    {"code": "niche", "label": "Nicho ou Segmento de Atuação", "category": "essential", "weight": 12.5},
    {"code": "primary_goal", "label": "Objetivo Comercial Primário", "category": "essential", "weight": 12.5},
    {"code": "offer_description", "label": "Descrição da Oferta ou Serviço Principal", "category": "essential", "weight": 12.5},
]

DEPTH_FIELDS = [
    {"code": "ticket_price", "label": "Faixa de Preço / Ticket Médio", "category": "depth", "weight": 8.0},
    {"code": "problem_solved", "label": "Principal Problema Resolvido", "category": "depth", "weight": 8.0},
    {"code": "tangible_result", "label": "Resultado ou Transformação Tangível", "category": "depth", "weight": 8.0},
    {"code": "differentiation", "label": "Diferencial ou Por que Escolhem Você", "category": "depth", "weight": 8.0},
    {"code": "buyer_audience", "label": "Perfil do Cliente Ideal", "category": "depth", "weight": 6.0},
    {"code": "voice_objections", "label": "Dúvidas e Objeções Comuns do Público", "category": "depth", "weight": 6.0},
    {"code": "competitors", "label": "Referências ou Concorrentes", "category": "depth", "weight": 6.0},
]


def extract_prefill_data(tenant: Tenant) -> Dict[str, Any]:
    """
    Recupera dados já fornecidos no cadastro, tenant ou Linkpage
    para garantir que nenhuma informação seja solicitada duas vezes (AC-03).
    """
    prefill = {
        "project_name": tenant.name or "",
        "expert_instagram": tenant.social_handle or "",
        "niche": tenant.niche or "",
    }

    # Puxar dados da Linkpage se já completada
    if tenant.linkpage_data and isinstance(tenant.linkpage_data, dict):
        lp_data = tenant.linkpage_data.get("data", {})
        if isinstance(lp_data, dict):
            if not prefill["project_name"] and lp_data.get("title"):
                prefill["project_name"] = lp_data.get("title")
            if lp_data.get("bio"):
                prefill["offer_description"] = lp_data.get("bio")
            if lp_data.get("city_state"):
                prefill["city_state"] = lp_data.get("city_state")
            if lp_data.get("expert_name"):
                prefill["expert_name"] = lp_data.get("expert_name")

    return prefill


def calculate_completeness(answers: Dict[str, Any]) -> Tuple[float, List[Dict[str, Any]], bool]:
    """
    Calcula a porcentagem real de completude (0 a 100),
    a lista de pendências e se a camada essencial foi atendida.
    """
    if not answers:
        answers = {}

    score = 0.0
    missing = []
    essential_missing = 0

    # 1. Avaliar Campos Essenciais
    for item in ESSENTIAL_FIELDS:
        code = item["code"]
        val = answers.get(code)
        if val is not None and str(val).strip() != "":
            score += item["weight"]
        else:
            missing.append({
                "code": code,
                "label": item["label"],
                "category": "essential",
                "is_required": True,
            })
            essential_missing += 1

    # 2. Avaliar Campos de Aprofundamento
    for item in DEPTH_FIELDS:
        code = item["code"]
        val = answers.get(code)
        # Se preenchido OU marcado explicitamente como "ainda não tenho" / "ignorado"
        if val is not None and str(val).strip() != "":
            score += item["weight"]
        else:
            missing.append({
                "code": code,
                "label": item["label"],
                "category": "depth",
                "is_required": False,
            })

    completeness_pct = min(100.0, round(score, 1))
    is_minimal_complete = (essential_missing == 0)

    return completeness_pct, missing, is_minimal_complete


def merge_draft_answers(briefing: ClientBriefing, new_answers: Dict[str, Any], current_step: int = 1) -> ClientBriefing:
    """
    Mescla novas respostas ao dicionário persistido de respostas,
    atualiza campos nativos do briefing e recalcula a completude.
    """
    answers = dict(briefing.answers or {})
    answers.update(new_answers)
    briefing.answers = answers
    briefing.current_step = current_step

    # Atualizar campos nativos para compatibilidade contínua com os motores V8 e plano de 30 dias
    if "project_name" in answers and answers["project_name"]:
        briefing.project_name = str(answers["project_name"]).strip()
    if "niche" in answers and answers["niche"]:
        briefing.niche = str(answers["niche"]).strip()
    if "primary_goal" in answers and answers["primary_goal"]:
        briefing.business_goal = str(answers["primary_goal"]).strip()
    if "offer_description" in answers and answers["offer_description"]:
        briefing.unique_value_proposition_raw = str(answers["offer_description"]).strip()
    if "problem_solved" in answers and answers["problem_solved"]:
        briefing.current_challenges = str(answers["problem_solved"]).strip()
    if "buyer_audience" in answers and answers["buyer_audience"]:
        briefing.target_audience_raw = str(answers["buyer_audience"]).strip()

    # Recalcular métricas de completude
    completeness_pct, missing_list, is_min = calculate_completeness(answers)
    briefing.completeness = completeness_pct
    briefing.missing_fields = missing_list
    briefing.updated_at = datetime.now(timezone.utc)

    return briefing
