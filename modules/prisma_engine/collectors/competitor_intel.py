"""
Coletor Ético de Inteligência Competitiva Pública (`competitor_intel.py`).

Separa concorrentes por categoria comparável:
1. ERPs Financeiros/Fiscais PME (`Omie`, `Conta Azul`, `Bling`)
2. Gestão de Projetos/Tarefas - Substituto Parcial (`ClickUp`)
3. CRMs Comerciais PME (`Agendor`, `Pipedrive`)
4. Consultorias de Implantação & Estruturação B2B

Coleta apenas páginas públicas indexadas respeitando `robots.txt` via `PublicFetcher` (sem login/burla).
Campos não observados nos trechos coletados permanecem explicitamente como `E5_unknown`.
"""
from __future__ import annotations

import os
import re
from typing import Any, Callable, Dict, List, Optional, Tuple
from urllib.parse import urlparse

from modules.prisma_engine.collectors.public_fetch import PublicFetcher
from modules.prisma_engine.collectors.seo_serp_collector import _full_serper_query

_COMPETITOR_SPECS: Tuple[Dict[str, str], ...] = (
    {"name": "Omie", "category": "ERP Financeiro/Fiscal PME", "official_domain": "omie.com.br", "query": "site:omie.com.br planos precos implantacao suporte"},
    {"name": "Conta Azul", "category": "ERP Financeiro/Fiscal PME", "official_domain": "contaazul.com", "query": "site:contaazul.com planos precos suporte implantacao"},
    {"name": "Bling", "category": "ERP Financeiro/Fiscal PME", "official_domain": "bling.com.br", "query": "site:bling.com.br planos precos suporte integracoes"},
    {"name": "ClickUp", "category": "Gestão de Projetos/Tarefas (Substituto Parcial)", "official_domain": "clickup.com", "query": "site:clickup.com pricing plans portugues"},
    {"name": "Agendor", "category": "CRM Comercial PME", "official_domain": "agendor.com.br", "query": "site:agendor.com.br planos precos implantacao suporte"},
    {"name": "Pipedrive", "category": "CRM Comercial PME", "official_domain": "pipedrive.com", "query": "site:pipedrive.com precos planos suporte"},
    {"name": "Consultorias de Implantação B2B", "category": "Implantação & Estruturação Operacional (Direto)", "official_domain": "", "query": "consultoria implantacao ERP CRM pequenas empresas Omie Conta Azul"},
)

_NOISY_COMPETITOR_DOMAINS: Tuple[str, ...] = (
    "github.com", "scribd.com", ".gov.br", "operafranquias.com.br", "powerbi.com",
    "linkedin.com", "facebook.com", "instagram.com",
)

_PRICE_RE = re.compile(r"R\$\s?\d[\d.,]*(?:\s*/\s*(?:m[eê]s|usu[aá]rio|ano))?|\$\s?\d[\d.,]*(?:\s*/\s*(?:mo|month|user))?", re.I)


def _domain_of(url: str) -> str:
    try:
        return urlparse(url).netloc.lower().removeprefix("www.")
    except Exception:
        return ""


def _infer_flags(text: str) -> Dict[str, Any]:
    low = text.lower()
    prices = list(dict.fromkeys(m.group(0).strip() for m in _PRICE_RE.finditer(text)))[:4]
    channels = [c for c in ("whatsapp", "chat", "telefone", "ticket", "email", "gerente de conta") if c in low]
    integs = [i for i in ("whatsapp", "erp", "nf-e", "nfe", "pix", "boleto", "mercado livre", "shopify", "api", "zapier", "webhook") if i in low]
    impl = "Implantação/onboarding assistido mencionado" if any(k in low for k in ("implantacao", "implantação", "onboarding", "consultoria", "especialista", "treinamento")) else "Autoatendimento / E5_unknown"
    return {"prices": prices, "support": channels, "integrations": integs, "implementation": impl}


def collect_competitor_public_intel(
    *,
    serper_fn: Optional[Callable[[str, int], Dict[str, Any]]] = None,
    fetcher: Optional[PublicFetcher] = None,
    max_fetch_per_competitor: int = 2,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any]]:
    """Coleta fichas públicas nas 10 dimensões competitivas e devolve evidências `competitor_web`."""
    search_fn = serper_fn or _full_serper_query
    pub = fetcher or PublicFetcher()
    dossiers: List[Dict[str, Any]] = []
    evidences: List[Dict[str, Any]] = []
    telemetry: Dict[str, Any] = {"queries_run": 0, "pages_ok": 0, "pages_blocked": 0, "serper_available": bool(os.getenv("SERPER_API_KEY", "").strip())}

    for spec in _COMPETITOR_SPECS:
        telemetry["queries_run"] += 1
        res = search_fn(spec["query"], 6) or {}
        organic = [
            row for row in list(res.get("organic") or [])
            if not any(nd in str(row.get("link") or "").lower() for nd in _NOISY_COMPETITOR_DOMAINS)
        ]
        official_domain = spec.get("official_domain", "")
        if official_domain:
            official_hits = [row for row in organic if official_domain in str(row.get("link") or "").lower()]
            if official_hits:
                organic = official_hits
            elif not organic and serper_fn is None:
                fb = search_fn(f"{spec['name']} planos precos suporte oficial", 6) or {}
                organic = [
                    row for row in list(fb.get("organic") or [])
                    if not any(nd in str(row.get("link") or "").lower() for nd in _NOISY_COMPETITOR_DOMAINS)
                ]
        snippets: List[str] = []
        urls: List[str] = []
        h1s: List[str] = []
        fetched_count = 0

        for row in organic[:4]:
            link = str(row.get("link") or "").strip()
            snip = str(row.get("snippet") or "").strip()
            title = str(row.get("title") or "").strip()
            if snip:
                snippets.append(f"{title}: {snip}" if title else snip)
            if link:
                urls.append(link)
            if link and fetched_count < max_fetch_per_competitor:
                fr = pub.fetch(link)
                fetched_count += 1
                if fr.status == "ok" and fr.text:
                    telemetry["pages_ok"] += 1
                    snippets.append(fr.text[:600])
                    if fr.h1:
                        h1s.append(fr.h1)
                elif fr.status in ("blocked", "robots_disallowed"):
                    telemetry["pages_blocked"] += 1

        combined = " | ".join(snippets)
        flags = _infer_flags(combined)
        primary_url = urls[0] if urls else ""
        dom = _domain_of(primary_url) or re.sub(r"[^a-z0-9]+", "_", spec["name"].lower()).strip("_")

        if combined:
            evidences.append({
                "platform": "competitor_web",
                "territory": "concorrencia",
                "evidence_type": "criterio",
                "relevance_tier": "core_b2b",
                "source_url": primary_url,
                "source_title": f"{spec['name']} ({spec['category']})",
                "query": spec["query"],
                "text": f"[{spec['name']} · {spec['category']}] {combined[:480]}",
                "lang": "pt",
                "engagement": 100,
                "licence_basis": "public_url",
                "independence_group": f"competitor_web:{dom}",
            })

        dossiers.append({
            "competitor_name": spec["name"],
            "comparable_category": spec["category"],
            "source_urls": urls[:3],
            "publico_segmentos": "PMEs brasileiras" if combined else "E5_unknown",
            "oferta_pacotes": snippets[0][:180] if snippets else "E5_unknown (sem resposta pública na busca)",
            "preco": ", ".join(flags["prices"]) if flags["prices"] else "E5_unknown (preço não observado nas URLs públicas lidas)",
            "implantacao": flags["implementation"] if combined else "E5_unknown",
            "suporte": ", ".join(flags["support"]) if flags["support"] else "E5_unknown (canais de suporte não detalhados no trecho público)",
            "funcionalidades": h1s[0] if h1s else (snippets[0][:140] if snippets else "E5_unknown"),
            "integracoes": ", ".join(flags["integrations"]) if flags["integrations"] else "E5_unknown",
            "posicionamento": h1s[0] if h1s else "E5_unknown",
            "distribuicao": f"Busca orgânica pública ({dom})" if dom else "E5_unknown",
            "provas": "Avaliações/casos públicos aguardando contagem auditada (E5_unknown)",
        })

    return dossiers, evidences, telemetry
