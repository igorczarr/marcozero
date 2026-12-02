"""
Briefing PRISMA: normalizacao, checagem de integridade e mapeamento para o PersonaStudy.

Tudo aqui e deterministico (sem LLM): detecta campos herdados de outro modelo de negocio,
metas incoerentes com o tipo de oferta, publicos misturados e objecoes que escondem mais
de uma hipotese. Os avisos viram contexto para o planejador de pesquisa e orientacao no formulario.
"""
import re
import unicodedata
from typing import Any, Dict, List, Optional

from modules.prisma_engine.fields import FIELD_KEYS, is_authorized

GENERIC_ADJECTIVES = (
    "humanizado", "humanizada", "exclusivo", "exclusiva", "personalizado", "personalizada",
    "inovador", "inovadora", "premium", "diferenciado", "diferenciada", "qualidade",
    "excelencia", "completo", "completa", "unico", "unica", "sob medida", "de ponta",
)

CLINICAL_WORDS = ("paciente", "pacientes", "consulta", "consultas", "prontuario", "tratamento")
FREE_PRICE_WORDS = ("gratis", "gratuito", "gratuita", "free", "sem custo", "de graca")
SALES_WORDS = ("vender", "vendas", "venda de vagas", "faturar", "faturamento", "receita", "vendar")
THESIS_REJECTION_WORDS = ("falacia", "mentira", "golpe", "nao acredito", "balela", "enganacao", "bobagem")
AVAILABILITY_WORDS = ("tempo", "agenda", "ocupado", "ocupada", "corrido", "corrida")

# Tipos de negocio em que os campos clinicos fazem sentido
CLINICAL_TYPES = {"saude", "servico", "local"}


def _norm(text: Any) -> str:
    raw = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode("ascii")
    return raw.lower().strip()


def _has_any(text: str, words: tuple) -> bool:
    n = _norm(text)
    return any(re.search(rf"\b{re.escape(w)}\b", n) for w in words)


def parse_list(value: Any) -> List[str]:
    """Aceita virgula, ponto-e-virgula, quebra de linha ou barra vertical."""
    if isinstance(value, list):
        items = value
    else:
        items = re.split(r"[\n;|,]+", str(value or ""))
    seen, out = set(), []
    for item in items:
        clean = re.sub(r"\s+", " ", str(item)).strip(" -*•\t")
        key = _norm(clean)
        if clean and key not in seen:
            seen.add(key)
            out.append(clean)
    return out


def parse_audience_int(value: Any) -> Optional[int]:
    """Extrai o primeiro numero de '1000 seguidores / 30 clientes por mes' (aceita 1.000 e 2k)."""
    text = _norm(value)
    match = re.search(r"(\d[\d\.\s]*)(k|mil)?\b", text)
    if not match:
        return None
    digits = re.sub(r"[\.\s]", "", match.group(1))
    if not digits.isdigit():
        return None
    number = int(digits)
    if match.group(2):
        number *= 1000
    return number


def parse_links(value: Any) -> List[str]:
    out = []
    for item in parse_list(value):
        for token in item.split():
            if token.startswith(("http://", "https://", "www.")) or "." in token and "/" in token:
                out.append(token if token.startswith("http") else f"https://{token}")
    return list(dict.fromkeys(out))


def normalize(values: Dict[str, Any]) -> Dict[str, Any]:
    """Limpa espacos, padroniza handle e tipo, e devolve apenas chaves conhecidas."""
    clean: Dict[str, Any] = {}
    for key in FIELD_KEYS:
        raw = values.get(key, "")
        clean[key] = re.sub(r"[ \t]+", " ", str(raw or "")).strip()
    handle = clean.get("social_handle", "")
    if handle:
        handle = handle.replace("https://www.instagram.com/", "").replace("https://instagram.com/", "")
        handle = handle.strip("/@ ").split("?")[0]
        clean["social_handle"] = f"@{handle}" if handle else ""
    clean["business_type"] = _norm(clean.get("business_type", "")) or "hibrido"
    depth = _norm(clean.get("research_depth", ""))
    clean["research_depth"] = depth if depth in ("essencial", "avancado", "profundo") else "essencial"
    clean["data_authorization"] = "sim" if is_authorized(clean.get("data_authorization")) else ""
    return clean


def _warn(field: str, severity: str, message: str, suggestion: str) -> Dict[str, str]:
    return {"field": field, "severity": severity, "message": message, "suggestion": suggestion}


def check_integrity(values: Dict[str, Any]) -> List[Dict[str, str]]:
    """Lista de avisos de integridade da informacao do briefing."""
    v = normalize(values)
    warnings: List[Dict[str, str]] = []
    btype = v["business_type"]

    # 1. Campo clinico em negocio que nao e clinico (ex.: evento com "30 pacientes/clientes por mes")
    if btype not in CLINICAL_TYPES and _has_any(
        f"{v['audience_size']} {v['best_clients']} {v['capacity_info']}", CLINICAL_WORDS
    ):
        warnings.append(_warn(
            "audience_size", "alta",
            "A base de clientes menciona 'pacientes/consultas', termo de outro modelo de negócio.",
            "Reescreva em termos do seu modelo (ex.: participantes por edição, inscritos, comparecimento).",
        ))

    # 2. Oferta gratuita com meta de vendas
    is_free = _has_any(v["ticket_price"], FREE_PRICE_WORDS)
    goals_text = f"{v['goal_short_term']} {v['primary_goal_30d']} {v['success_metric']}"
    if is_free and _has_any(goals_text, SALES_WORDS):
        warnings.append(_warn(
            "goal_short_term", "alta",
            "A oferta é gratuita, mas a meta fala em 'vender'. O resultado comercial real é outro.",
            "Meça inscrições qualificadas e taxa de comparecimento; a receita vem da etapa seguinte.",
        ))

    # 3. Mais de um publico no mesmo campo
    persona = v["target_persona"]
    if persona and (re.search(r"\b(e|ou)\b", _norm(persona)) or "," in persona or "/" in persona):
        parts = [p for p in re.split(r"\s+e\s+|\s+ou\s+|,|/", persona, flags=re.IGNORECASE) if p.strip()]
        if len(parts) >= 2:
            warnings.append(_warn(
                "target_persona", "media",
                f"O campo descreve {len(parts)} públicos possíveis ({'; '.join(p.strip() for p in parts[:4])}).",
                "O estudo vai tratá-los como segmentos por necessidade, cada um com motivação e argumento próprios.",
            ))

    # 4. Objecao que mistura disponibilidade e rejeicao da tese
    objection = v["core_pains"]
    if objection and _has_any(objection, AVAILABILITY_WORDS) and _has_any(objection, THESIS_REJECTION_WORDS):
        warnings.append(_warn(
            "core_pains", "media",
            "A objeção mistura falta de tempo (disponibilidade) com descrença na tese (rejeição).",
            "São hipóteses diferentes, com respostas diferentes. O estudo vai investigá-las separadamente.",
        ))

    # 5. Diferencial feito de adjetivos
    differentiation = v["differentiation"]
    if differentiation:
        found = [a for a in GENERIC_ADJECTIVES if _has_any(differentiation, (a,))]
        words = len(differentiation.split())
        if found and words <= 12:
            warnings.append(_warn(
                "differentiation", "media",
                f"O diferencial usa termos genéricos ({', '.join(found[:3])}), comuns a quase todo concorrente.",
                "Descreva o que muda na prática: método, experiência, prazo, garantia ou prova.",
            ))
        elif words < 5:
            warnings.append(_warn(
                "differentiation", "baixa",
                "O diferencial está curto demais para ser investigado.",
                "Explique em uma ou duas frases o que você faz de diferente do que o mercado já oferece.",
            ))

    # 6. Oferta descritiva (so o tema) em eventos e infoprodutos
    promise = v["promise"]
    if btype in ("evento", "infoproduto") and promise:
        has_benefit = _has_any(promise, ("aprender", "descobrir", "sair", "levar", "resolver", "conseguir", "dominar", "saber"))
        if not has_benefit and len(promise.split()) <= 14:
            warnings.append(_warn(
                "promise", "media",
                "A oferta descreve o assunto, mas não diz o que a pessoa leva nem por que vale o tempo dela.",
                "Acrescente a descoberta concreta, a decisão que ela poderá tomar e por que não bastaria assistir a um vídeo.",
            ))

    # 7. Audiencia so com seguidores
    if v["audience_size"] and re.search(r"seguidor", _norm(v["audience_size"])) and not re.search(
        r"(cliente|lead|participante|inscrit|aluno|contato|venda)", _norm(v["audience_size"])
    ):
        warnings.append(_warn(
            "audience_size", "baixa",
            "Só há número de seguidores, que não mede capacidade comercial.",
            "Some leads, clientes, participantes ou conversões por mês.",
        ))

    # 8. Tipo nao informado
    if not _norm(values.get("business_type", "")):
        warnings.append(_warn(
            "business_type", "media",
            "O tipo de negócio não foi informado. O estudo assumirá 'híbrido'.",
            "Escolha o tipo para receber perguntas e indicadores adequados ao seu modelo.",
        ))

    return warnings


def missing_required(values: Dict[str, Any]) -> List[str]:
    from modules.prisma_engine.fields import REQUIRED_KEYS
    v = normalize(values)
    return [k for k in REQUIRED_KEYS if not str(v.get(k, "")).strip()]


def to_persona_study_kwargs(values: Dict[str, Any], tenant_id: int) -> Dict[str, Any]:
    """
    Mapeia o briefing PRISMA para os campos do formulario original (Motor V3 / PersonaStudy),
    preservando o contrato usado pelo orquestrador legado. O briefing completo vai em platforms_config.
    """
    v = normalize(values)
    keywords = parse_list(v["keywords"])
    audience_parts = [v["target_persona"], v["category_service"]]
    long_goal = v["goal_long_term"]
    return {
        "tenant_id": tenant_id,
        "study_name": v["niche"] or v["name"],
        "owner_name": v["name"],
        "owner_instagram": v["social_handle"].lstrip("@"),
        "business_type": v["business_type"],
        "business_description": v["promise"],
        "price_range": v["ticket_price"],
        "unique_mechanism": v["differentiation"],
        "goals_short_term": v["goal_short_term"],
        "goals_mid_term": long_goal,
        "goals_long_term": long_goal,
        "current_audience_size": parse_audience_int(v["audience_size"]),
        "desired_audience_profile": v["target_persona"],
        "main_objection_from_clients": v["core_pains"],
        "google_business_name": v["google_business_name"],
        "audience_description": " | ".join(p for p in audience_parts if p) or v["niche"],
        "audience_keywords": keywords,
        "audience_language": "pt",
        "audience_geo": v["geo_scope"] or "Brasil",
        "macro_niche_slug": v.get("macro_niche_slug") or None,
        "subniche_slug": v.get("subniche_slug") or None,
        "custom_niche_label": v.get("custom_niche_label") or None,
        "platforms_config": {
            "method": "PRISMA",
            "prisma_briefing": v,
            "macro_niche_slug": v.get("macro_niche_slug") or "",
            "subniche_slug": v.get("subniche_slug") or "",
            "custom_niche_label": v.get("custom_niche_label") or "",
            "geo_scope": v.get("geo_scope") or "",
            "competitor_urls": v.get("competitors") or "",
        },
    }
