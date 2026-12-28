"""PEMEE — Codificador deterministico e verificador de independencia real de origens."""
from __future__ import annotations

import re
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple
from urllib.parse import urlparse

RULE_CODER_ID = "rule_coder_v1"
CODEBOOK_VERSION = "1.0"
FIRST_PARTY_ORIGIN_KEY = "first_party:client_self_report"

_FIRST_PARTY_CATALOG_IDS = frozenset({"client_first_party_crm", "google_search_console"})
_DOMAIN_CATALOG_IDS = frozenset({"competitor_public_web", "authorized_funnel_material"})
_SOCIAL_VOC_CATALOG_IDS = frozenset({
    "youtube_public_voc", "x_social_licensed", "instagram_social_licensed", "public_reviews_voc",
})
_MULTI_PART_TLDS = (".com.br", ".org.br", ".net.br", ".gov.br", ".edu.br", ".co.uk")
_VOC_PROMO_TERMS = (
    "curso", "mentoria", "palestra", "entre agora", "faça sua aplicação",
    "faca sua aplicacao", "link na bio", "cupom", "inscrição", "inscricao", "clique aqui",
)
_LAUGH_RE = re.compile(r"(?:k{3,}|rsrs+|ha(?:ha)+)", re.IGNORECASE)
_BIZ_NOISE_EXEMPT_TERMS = ("agencia", "agência", "cliente", "lead", "venda", "icp", "b2b", "roi", "preco", "preço")


def is_voc_spam_or_noise(text: str) -> bool:
    """Identifica spam promocional com URL ou ruido/risada curta sem valor analitico de VoC."""
    clean = re.sub(r"\s+", " ", (text or "")).strip()
    if len(clean) < 35:
        return True
    low = clean.lower()
    if ("http://" in low or "https://" in low) and any(t in low for t in _VOC_PROMO_TERMS):
        return True
    if len(clean) < 60 and _LAUGH_RE.search(low) and not any(t in low for t in _BIZ_NOISE_EXEMPT_TERMS):
        return True
    return False

_CODING_RULES: Tuple[Tuple[str, str, Tuple[str, ...], str], ...] = (
    ("market_structure", "solo_digital_operation", ("uma única pessoa", "uma unica pessoa", "faz tudo sozinho", "59,2%", "76,2%"), "Operacao digital concentrada em 1 pessoa."),
    ("market_structure", "channel_concentration", ("um ou dois canais", "78,8%", "marketplaces", "multicanal"), "Concentracao de atuacao em poucos canais digitais."),
    ("market_structure", "macro_smb_digital_maturity", ("maturidade digital", "pequenos negócios", "pequenos negocios", "mei", "epp", "cnpjs"), "Dados estruturais de maturidade/porte de PMEs."),
    ("competitive_positioning", "b2b_sales_consulting", ("máquina de vendas", "maquina de vendas", "vendas b2b", "vendas complexas", "consultoria de vendas", "consultoria comercial"), "Posicionamento de consultoria em vendas B2B."),
    ("competitive_positioning", "abm_demand_gen", ("abm", "account based marketing", "geração de demanda", "geracao de demanda", "icp", "growth marketing"), "Oferta focada em ABM, ICP e geracao de demanda."),
    ("competitive_positioning", "ai_tech_ecosystem", ("ecossistemas de ia", "plataforma com ia", "automação", "automacao", "hubspot", "tecnologias de vendas"), "Uso de tecnologia/IA/CRM como pilar da oferta."),
    ("pricing_and_offer", "explicit_price_mention", ("r$", "us$", "investimento", "12x", "parcela"), "Mencao explicita a preco ou condicao comercial."),
    ("pricing_and_offer", "diagnostic_cta_funnel", ("diagnóstico", "diagnostico", "falar com especialista", "agendar", "reunião", "reuniao", "whatsapp"), "Conversao orientada a diagnostico ou contato consultivo."),
    ("pricing_and_offer", "guarantee_signal", ("garantia", "reembolso", "incondicional", "devolução", "devolucao"), "Mencao a garantia ou reversao de risco."),
    ("consumer_pain_and_jtbd", "lead_quality_gap", ("leads chegam", "não geram vendas", "nao geram vendas", "qualidade dos leads", "perdendo oportunidades"), "Dor declarada de leads sem conversao em vendas."),
    ("consumer_pain_and_jtbd", "operational_bottleneck", ("gargalos operacionais", "gargalo", "não dá conta", "nao da conta", "sobrecarga"), "Gargalo operacional para executar marketing/vendas."),
    ("consumer_pain_and_jtbd", "agency_burnout_distrust", ("agência", "agencia", "prometeram", "não deu resultado", "nao deu resultado", "dinheiro jogado fora", "enganação", "enganacao", "tráfego sem venda", "trafego sem venda"), "Frustracao ou desconfianca relatada com agencias/consultorias."),
    ("pricing_and_offer", "pricing_objection_signal", ("caro", "muito caro", "preço", "preco", "orçamento", "orcamento", "roi", "retorno", "vale a pena"), "Sinal de objecao ou avaliacao de retorno sobre investimento."),
    ("consumer_pain_and_jtbd", "diy_overload_pain", ("faço tudo", "faco tudo", "sem tempo", "sozinho", "equipe pequena", "time enxuto"), "Sobrecarga operacional para executar marketing/vendas internamente."),
)


def extract_root_domain(url_or_ref: str) -> str:
    """Extrai o dominio registravel normalizado (sem www.) para agrupar origens de concorrentes."""
    raw = (url_or_ref or "").strip().lower()
    if "://" in raw:
        host = (urlparse(raw).hostname or "").strip().lower()
    else:
        host = raw.split("/")[0].split(":")[0].strip().lower()
    if host.startswith("www."):
        host = host[4:]
    if not host:
        return "unknown"
    parts = [p for p in host.split(".") if p]
    if len(parts) <= 2:
        return ".".join(parts)
    for suffix in _MULTI_PART_TLDS:
        if host.endswith(suffix) and len(parts) >= 3:
            return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def resolve_independent_origin_key(source: Any, observation: Optional[Any] = None) -> str:
    """Mapeia (source, observation) para a chave canonica de origem independente real."""
    cat_id = str(getattr(source, "catalog_source_id", "") or "").strip()
    url_or_ref = str(getattr(source, "url_or_ref", "") or "").strip()
    if cat_id in _FIRST_PARTY_CATALOG_IDS:
        return FIRST_PARTY_ORIGIN_KEY
    if cat_id == "primary_human_research":
        author = str(getattr(observation, "pseudonymized_author", "") or "").strip()
        token = re.sub(r"[^a-z0-9_-]+", "_", (author or url_or_ref).lower()).strip("_") or "unknown"
        return f"human_participant:{token}"
    if cat_id in _DOMAIN_CATALOG_IDS:
        return f"competitor_domain:{extract_root_domain(url_or_ref)}"
    if cat_id in _SOCIAL_VOC_CATALOG_IDS:
        return f"social_voc:{cat_id}"
    return f"institutional:{cat_id or 'unknown'}"


def analyze_claim_origin_independence(
    supporting_observations: Sequence[Any],
    sources_by_id: Mapping[str, Any],
) -> Dict[str, Any]:
    """Verifica independencia real entre fontes suportando uma claim."""
    all_keys: List[str] = []
    seen_all: set[str] = set()
    has_first_party = False
    has_primary_human = False

    for obs in supporting_observations:
        src = sources_by_id.get(getattr(obs, "source_id", ""))
        if src is None:
            continue
        cat_id = str(getattr(src, "catalog_source_id", "") or "").strip()
        key = resolve_independent_origin_key(src, obs)
        if key == FIRST_PARTY_ORIGIN_KEY or cat_id in _FIRST_PARTY_CATALOG_IDS:
            has_first_party = True
        if cat_id == "primary_human_research":
            has_primary_human = True
        if key not in seen_all:
            seen_all.add(key)
            all_keys.append(key)

    external_keys = [k for k in all_keys if k != FIRST_PARTY_ORIGIN_KEY]
    is_only_first_party = has_first_party and len(external_keys) == 0
    return {
        "all_origin_keys": all_keys,
        "external_origin_keys": external_keys,
        "has_first_party": has_first_party,
        "has_primary_human": has_primary_human,
        "is_only_first_party": is_only_first_party,
        "independent_external_count": len(external_keys),
        "can_corroborate": len(external_keys) >= 2,
    }


def auto_code_observation(observation: Any, source: Any) -> List[Tuple[str, str, str]]:
    """Classifica deterministicamente uma observacao em (dimension, code_label, notes)."""
    text_l = f"{getattr(observation, 'excerpt', '')} {getattr(observation, 'context_summary', '')}".lower()
    cat_id = str(getattr(source, "catalog_source_id", "") or "").strip()
    matches: List[Tuple[str, str, str]] = []
    seen: set[Tuple[str, str]] = set()

    if cat_id == "client_first_party_crm":
        matches.append(("consumer_pain_and_jtbd", "founder_self_report_baseline", "Autodeclaracao 1P (nao corrobora sozinha)."))
        seen.add(("consumer_pain_and_jtbd", "founder_self_report_baseline"))
    elif cat_id == "primary_human_research":
        matches.append(("consumer_pain_and_jtbd", "buyer_interview_signal", "Sinal de pesquisa primaria humana pseudonimizada."))
        seen.add(("consumer_pain_and_jtbd", "buyer_interview_signal"))
    elif cat_id in _SOCIAL_VOC_CATALOG_IDS or cat_id == "consumidor_gov_br":
        matches.append(("consumer_pain_and_jtbd", "social_voc_signal", "Sinal de netnografia/VoC publica (pseudonimizada); nao comprova WTP."))
        seen.add(("consumer_pain_and_jtbd", "social_voc_signal"))

    for dim, code, keywords, note in _CODING_RULES:
        if any(kw in text_l for kw in keywords) and (dim, code) not in seen:
            matches.append((dim, code, note))
            seen.add((dim, code))

    if not matches:
        if cat_id in _DOMAIN_CATALOG_IDS:
            matches.append(("competitive_positioning", "competitor_surface_context", "Contexto publico de concorrente."))
        else:
            matches.append(("market_structure", "contextual_evidence", "Evidencia contextual sem regra especifica."))
    return matches
