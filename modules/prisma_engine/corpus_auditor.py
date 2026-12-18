"""
PRISMA 2.1 — Auditoria Física de Corpus, Filtro B2B em 4 Tiers e Deduplicação (`corpus_auditor.py`).

Separa sinais elegíveis B2B (`core_b2b`) de benchmarks adjacentes (`adjacent_benchmark`),
quarentenas legais/ambíguas (`quarantine`) e ruído de consumo (`excluded`), garantindo
estratificação sem dominância de plataforma (`<= 50%`) sobre o Data Lake Silver.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple
from urllib.parse import parse_qs, urlparse

import duckdb
from sklearn.feature_extraction.text import TfidfVectorizer

from modules.prisma_engine.collectors.sources import is_source_allowed_for_report
from modules.prisma_engine.lake import detect_language_fast

B2B_CATEGORIES: Tuple[str, ...] = (
    "crm_gestao_comercial",
    "erp_gestao_empresarial",
    "tarefas_projetos",
    "comunicacao_empresarial",
    "planilhas_produtividade",
    "gestao_financeira_pme",
    "atendimento_cx",
)

CORE_B2B_APP_REGISTRY: Dict[str, str] = {
    "br.com.agendor": "crm_gestao_comercial",
    "com.pipedrive": "crm_gestao_comercial",
    "net.plugcrm": "crm_gestao_comercial",
    "com.ploomes.mobileapp": "crm_gestao_comercial",
    "com.appgodz.evh": "crm_gestao_comercial",
    "com.salesforce.chatter": "crm_gestao_comercial",
    "com.hubspot.android": "crm_gestao_comercial",
    "com.zoho.crm": "crm_gestao_comercial",
    "com.kommo.app": "crm_gestao_comercial",
    "com.organisyssoftware.bling": "erp_gestao_empresarial",
    "br.com.omie": "erp_gestao_empresarial",
    "com.omie.app": "erp_gestao_empresarial",
    "br.com.omie.pdv": "erp_gestao_empresarial",
    "br.com.vhsys": "erp_gestao_empresarial",
    "com.br.vhsys.parceiros": "erp_gestao_empresarial",
    "com.gestaoclick.merp": "erp_gestao_empresarial",
    "org.bhc.android": "erp_gestao_empresarial",
    "com.treintaapp": "erp_gestao_empresarial",
    "co.mangotechnologies.clickup": "tarefas_projetos",
    "com.clickup.max": "tarefas_projetos",
    "com.asana.app": "tarefas_projetos",
    "com.pipefy.app": "tarefas_projetos",
    "com.monday.monday": "tarefas_projetos",
    "com.atlassian.android.jira.core": "tarefas_projetos",
    "com.slack": "comunicacao_empresarial",
    "com.microsoft.teams": "comunicacao_empresarial",
    "com.contaazul.mobile.pro.ca_mobile_pro": "gestao_financeira_pme",
    "br.com.nibo.customer": "gestao_financeira_pme",
    "br.com.uol.ps.pagvendas.gp": "gestao_financeira_pme",
    "com.olist.bank.contadigital": "gestao_financeira_pme",
    "com.tallosapp": "atendimento_cx",
    "com.agendaclick.app": "atendimento_cx",
    "com.zendesk.android": "atendimento_cx",
    "com.freshdesk.helpdesk": "atendimento_cx",
}

ADJACENT_BENCHMARK_APPS: Dict[str, str] = {
    "com.whatsapp.w4b": "benchmark_comunicacao_substituto",
    "com.mercadopago.wallet": "benchmark_suporte_pagamentos",
    "com.google.android.apps.docs.editors.sheets": "contexto_substituto_planilha",
    "com.microsoft.office.excel": "contexto_substituto_planilha",
    "com.trello": "benchmark_organizacao_tarefas",
    "notion.id": "benchmark_produtividade_docs",
    "com.todoist": "benchmark_tarefas_individuais",
    "com.cron.calendar": "benchmark_agenda_produtividade",
}

QUARANTINE_APP_IDS: Dict[str, str] = {"com.mercadolibre": "ambiguous_buyer_vs_seller_marketplace"}

EXCLUDED_APP_IDS: set[str] = {
    "com.picpay",
    "br.com.uol.ps.myaccount",
    "cicero.minhasfinancas",
    "com.whatsapp",
    "io.ionic.controledegastos",
    "com.investtools.radar",
    "com.asanayoga.asanarebel",
    "com.live.bling.android",
}

_EXCLUDED_GENRES: set[str] = {
    "HEALTH_AND_FITNESS", "SOCIAL", "DATING", "ENTERTAINMENT", "LIFESTYLE", "SHOPPING",
    "MUSIC_AND_AUDIO", "PHOTOGRAPHY", "WEATHER", "TRAVEL_AND_LOCAL", "FOOD_AND_DRINK",
    "COMICS", "SPORTS", "PERSONALIZATION",
}

_CONSUMER_BLOCKLIST_PHRASES: Tuple[str, ...] = (
    "picpay", "pagbank", "yoga", "fitness", "bate-papo", "video chat",
    "minhas financas", "minha financa", "controle financeiro pessoal", "controle de gastos",
    "ir da bolsa", "whatsapp messenger", "figurinhas", "status de video",
    "apostas", "tigrinho", "cassino", "namoro", "jogo ",
    "nao gasta dinheiro o dia todo", "gastos pessoais", "planilha de gastos pessoais", "meu salario",
    "primeiro emprego", "desde o primeiro emprego", "desde meu primeiro emprego",
    "carro e moto", "juntar dinheiro", "economia domestica", "educacao financeira pessoal",
    "reserva de emergencia", "tesouro direto", "mesada",
    "deixar de gastar", "anotar gastos", "anotava no caderno", "planilha pessoal",
    "minha planilha", "meu dinheiro", "meu orcamento", "gasto pessoal",
    "conta de luz", "cartao de credito pessoal", "formulazinhas",
)

_IBGE_OFF_TOPIC_PHRASES: Tuple[str, ...] = (
    "geodesia", "maregrafica", "cartografica", "nivel do mar",
    "rotas de integracao", "rede maregrafica", "rede geodesica", "sondagem maritima",
    "desigualdade racial", "saneamento", "mortalidade", "esperanca de vida",
    "cor ou raca", "censo demografico", "relatorio de gestao", "tribunal de contas", "tcu", "acordao",
)

_OPENALEX_OFF_TOPIC_PHRASES: Tuple[str, ...] = (
    "ipcc", "climate change", "mudancas climaticas", "global warming", "greenhouse",
    "biodiversity", "clinical trial", "patient", "cancer", "covid", "geodesy",
)

_YOUTUBE_B2B_CUES: Tuple[str, ...] = (
    "empresa", "pme", "negocio", "loja", "comercio", "cliente", "clientes", "equipe",
    "funcionario", "estoque", "nota fiscal", "nf-e", "nfe", "cnpj", "erp", "crm",
    "bling", "omie", "conta azul", "clickup", "pipedrive", "agendor", "implantacao",
    "faturamento", "vendas", "fornecedor", "processos", "gestao empresarial", "consultoria",
)

_EDUCATIONAL_VIDEO_CUES: Tuple[str, ...] = (
    "professor", "profesores", "explicando o que significa", "didatica", "aula ", "video aula", "curso de erp",
)

_DIRECTORY_AND_FAQ_BOILERPLATE: Tuple[str, ...] = (
    "lista de reclamacoes",
    "como entrar em contato",
    "veja a reputacao",
    "saiba se a empresa e confiavel",
    "duvidas frequentes",
    "perguntas frequentes",
    "como reclamar",
    "central de ajuda",
    "todas as reclamacoes para",
    "como solicito o cancelamento",
    "e importante lembrar que, caso esteja no periodo de teste",
    "e a empresa brasileira que esta transformando",
    "udemy",
    "videos do curso",
)

_OFF_TOPIC_ECOM_PHRASES: Tuple[str, ...] = (
    "dropshipping",
    "mercado livre sem estoque",
    "vender na amazon",
    "programa de afiliados",
    "renda extra na internet",
    "shopee do zero",
    "antiwoke",
    "fulfillment",
    "o sistema amazon",
    "bilionarias",
    "melhorar as postagens",
    "alugueis dos moveis",
    "abrir meu cnpj",
)

_IBGE_SEBRAE_B2B_TERMS: Tuple[str, ...] = (
    "pme", "microempresa", "pequena empresa", "pequenas empresas", "empreendedor",
    "servicos", "comercio", "empresas", "cnpj", "gestao", "crm", "erp",
    "digitalizacao", "produtividade", "pib", "faturamento", "negocio", "mei",
    "varejo", "mercado de trabalho",
)

_AMAZON_B2B_TERMS: Tuple[str, ...] = (
    "pequena empresa", "pequenas empresas", "pme", "erp", "crm",
    "gestao empresarial", "fluxo de caixa", "processos", "planilha", "organizacao",
)

EVIDENCE_NATURES: Tuple[str, ...] = (
    "experiencia_negativa_observada",
    "experiencia_positiva_observada",
    "comportamento_individual_contextual",
    "conteudo_educacional",
    "manifestacao_espontanea_contextual",
    "oferta_editorial_interesse_tematico",
    "fonte_secundaria_institucional",
    "evidencia_estatistica_metodologica",
    "experiencia_compra_comprovada",
)


def classify_evidence_nature(record: Dict[str, Any]) -> str:
    """Classifica a natureza epistemologica do registro em 9 categorias auditaveis (PRISMA 2.3)."""
    plat = str(record.get("platform") or "").strip().lower()
    norm = _norm_ascii(f"{record.get('title', '')} {record.get('text', '')}")
    if plat == "amazon":
        return "oferta_editorial_interesse_tematico"
    if plat == "ibge":
        return "evidencia_estatistica_metodologica"
    if plat in ("sebrae", "openalex", "macro_gov", "b2b_research"):
        return "fonte_secundaria_institucional"
    if any(p in norm for p in _CONSUMER_BLOCKLIST_PHRASES):
        return "comportamento_individual_contextual"
    if plat in ("youtube", "reddit"):
        if any(k in norm for k in ("tutorial", "passo a passo", "como fazer", "aula", "curso", "template")):
            return "conteudo_educacional"
        return "manifestacao_espontanea_contextual"
    if any(k in norm for k in ("contratei", "implantacao", "assinatura", "cancelei", "renovacao", "reembolso", "cobranca", "orcamento", "fatura")):
        if any(k in norm for k in ("elogio", "recomendo", "excelente", "nota 5/5", "nota 4/5", "atendimento otimo", "resolveu")):
            return "experiencia_positiva_observada"
        return "experiencia_compra_comprovada"
    if plat == "reclame_aqui" or any(k in norm for k in ("nota 1/5", "nota 2/5", "pessimo", "nao funciona", "trava", "sem suporte", "reclamacao")):
        return "experiencia_negativa_observada"
    if any(k in norm for k in ("nota 5/5", "nota 4/5", "excelente", "otimo", "parabens", "recomendo", "pratico", "eficiente")):
        return "experiencia_positiva_observada"
    if plat in ("google_business", "google_play"):
        return "experiencia_negativa_observada"
    return "manifestacao_espontanea_contextual"

_B2B_TITLE_HINTS: Tuple[Tuple[str, str], ...] = (
    ("agendor", "crm_gestao_comercial"), ("pipedrive", "crm_gestao_comercial"),
    ("rd station", "crm_gestao_comercial"), ("ploomes", "crm_gestao_comercial"),
    ("crm", "crm_gestao_comercial"), ("omie", "erp_gestao_empresarial"),
    ("bling", "erp_gestao_empresarial"), ("vhsys", "erp_gestao_empresarial"),
    ("gestaoclick", "erp_gestao_empresarial"), ("odoo", "erp_gestao_empresarial"),
    ("erp", "erp_gestao_empresarial"), ("pdv", "erp_gestao_empresarial"),
    ("estoque", "erp_gestao_empresarial"), ("faturamento", "erp_gestao_empresarial"),
    ("gestao empresarial", "erp_gestao_empresarial"), ("trinta", "erp_gestao_empresarial"),
    ("clickup", "tarefas_projetos"), ("asana", "tarefas_projetos"),
    ("pipefy", "tarefas_projetos"), ("projetos", "tarefas_projetos"),
    ("conta azul", "gestao_financeira_pme"), ("nibo", "gestao_financeira_pme"),
    ("pagvendas", "gestao_financeira_pme"), ("olist", "gestao_financeira_pme"),
    ("rd conversas", "atendimento_cx"), ("helpdesk", "atendimento_cx"),
    ("atendimento", "atendimento_cx"),
)

_OPENALEX_B2B_TERMS: Tuple[str, ...] = (
    "business", "enterprise", "management", "crm", "erp", "process", "software", "sme", "organization", "empresa"
)


def _norm_ascii(text: str) -> str:
    n = unicodedata.normalize("NFKD", (text or "").strip().lower())
    return re.sub(r"\s+", " ", n.encode("ascii", "ignore").decode("ascii")).strip()


def extract_app_id_from_url(url: str) -> str:
    if not url or "play.google.com" not in url:
        return ""
    try:
        return (parse_qs(urlparse(url).query).get("id") or [""])[0].strip().lower()
    except Exception:
        return ""


def classify_app_relevance(app_id: str = "", title: str = "", genre_id: str = "", query: str = "") -> Dict[str, Any]:
    """Classifica um aplicativo da Play Store em core_b2b, adjacent_benchmark, quarantine ou excluded."""
    aid = (app_id or "").strip().lower()
    norm_title = _norm_ascii(title)
    norm_all = f"{aid} {norm_title}"
    genre = (genre_id or "").strip().upper()

    if aid in EXCLUDED_APP_IDS:
        return {"relevance_tier": "excluded", "b2b_category": None, "reason": f"excluded_app:{aid}"}
    if aid in QUARANTINE_APP_IDS:
        return {"relevance_tier": "quarantine", "b2b_category": None, "reason": QUARANTINE_APP_IDS[aid]}
    if genre in _EXCLUDED_GENRES or genre.startswith("GAME"):
        return {"relevance_tier": "excluded", "b2b_category": None, "reason": f"excluded_genre:{genre}"}
    if any(p in norm_all for p in _CONSUMER_BLOCKLIST_PHRASES):
        return {"relevance_tier": "excluded", "b2b_category": None, "reason": "consumer_blocklist_match"}
    if aid in ADJACENT_BENCHMARK_APPS:
        return {"relevance_tier": "adjacent_benchmark", "b2b_category": "planilhas_produtividade" if ("sheets" in aid or "excel" in aid) else "comunicacao_empresarial", "reason": ADJACENT_BENCHMARK_APPS[aid]}
    if aid in CORE_B2B_APP_REGISTRY:
        return {"relevance_tier": "core_b2b", "b2b_category": CORE_B2B_APP_REGISTRY[aid], "reason": "registry_core_b2b"}
    for hint, cat in _B2B_TITLE_HINTS:
        if hint in norm_title or hint in aid:
            return {"relevance_tier": "core_b2b", "b2b_category": cat, "reason": f"b2b_title_hint:{hint}"}
    return {"relevance_tier": "quarantine", "b2b_category": None, "reason": f"unclassified_app:{aid or norm_title[:40]}"}


def classify_corpus_record(record: Dict[str, Any], *, strict_commercial: bool = True) -> Dict[str, Any]:
    """Audita um registro individual do Data Lake segundo governança legal, proveniência, idioma e pertinência B2B."""
    plat = str(record.get("platform") or "").strip().lower()
    text = str(record.get("text") or "").strip()
    title = str(record.get("source_title") or "").strip()
    url = str(record.get("source_url") or "").strip()
    query = str(record.get("query") or "").strip()
    lang = str(record.get("lang") or "pt").strip().lower()

    allowed, legal_reason = is_source_allowed_for_report(plat, strict_commercial=strict_commercial)
    if not allowed:
        return {"relevance_tier": "quarantine", "b2b_category": None, "legal_status": "quarantined_legal", "eligible_for_primary": False, "audit_reason": legal_reason}
    if len(text) < 15:
        return {"relevance_tier": "excluded", "b2b_category": None, "legal_status": "approved", "eligible_for_primary": False, "audit_reason": "text_too_short"}
    if not url and plat not in ("ibge", "sebrae", "google_autocomplete"):
        return {"relevance_tier": "excluded", "b2b_category": None, "legal_status": "approved", "eligible_for_primary": False, "audit_reason": "missing_provenance_url"}

    if plat == "google_play":
        meta = record.get("meta") if isinstance(record.get("meta"), dict) else {}
        aid = str(meta.get("app_id") or extract_app_id_from_url(url) or "").strip().lower()
        clean_title = re.sub(r"^Google Play\s*·\s*", "", title).split("(")[0].strip()
        res = classify_app_relevance(app_id=aid, title=clean_title, genre_id=str(meta.get("genre_id") or ""), query=query)
        tier = res["relevance_tier"]
        return {"relevance_tier": tier, "b2b_category": res["b2b_category"], "legal_status": "approved", "eligible_for_primary": tier == "core_b2b", "audit_reason": res["reason"]}

    if plat == "openalex":
        low_all = _norm_ascii(f"{title} {text} {query}")
        if any(p in low_all for p in _OPENALEX_OFF_TOPIC_PHRASES):
            return {"relevance_tier": "excluded", "b2b_category": None, "legal_status": "approved", "eligible_for_primary": False, "audit_reason": "openalex_off_topic"}
        ok = any(k in low_all for k in _OPENALEX_B2B_TERMS)
        return {"relevance_tier": "core_b2b" if ok else "excluded", "b2b_category": "erp_gestao_empresarial" if ok else None, "legal_status": "approved", "eligible_for_primary": ok, "audit_reason": "openalex_b2b_match" if ok else "openalex_off_topic"}

    if plat in ("reclame_aqui", "amazon", "youtube", "google_business"):
        norm_meta = _norm_ascii(f"{title} {text} {url}")
        if any(p in norm_meta for p in (_DIRECTORY_AND_FAQ_BOILERPLATE + _OFF_TOPIC_ECOM_PHRASES)):
            return {"relevance_tier": "excluded", "b2b_category": None, "legal_status": "approved", "eligible_for_primary": False, "audit_reason": "boilerplate_faq_or_off_topic"}
        if plat == "amazon" and not any(t in norm_meta for t in _AMAZON_B2B_TERMS):
            return {"relevance_tier": "excluded", "b2b_category": None, "legal_status": "approved", "eligible_for_primary": False, "audit_reason": "boilerplate_faq_or_off_topic"}
    if plat in ("ibge", "sebrae"):
        norm_macro = _norm_ascii(f"{title} {text}")
        if any(p in norm_macro for p in _IBGE_OFF_TOPIC_PHRASES) or not any(t in norm_macro for t in _IBGE_SEBRAE_B2B_TERMS):
            return {"relevance_tier": "excluded", "b2b_category": None, "legal_status": "approved", "eligible_for_primary": False, "audit_reason": "ibge_sebrae_off_topic"}
    else:
        if lang != "pt" or detect_language_fast(text, context_title=title) != "pt":
            return {"relevance_tier": "excluded", "b2b_category": None, "legal_status": "approved", "eligible_for_primary": False, "audit_reason": f"non_pt_language:{lang}"}
    if any(p in _norm_ascii(f"{title} {text}") for p in _CONSUMER_BLOCKLIST_PHRASES):
        return {"relevance_tier": "excluded", "b2b_category": None, "legal_status": "approved", "eligible_for_primary": False, "audit_reason": "consumer_noise_match"}
    if plat == "youtube":
        yt_norm = _norm_ascii(f"{title} {text}")
        if any(c in yt_norm for c in _EDUCATIONAL_VIDEO_CUES):
            return {"relevance_tier": "adjacent_benchmark", "b2b_category": "conteudo_educacional", "legal_status": "approved", "eligible_for_primary": False, "audit_reason": "educational_video_feedback"}
        if not any(c in yt_norm for c in _YOUTUBE_B2B_CUES):
            return {"relevance_tier": "excluded", "b2b_category": None, "legal_status": "approved", "eligible_for_primary": False, "audit_reason": "non_b2b_youtube_comment"}
    if plat == "amazon":
        return {
            "relevance_tier": "adjacent_benchmark",
            "b2b_category": "editorial_benchmark",
            "legal_status": "approved",
            "eligible_for_primary": False,
            "audit_reason": "editorial_book_catalog_adjacent",
        }
    return {"relevance_tier": "core_b2b", "b2b_category": "erp_gestao_empresarial", "legal_status": "approved", "eligible_for_primary": True, "audit_reason": "approved_ptbr_b2b_signal"}


def deduplicate_records(records: Sequence[Dict[str, Any]], *, cosine_threshold: float = 0.92) -> Tuple[List[Dict[str, Any]], int]:
    """Remove duplicatas exatas e near-duplicates TF-IDF (>= threshold) preservando maior engajamento."""
    ranked = sorted(records, key=lambda r: int(r.get("engagement") or 0), reverse=True)
    seen_exact: set[Tuple[str, str]] = set()
    stage1: List[Dict[str, Any]] = []
    removed = 0
    for rec in ranked:
        plat = str(rec.get("platform") or "").lower()
        key = (plat, _norm_ascii(str(rec.get("text") or ""))[:220])
        if key in seen_exact:
            removed += 1
            continue
        seen_exact.add(key)
        stage1.append(rec)

    by_plat: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for rec in stage1:
        by_plat[str(rec.get("platform") or "").lower()].append(rec)

    kept_all: List[Dict[str, Any]] = []
    for _plat, group in by_plat.items():
        if len(group) < 2:
            kept_all.extend(group)
            continue
        try:
            mat = TfidfVectorizer(max_features=2000, ngram_range=(1, 2)).fit_transform([_norm_ascii(str(r.get("text") or "")) for r in group])
        except ValueError:
            kept_all.extend(group)
            continue
        suppressed: set[int] = set()
        n = len(group)
        for i in range(0, n, 400):
            sims = (mat[i : i + 400] @ mat.T).toarray()
            for offset in range(sims.shape[0]):
                idx = i + offset
                if idx in suppressed:
                    continue
                kept_all.append(group[idx])
                for j in range(idx + 1, n):
                    if j not in suppressed and float(sims[offset, j]) >= cosine_threshold:
                        suppressed.add(j)
                        removed += 1
    return kept_all, removed


def _round_robin_google_play(gp_rows: List[Dict[str, Any]], cap: int) -> List[Dict[str, Any]]:
    if cap <= 0 or not gp_rows:
        return []
    by_app: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for r in gp_rows:
        aid = extract_app_id_from_url(str(r.get("source_url") or "")) or "unknown"
        by_app[aid].append(r)
    for aid in by_app:
        # Intercala objeção/dor/critério com maior engajamento por app
        by_app[aid].sort(key=lambda x: (0 if x.get("evidence_type") == "objecao" else (1 if x.get("evidence_type") == "dor" else 2), -int(x.get("engagement") or 0)))
    selected: List[Dict[str, Any]] = []
    app_keys = sorted(by_app.keys())
    idx = 0
    while len(selected) < cap and any(by_app[k] for k in app_keys):
        k = app_keys[idx % len(app_keys)]
        if by_app[k]:
            selected.append(by_app[k].pop(0))
        idx += 1
    return selected


def audit_and_stratify_silver_corpus(
    parquet_path: str | Path,
    *,
    strict_commercial: bool = True,
    target_sample_size: int = 160,
    max_platform_share: float = 0.50,
    adjacent_sample_size: int = 24,
) -> Dict[str, Any]:
    """Audita 100% de um Parquet Silver e devolve amostra B2B saneada com dominância <= max_platform_share."""
    p_str = str(parquet_path).replace("\\", "/")
    con = duckdb.connect(":memory:")
    try:
        cols = [d[0] for d in con.execute(f"DESCRIBE SELECT * FROM read_parquet('{p_str}')").fetchall()]
        raw_rows = [dict(zip(cols, r)) for r in con.execute(f"SELECT * FROM read_parquet('{p_str}')").fetchall()]
    finally:
        con.close()

    tier_counts: Counter[str] = Counter()
    cat_counts: Counter[str] = Counter()
    plat_raw_counts: Counter[str] = Counter()
    quarantined_by_plat: Counter[str] = Counter()
    excluded_by_plat: Counter[str] = Counter()
    adjacent_by_plat: Counter[str] = Counter()
    eligible_core_by_plat: Counter[str] = Counter()
    exclusion_reasons: Counter[str] = Counter()
    core_pool: List[Dict[str, Any]] = []
    adj_pool: List[Dict[str, Any]] = []
    annotated: List[Dict[str, Any]] = []

    for row in raw_rows:
        plat = str(row.get("platform") or "").lower()
        plat_raw_counts[plat] += 1
        audit = classify_corpus_record(row, strict_commercial=strict_commercial)
        enriched = {**row, **audit}
        annotated.append(enriched)
        tier_counts[audit["relevance_tier"]] += 1
        if audit.get("b2b_category"):
            cat_counts[str(audit["b2b_category"])] += 1
        if audit["relevance_tier"] == "quarantine":
            quarantined_by_plat[plat] += 1
        elif audit["relevance_tier"] == "excluded":
            excluded_by_plat[plat] += 1
            exclusion_reasons[str(audit.get("audit_reason") or "excluded")] += 1
        elif audit["relevance_tier"] == "core_b2b" and audit["eligible_for_primary"]:
            eligible_core_by_plat[plat] += 1
            core_pool.append(enriched)
        elif audit["relevance_tier"] == "adjacent_benchmark":
            adjacent_by_plat[plat] += 1
            adj_pool.append(enriched)

    core_dedup, core_removed = deduplicate_records(core_pool)
    adj_dedup, adj_removed = deduplicate_records(adj_pool)

    non_gp = [r for r in core_dedup if str(r.get("platform") or "").lower() != "google_play"]
    gp_core = [r for r in core_dedup if str(r.get("platform") or "").lower() == "google_play"]
    non_gp_by_plat: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for r in non_gp:
        non_gp_by_plat[str(r.get("platform") or "").lower()].append(r)

    non_gp_budget = max(1, target_sample_size // 2) if gp_core else target_sample_size
    non_gp_sel: List[Dict[str, Any]] = []
    for plat in ("reclame_aqui", "google_business", "amazon", "ibge", "sebrae", "openalex", "youtube"):
        bucket = sorted(non_gp_by_plat.get(plat, []), key=lambda x: -int(x.get("engagement") or 0))
        take = bucket[: max(0, non_gp_budget - len(non_gp_sel))]
        non_gp_sel.extend(take)

    gp_cap = min(max(0, target_sample_size - len(non_gp_sel)), int(math.floor(len(non_gp_sel) * (max_platform_share / max(1e-6, 1.0 - max_platform_share))))) if non_gp_sel else 0
    gp_sel = _round_robin_google_play(gp_core, gp_cap)
    selected = non_gp_sel + gp_sel

    # Garante teto <= max_platform_share mesmo se alguma fonte não-Play dominar um corpus pequeno
    while len(selected) >= 4:
        counts = Counter(str(r.get("platform") or "").lower() for r in selected)
        if len(counts) < 2:
            break
        top_plat, top_cnt = counts.most_common(1)[0]
        if (top_cnt / len(selected)) <= max_platform_share + 1e-9:
            break
        drop_idx = next(i for i in range(len(selected) - 1, -1, -1) if str(selected[i].get("platform") or "").lower() == top_plat)
        selected.pop(drop_idx)

    sel_counts = Counter(str(r.get("platform") or "").lower() for r in selected)
    max_share = round(max(sel_counts.values()) / len(selected), 4) if selected else 0.0
    adj_sample = _round_robin_google_play(adj_dedup, adjacent_sample_size)
    manifest = {
        "total_raw_records": len(raw_rows),
        "strict_commercial": strict_commercial,
        "by_platform_raw": dict(plat_raw_counts),
        "by_relevance_tier": dict(tier_counts),
        "by_b2b_category": dict(cat_counts),
        "quarantined_by_platform": dict(quarantined_by_plat),
        "excluded_by_platform": dict(excluded_by_plat),
        "adjacent_by_platform": dict(adjacent_by_plat),
        "eligible_core_by_platform": dict(eligible_core_by_plat),
        "exclusion_reasons_counts": dict(exclusion_reasons.most_common(12)),
        "core_b2b_before_dedup": len(core_pool),
        "core_b2b_after_dedup": len(core_dedup),
        "adjacent_after_dedup": len(adj_dedup),
        "duplicates_removed": core_removed + adj_removed,
        "selected_sample_count": len(selected),
        "selected_by_platform": dict(sel_counts),
        "selected_max_platform_share": max_share,
        "max_platform_share_limit": max_platform_share,
        "excluded_in_selected_sample": sum(1 for r in selected if r.get("relevance_tier") == "excluded"),
        "quarantined_in_selected_sample": sum(1 for r in selected if r.get("relevance_tier") == "quarantine"),
        "adjacent_sample_count": len(adj_sample),
    }
    return {"manifest": manifest, "eligible_sample": selected, "adjacent_benchmark_sample": adj_sample, "annotated_records": annotated}
