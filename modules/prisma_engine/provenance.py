"""
MARCO ZERO — Governança de Proveniência de Dados (`Meu Negócio` <-> `PRISMA` <-> `Estúdio`).

Resolve:
- B7: `get_business_profile` deixava valores de exemplo/padrão indistinguíveis de dados reais declarados
  pelo cliente, contaminando o Briefing do PRISMA e o DNA do Estúdio.
- B10: `extract_study_dna_and_gate` inventava citações e dores genéricas quando faltava evidência,
  mascarando lacunas reais do estudo.

Fontes oficiais de proveniência (`ProvenanceSource`):
- `declared`: informado ou editado explicitamente pelo cliente.
- `prisma_accepted`: proposto pelo Estudo PRISMA e aceito pelo cliente.
- `inferred`: inferido de integração verificada (ex.: conta conectada).
- `default`: não informado pelo cliente (padrão vazio / template inicial ignorado pelo motor).
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set, Tuple

VALID_PROVENANCE_SOURCES = {"declared", "prisma_accepted", "inferred", "default"}

# Strings de template/placeholder historicamente injetadas pelo backend ou pelo INITIAL_PROFILE do frontend.
# Se um campo nunca recebeu meta explícita `declared`/`prisma_accepted` e coincide com esses textos,
# sua origem real é `default` e NÃO pode alimentar o PRISMA nem o DNA do Estúdio como fato.
KNOWN_STOCK_DEFAULTS: Dict[str, Tuple[Any, ...]] = {
    "brand_name": ("Presença Autoral", "Sua Marca", "Meu Negócio"),
    "founder_name": ("Estrategista", "Especialista"),
    "founder_role": ("Fundador & Diretor Geral",),
    "city_state": ("São Paulo, SP · Brasil",),
    "instagram_handle": ("@sua.marca",),
    "niche": (
        "Serviços Especializados",
        "Serviços Especializados & Consultoria",
        "Especialistas & Serviços de Alto Valor",
    ),
    "subniche": ("Estratégia de Posicionamento e Autoridade",),
    "market_segment": ("B2B",),
    "business_model": ("Consultoria & Serviços Especializados",),
    "years_in_market": ("3-5 anos", "3 a 5 anos"),
    "monthly_revenue_tier": ("R$ 50.000 a R$ 100.000",),
    "avg_ticket": ("R$ 5.000",),
    "flagship_offer_name": ("Programa de Acompanhamento Estratégico",),
    "flagship_price": ("R$ 5.000", "Sob consulta"),
    "core_promise": (
        "Posicionar a sua marca com clareza, autoridade e atração previsível de clientes qualificados.",
    ),
    "hidden_problem": (
        "Execução desconectada da proposta de valor central",
        "Execução dispersa e conteúdos sem conexão com o processo real de vendas da empresa.",
    ),
    "unique_mechanism": (
        "Método Autoral com Atendimento Estruturado",
        "Método Marco Zero: Diagnóstico de posicionamento aliado a criação de conteúdo autoral e página de conversão.",
        "Atendimento autoral",
    ),
    "delivery_format": (
        "Presencial & Online",
        "Híbrido (Encontros Estratégicos + Execução)",
    ),
    "guarantee_type": (
        "Garantia Condicional de Execução",
        "Garantia Condicional de Entrega e Acompanhamento de Resultados",
    ),
    "deliverables": (
        "Diagnóstico Inicial, Plano Tático de 30 Dias, Acompanhamento Semanal e Produção Autoral",
        "Estudo do Negócio em 5 Volumes, Página de Links Sob Medida, Pautas Semanais do Estúdio e Métricas de Conversão.",
    ),
    "target_buyer_role": (
        "Empresários e Tomadores de Decisão",
        "Empresários, Fundadores e Tomadores de Decisão",
    ),
    "demographics": (
        "30 a 55 anos, fundadores e líderes de negócios",
        "30 a 55 anos, líderes com operação ativa e clientes regulares",
    ),
    "core_pain": (
        "Dependência excessiva de indicações e tempo gasto em reuniões improdutivas",
        "Dependência excessiva de indicações boca-a-boca e perda de tempo com reuniões desqualificadas.",
    ),
    "core_desire": (
        "Previsibilidade de novos clientes qualificados e posicionamento soberano",
        "Ter uma presença clara onde o cliente já chega pronto para comprar, respeitando o preço e a experiência da marca.",
    ),
    "sales_objection": (
        "Será que esse método funciona especificamente para o meu tipo de operação?",
        "Será que este método se aplica exatamente ao meu segmento?",
    ),
    "daily_symptoms": (
        "Sensação de estar sempre apagando incêndios, sem clareza de retorno nas ações digitais",
        "Sensação de apagar incêndios diariamente e esforço de divulgação com retorno incerto.",
    ),
    "false_belief": (
        "Achar que precisa postar todo dia sem estratégia comercial",
        "Acreditar que precisa postar todo dia ou seguir tendências passageiras para crescer no digital.",
    ),
    "brand_archetype": ("O Sábio / O Soberano", "Especialista e Consultivo"),
    "tone_of_voice": (
        "Soberano, Autoral, Preciso e Incisivo",
        "Claro, Autoral, Direto e Confiável",
    ),
    "forbidden_terms": (
        "Gatilhos baratos, 'arraste para cima', 'clique no link da bio', promessas milagrosas, jargões genéricos de marketing",
        "Promessas exageradas, 'arraste para cima', 'clique no link da bio', fórmulas mágicas, jargões genéricos de IA.",
    ),
    "editorial_pillars": (
        ["Tese de Mercado & Diagnóstico", "Bastidores & Métodos Reais", "Estudos de Caso & Resultados"],
        [
            "Visão de Mercado e Diagnóstico Prático",
            "Bastidores do Método e Processo de Trabalho",
            "Estudos de Caso e Provas Concretas",
        ],
    ),
    "common_enemy": (
        "O marketing amador e genérico gerado por IA sem alma",
        "A divulgação genérica de posts vazios sem estratégia comercial.",
    ),
}

ALL_BUSINESS_PROFILE_FIELDS: Tuple[str, ...] = (
    "brand_name",
    "legal_name",
    "document_id",
    "founder_name",
    "founder_role",
    "email",
    "whatsapp",
    "city_state",
    "website_url",
    "instagram_handle",
    "niche",
    "subniche",
    "macro_niche_slug",
    "subniche_slug",
    "custom_niche_label",
    "market_segment",
    "business_model",
    "years_in_market",
    "monthly_revenue_tier",
    "avg_ticket",
    "flagship_offer_name",
    "flagship_price",
    "core_promise",
    "hidden_problem",
    "unique_mechanism",
    "delivery_format",
    "guarantee_type",
    "deliverables",
    "target_buyer_role",
    "demographics",
    "core_pain",
    "core_desire",
    "sales_objection",
    "daily_symptoms",
    "false_belief",
    "brand_archetype",
    "tone_of_voice",
    "forbidden_terms",
    "editorial_pillars",
    "common_enemy",
)

# Conjunto achatado de strings de estoque para higienização rápida em `raw_data`
_ALL_STOCK_STRINGS_NORM: Set[str] = {
    " ".join(str(item).split()).strip().lower()
    for vals in KNOWN_STOCK_DEFAULTS.values()
    for item in vals
    if isinstance(item, str)
}


def _is_empty(val: Any) -> bool:
    if val is None:
        return True
    if isinstance(val, str):
        return val.strip() in {"", "None", "{}", "[]"}
    if isinstance(val, (list, dict)):
        return len(val) == 0
    return False


def is_stock_default_value(field: str, val: Any) -> bool:
    """Retorna True se `val` coincide exatamente com um placeholder padrão conhecido para `field`."""
    if _is_empty(val):
        return True
    candidates = KNOWN_STOCK_DEFAULTS.get(field, ())
    if isinstance(val, list):
        norm_val = [" ".join(str(x).split()).strip().lower() for x in val if str(x).strip()]
        if not norm_val:
            return True
        for cand in candidates:
            if isinstance(cand, list):
                norm_cand = [" ".join(str(x).split()).strip().lower() for x in cand]
                if norm_val == norm_cand:
                    return True
        return False

    norm_str = " ".join(str(val).split()).strip().lower()
    for cand in candidates:
        if isinstance(cand, str) and " ".join(cand.split()).strip().lower() == norm_str:
            return True
    return False


def is_any_stock_string(val: Any) -> bool:
    """Verifica se uma string livre veio de um template padrão conhecido."""
    if not isinstance(val, str):
        return False
    norm = " ".join(val.split()).strip().lower()
    return not norm or norm in _ALL_STOCK_STRINGS_NORM


def build_business_profile_meta_on_save(
    incoming_profile: Dict[str, Any],
    previous_profile: Optional[Dict[str, Any]] = None,
    previous_meta: Optional[Dict[str, Any]] = None,
    explicit_sources: Optional[Dict[str, str]] = None,
) -> Tuple[Dict[str, Any], Dict[str, Dict[str, Any]]]:
    """
    Higieniza um `PUT /business-profile` registrando a origem real de cada campo em `business_profile_meta`.
    - Campos vazios -> `default`.
    - Campos com `explicit_sources` válido -> usa a origem informada (`declared` | `prisma_accepted` | `inferred`).
    - Campos já `declared` ou `prisma_accepted` que não foram esvaziados -> preservam/atualizam origem.
    - Campos inéditos iguais ao template estático (`KNOWN_STOCK_DEFAULTS`) -> permanecem `default` (não contaminam o motor).
    - Qualquer valor autoral preenchido pelo cliente -> `declared`.
    """
    prev_bp = previous_profile or {}
    prev_meta = previous_meta or {}
    exp_src = explicit_sources or {}
    now_iso = datetime.now(timezone.utc).isoformat()

    cleaned_profile: Dict[str, Any] = {}
    meta: Dict[str, Dict[str, Any]] = {}

    for field in ALL_BUSINESS_PROFILE_FIELDS:
        val = incoming_profile.get(field)
        if isinstance(val, str):
            val = val.strip()

        prev_entry = prev_meta.get(field) if isinstance(prev_meta.get(field), dict) else {}
        prev_source = prev_entry.get("source") if prev_entry.get("source") in VALID_PROVENANCE_SOURCES else None
        prev_val = prev_bp.get(field)

        if _is_empty(val):
            clean_val: Any = [] if field == "editorial_pillars" else ""
            source = "default"
        elif exp_src.get(field) in VALID_PROVENANCE_SOURCES:
            clean_val = val
            source = exp_src[field]
        elif prev_source in ("declared", "prisma_accepted"):
            clean_val = val
            # Se o cliente editou manualmente um valor que antes era prisma_accepted, vira declared
            source = "declared" if (prev_source == "prisma_accepted" and val != prev_val) else prev_source
        elif is_stock_default_value(field, val):
            # Protege contra submissão integral de INITIAL_PROFILE não editado pelo frontend
            clean_val = [] if field == "editorial_pillars" else ""
            source = "default"
        else:
            clean_val = val
            source = "declared"

        cleaned_profile[field] = clean_val
        meta[field] = {
            "source": source,
            "status": "nao_informado" if source == "default" else "preenchido",
            "updated_at": now_iso if val != prev_val or not prev_entry.get("updated_at") else prev_entry.get("updated_at"),
        }

    return cleaned_profile, meta


def resolve_business_profile_with_provenance(
    *,
    tenant: Any,
    current_user: Any,
    raw_data: Optional[Dict[str, Any]],
    linkpage_data: Optional[Dict[str, Any]] = None,
) -> Tuple[Dict[str, Any], Dict[str, Dict[str, Any]]]:
    """
    Resolve todos os campos do `business_profile` com sua respectiva proveniência.
    Importante: campos sem dado real (`source == "default"`) retornam vazio (`""` / `[]`)
    e `status == "nao_informado"` em vez de inventar faturamento, arquétipo ou dores fictícias.
    """
    raw = raw_data if isinstance(raw_data, dict) else {}
    bp = raw.get("business_profile") if isinstance(raw.get("business_profile"), dict) else {}
    stored_meta = raw.get("business_profile_meta") if isinstance(raw.get("business_profile_meta"), dict) else {}
    lp = linkpage_data if isinstance(linkpage_data, dict) else {}
    lp_briefing = lp.get("briefing") if isinstance(lp.get("briefing"), dict) else {}

    def _pick(
        field: str,
        bp_val: Any,
        raw_candidates: Tuple[Any, ...] = (),
        inferred_candidates: Tuple[Any, ...] = (),
    ) -> Tuple[Any, str]:
        empty_val: Any = [] if field == "editorial_pillars" else ""
        m_entry = stored_meta.get(field) if isinstance(stored_meta.get(field), dict) else {}
        m_src = m_entry.get("source")

        # 1. Valor explícito salvo em business_profile
        if not _is_empty(bp_val):
            if m_src in ("declared", "prisma_accepted", "inferred"):
                return bp_val, m_src
            if m_src == "default" or is_stock_default_value(field, bp_val):
                pass
            else:
                return bp_val, "declared"

        # 2. Candidatos declarados no briefing/tenant (desde que não sejam placeholders de estoque)
        for cand in raw_candidates:
            if not _is_empty(cand) and not is_stock_default_value(field, cand):
                return cand, "declared"

        # 3. Candidatos inferidos de conta/autenticação (ex.: email do usuário, whatsapp da linkpage)
        for cand in inferred_candidates:
            if not _is_empty(cand) and not is_stock_default_value(field, cand):
                return cand, "inferred"

        return empty_val, "default"

    values: Dict[str, Any] = {}
    meta: Dict[str, Dict[str, Any]] = {}

    specs: List[Tuple[str, Tuple[Any, ...], Tuple[Any, ...]]] = [
        ("brand_name", (raw.get("project_name"), getattr(tenant, "name", None)), ()),
        ("legal_name", (), ()),
        ("document_id", (), ()),
        ("founder_name", (raw.get("founder_name"),), (getattr(current_user, "name", None),)),
        ("founder_role", (), ()),
        ("email", (), (getattr(current_user, "email", None),)),
        ("whatsapp", (), (lp_briefing.get("whatsapp"),)),
        ("city_state", (), ()),
        ("website_url", (), ()),
        ("instagram_handle", (raw.get("expert_instagram"), getattr(tenant, "social_handle", None)), ()),
        ("niche", (raw.get("niche"), getattr(tenant, "niche", None)), ()),
        ("subniche", (), ()),
        ("macro_niche_slug", (raw.get("macro_niche_slug"), getattr(tenant, "macro_niche_slug", None)), ()),
        ("subniche_slug", (raw.get("subniche_slug"), getattr(tenant, "subniche_slug", None)), ()),
        ("custom_niche_label", (raw.get("custom_niche_label"), getattr(tenant, "custom_niche_label", None)), ()),
        ("market_segment", (), ()),
        ("business_model", (), ()),
        ("years_in_market", (), ()),
        ("monthly_revenue_tier", (), ()),
        ("avg_ticket", (raw.get("ticket_price"),), ()),
        ("flagship_offer_name", (), ()),
        ("flagship_price", (raw.get("ticket_price"),), ()),
        ("core_promise", (getattr(tenant, "transformacao_desejada", None), raw.get("problem_solved")), ()),
        ("hidden_problem", (), ()),
        ("unique_mechanism", (raw.get("differentiation"),), ()),
        ("delivery_format", (raw.get("delivery_format"),), ()),
        ("guarantee_type", (), ()),
        ("deliverables", (), ()),
        ("target_buyer_role", (raw.get("buyer_occupation"),), ()),
        ("demographics", (), ()),
        ("core_pain", (getattr(tenant, "maior_medo", None), raw.get("voice_objections")), ()),
        ("core_desire", (getattr(tenant, "transformacao_desejada", None),), ()),
        ("sales_objection", (), ()),
        ("daily_symptoms", (), ()),
        ("false_belief", (getattr(tenant, "falsa_crenca", None), raw.get("voice_common_complaint")), ()),
        ("brand_archetype", (), ()),
        ("tone_of_voice", (raw.get("current_tone"),), ()),
        ("forbidden_terms", (), ()),
        ("editorial_pillars", (), ()),
        ("common_enemy", (raw.get("attention_thief"),), ()),
    ]

    for field, raw_cands, inf_cands in specs:
        val, src = _pick(field, bp.get(field), raw_cands, inf_cands)
        values[field] = val
        prev_updated = (stored_meta.get(field) or {}).get("updated_at") if isinstance(stored_meta.get(field), dict) else None
        meta[field] = {
            "value": val,
            "source": src,
            "status": "nao_informado" if src == "default" else "preenchido",
            "updated_at": prev_updated,
        }

    return values, meta


def extract_non_default_business_profile(raw_data: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Retorna apenas os campos de `business_profile` cuja origem NÃO é `default`.
    Usado por `_merge_study_values` (Briefing PRISMA) e `extract_study_dna_and_gate` (DNA do Estúdio).
    """
    if not isinstance(raw_data, dict):
        return {}
    bp = raw_data.get("business_profile")
    if not isinstance(bp, dict):
        return {}
    meta = raw_data.get("business_profile_meta") if isinstance(raw_data.get("business_profile_meta"), dict) else {}

    filtered: Dict[str, Any] = {}
    for field, val in bp.items():
        if _is_empty(val):
            continue
        m_entry = meta.get(field) if isinstance(meta.get(field), dict) else {}
        m_src = m_entry.get("source")
        if m_src == "default":
            continue
        if m_src is None and is_stock_default_value(field, val):
            continue
        filtered[field] = val
    return filtered
