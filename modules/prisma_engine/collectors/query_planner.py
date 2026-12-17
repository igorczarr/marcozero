"""
MARCO ZERO — Query Planner Atômico para Coleta Multi-Fonte (`query_planner.py`).

Desacopla as buscas em fontes reais (Meta Ad Library, SEO/SERP, Reclame Aqui,
Google Maps, YouTube, Reddit, App Stores) do rótulo longo do subnicho/taxonomia,
gerando termos curtos (2-4 palavras) alinhados à oferta e aos substitutos reais.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List

_OPS_CRM_TRIGGERS = (
    "crm",
    "gestao",
    "gestão",
    "estrutura empresarial",
    "estruturacao operacional",
    "estruturação operacional",
    "white label",
    "white-label",
    "planilha",
    "projetos",
    "tarefas",
    "financeiro",
    "pequenas empresas",
    "prestadores de servico",
    "prestadores de serviço",
    "processos",
)

_STOPWORDS_PT = {
    "a", "o", "as", "os", "de", "da", "do", "das", "dos", "e", "em", "na", "no",
    "nas", "nos", "para", "por", "com", "sem", "um", "uma", "que", "se", "ao",
    "ou", "como", "mais", "seu", "sua", "seus", "suas", "sobre", "entre",
}


def _strip_accents(text: str) -> str:
    norm = unicodedata.normalize("NFKD", str(text or ""))
    return norm.encode("ascii", "ignore").decode("ascii")


def _slugify(text: str) -> str:
    asc = _strip_accents(text).lower().strip()
    return re.sub(r"[^a-z0-9]+", "_", asc).strip("_")[:64] or "geral"


def _shorten_query(phrase: str, max_words: int = 4) -> str:
    """Normaliza e encurta uma frase para 2-4 palavras úteis sem pontuação composta."""
    cleaned = re.split(r"[,;|&/\n]+", str(phrase or ""))[0]
    cleaned = re.sub(r"[^\w\sáàâãéêíóôõúüç-]", " ", cleaned, flags=re.IGNORECASE)
    tokens = [t for t in cleaned.split() if t]
    if not tokens:
        return ""
    if len(tokens) <= max_words:
        return " ".join(tokens)
    meaningful = [t for t in tokens if t.lower() not in _STOPWORDS_PT]
    chosen = meaningful[:max_words] if len(meaningful) >= 2 else tokens[:max_words]
    return " ".join(chosen)


def _dedupe_keep_order(items: List[str], *, max_items: int = 6) -> List[str]:
    out: List[str] = []
    seen: set[str] = set()
    for raw in items:
        s = re.sub(r"\s+", " ", str(raw or "")).strip()
        if len(s) < 3:
            continue
        key = _strip_accents(s).lower()
        if key not in seen:
            seen.add(key)
            out.append(s)
        if len(out) >= max_items:
            break
    return out


def _detect_ops_crm_pme(corpus: str) -> bool:
    low = _strip_accents(corpus).lower()
    hits = sum(1 for tok in _OPS_CRM_TRIGGERS if _strip_accents(tok).lower() in low)
    return hits >= 3


@dataclass
class HarvestQueryPlan:
    vertical_id: str
    intent_detected: str
    pain_queries: List[str] = field(default_factory=list)
    competitor_queries: List[str] = field(default_factory=list)
    meta_ads_queries: List[str] = field(default_factory=list)
    seo_base_term: str = ""
    seo_aliases: List[str] = field(default_factory=list)
    local_queries: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def build_harvest_plan(
    briefing: Dict[str, Any],
    *,
    tenant_niche: str = "",
    city: str = "",
) -> HarvestQueryPlan:
    """Constrói plano de queries curtas e aderentes à oferta real descrita no briefing."""
    b = briefing or {}
    desc = str(b.get("business_description") or "").strip()
    mech = str(b.get("unique_mechanism") or "").strip()
    obj = str(b.get("main_objection_from_clients") or "").strip()
    study_name = str(b.get("study_name") or "").strip()
    subniche_slug = str(b.get("subniche_slug") or "").strip()
    raw_kws = [str(k).strip() for k in (b.get("keywords") or []) if str(k).strip()]
    resolved_city = str(city or b.get("city") or b.get("geo_scope") or "").strip()

    comp_raw = b.get("competitor_urls") or ""
    explicit_comps: List[str] = []
    if isinstance(comp_raw, str) and comp_raw.strip():
        explicit_comps = [c.strip() for c in re.split(r"[\n,;]+", comp_raw) if c.strip()]
    elif isinstance(comp_raw, list):
        explicit_comps = [str(c).strip() for c in comp_raw if str(c).strip()]

    corpus = " ".join([desc, mech, obj, " ".join(raw_kws[:12]), study_name, tenant_niche])

    if _detect_ops_crm_pme(corpus):
        vertical_id = "estruturacao_operacional_crm_pme"
        pain_seed = [
            "organizar pequena empresa",
            "sistema gestao empresa",
            "CRM pequenas empresas",
            "controle financeiro PME",
            "gestao clientes projetos",
            "sair das planilhas",
        ]
        # Preserva keywords curtas de alta intenção do briefing (ex.: CRM, WhatsApp) sem inflar
        for kw in raw_kws[:10]:
            short_kw = _shorten_query(kw, max_words=4)
            if short_kw and len(short_kw.split()) >= 2:
                pain_seed.append(short_kw)
        pain_queries = _dedupe_keep_order(pain_seed, max_items=6)

        competitor_queries = _dedupe_keep_order(
            explicit_comps
            + [
                "Omie",
                "Conta Azul",
                "ClickUp",
                "Bling",
                "Pipefy",
                "Agendor",
            ],
            max_items=6,
        )
        meta_ads_queries = _dedupe_keep_order(
            [
                "CRM pequenas empresas",
                "gestao financeira PME",
                "sistema gestao empresa",
                "Omie",
                "Conta Azul",
            ],
            max_items=5,
        )
        seo_base_term = "sistema gestao pequenas empresas"
        seo_aliases = _dedupe_keep_order(
            [
                "CRM pequenas empresas",
                "gestao empresarial PME",
                "consultoria processos empresa",
                "plataforma gestao servicos",
            ],
            max_items=4,
        )
        local_queries = _dedupe_keep_order(
            (
                [
                    f"consultoria gestao empresarial {resolved_city}",
                    f"sistema gestao empresa {resolved_city}",
                    f"CRM empresas {resolved_city}",
                ]
                if resolved_city and resolved_city.lower() != "brasil"
                else ["consultoria gestao PME", "implantacao CRM empresas"]
            ),
            max_items=4,
        )
        return HarvestQueryPlan(
            vertical_id=vertical_id,
            intent_detected="ops_crm_pme",
            pain_queries=pain_queries,
            competitor_queries=competitor_queries,
            meta_ads_queries=meta_ads_queries,
            seo_base_term=seo_base_term,
            seo_aliases=seo_aliases,
            local_queries=local_queries,
        )

    # Caminho genérico reutilizável para qualquer outra vertical
    vertical_id = _slugify(subniche_slug or study_name or tenant_niche or "geral")
    short_kws = [_shorten_query(k, max_words=4) for k in raw_kws[:12]]
    short_kws = [k for k in short_kws if len(k.split()) >= 2]

    desc_phrases = [
        _shorten_query(seg, max_words=4)
        for seg in re.split(r"[.;\n]+", f"{study_name}. {desc}")
        if seg.strip()
    ]
    desc_phrases = [p for p in desc_phrases if len(p.split()) >= 2]

    base_clean = _shorten_query(study_name or tenant_niche, max_words=4)
    pain_queries = _dedupe_keep_order(short_kws + desc_phrases + [base_clean], max_items=6)
    if not pain_queries:
        pain_queries = [base_clean or "consultoria empresarial"]

    comp_seed = [
        _shorten_query(c, max_words=4) for c in explicit_comps
    ] + [f"{pain_queries[0]} sistema", f"melhor {pain_queries[0]}"]
    competitor_queries = _dedupe_keep_order(comp_seed, max_items=6)

    meta_seed = [_shorten_query(q, max_words=3) for q in pain_queries] + [base_clean]
    meta_ads_queries = _dedupe_keep_order([m for m in meta_seed if m], max_items=5)

    seo_base_term = pain_queries[0] if pain_queries else (base_clean or "gestao")
    seo_aliases = _dedupe_keep_order(pain_queries[1:] + meta_ads_queries, max_items=4)
    local_queries = _dedupe_keep_order(
        (
            [f"{seo_base_term} {resolved_city}", f"{base_clean or seo_base_term} {resolved_city}"]
            if resolved_city and resolved_city.lower() != "brasil"
            else [seo_base_term]
        ),
        max_items=4,
    )

    return HarvestQueryPlan(
        vertical_id=vertical_id,
        intent_detected="generic_briefing",
        pain_queries=pain_queries,
        competitor_queries=competitor_queries,
        meta_ads_queries=meta_ads_queries,
        seo_base_term=seo_base_term,
        seo_aliases=seo_aliases,
        local_queries=local_queries,
    )
