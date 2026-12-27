"""
MARCO ZERO — Máquina Editorial Pública "Marco Zero Research" (`/api/public/research` — P2.2).

Publica estudos abertos e indexáveis (SEO + distribuição orgânica) sobre o que o consumidor
brasileiro está exigindo em cada segmento, combinando a base canônica de subnichos com
benchmarks agregados protegidos por k-anonimato LGPD.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.dependencies import get_db
from modules.scale.niche_benchmarks import compute_niche_benchmarks

router = APIRouter(prefix="/api/public/research", tags=["Marco Zero Research (Estudos Públicos)"])

FEATURED_RESEARCH_SEGMENTS: List[Dict[str, str]] = [
    {
        "slug": "odontologia-estetica",
        "title": "Odontologia Estética & Clínicas Particulares",
        "headline": "O que pacientes particulares estão exigindo antes de agendar estética dental no Brasil",
        "category": "Saúde & Clínicas",
    },
    {
        "slug": "advocacia-empresarial",
        "title": "Advocacia & Consultoria Jurídica",
        "headline": "Como escritórios estão saindo do juridiquês genérico dentro das regras da OAB",
        "category": "Serviços Jurídicos",
    },
    {
        "slug": "contabilidade-consultiva",
        "title": "Contabilidade & Consultoria Tributária",
        "headline": "Por que empresários trocam de contador e quais objeções travam contratos consultivos",
        "category": "Finanças & B2B",
    },
    {
        "slug": "agencia-marketing",
        "title": "Agências de Marketing & Estrategistas",
        "headline": "Como agências boutique estão deixando de vender posts para vender inteligência de mercado",
        "category": "Agências & Consultoria",
    },
    {
        "slug": "psicologia-clinica",
        "title": "Psicologia Clínica & Terapia",
        "headline": "Comunicação ética (CRP) que constrói confiança real sem promessas rasas",
        "category": "Saúde Mental",
    },
    {
        "slug": "estetica-avancada",
        "title": "Estética Avançada & Harmonização",
        "headline": "A virada pela naturalidade: as objeções que mais derrubam agendamentos",
        "category": "Beleza & Estética",
    },
]


@router.get("/segments")
def list_public_research_segments():
    """Retorna o catálogo de estudos abertos publicados pelo Marco Zero Research."""
    return {
        "publisher": "Marco Zero Research",
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "segments": FEATURED_RESEARCH_SEGMENTS,
    }


@router.get("/segments/{slug}")
def get_public_research_report(slug: str, db: Session = Depends(get_db)):
    """Compila o estudo aberto de um segmento brasileiro com proteção estrita LGPD."""
    clean_slug = (slug or "").strip().lower()
    meta = next((s for s in FEATURED_RESEARCH_SEGMENTS if s["slug"] == clean_slug), None)
    if not meta:
        # Aceita também qualquer slug legível da taxonomia canônica
        label = clean_slug.replace("-", " ").title()
        if len(label) < 3:
            raise HTTPException(status_code=404, detail="Segmento de pesquisa não encontrado.")
        meta = {
            "slug": clean_slug,
            "title": label,
            "headline": f"O que o consumidor brasileiro está exigindo em {label}",
            "category": "Mercado Brasileiro",
        }

    pre_study: Dict[str, Any] = {}
    try:
        from modules.prisma_engine.flags import is_prisma_enabled
        if is_prisma_enabled():
            from modules.prisma_engine.subniche_memory import load_subniche_pre_study

            loaded = load_subniche_pre_study(db, subniche_slug=clean_slug)
            if isinstance(loaded, dict):
                pre_study = loaded
    except Exception:
        pre_study = {}

    benchmark = compute_niche_benchmarks(db, target_niche=meta["title"])

    saturated = pre_study.get("saturated_promises") or pre_study.get("promessas_saturadas") or [
        "Promessas genéricas de 'atendimento humanizado e de excelência' sem prova concreta",
        "Conteúdo técnico copiado de IA que soa idêntico ao de todos os concorrentes",
        "Disputa silenciosa por preço baixo em vez de clareza de método",
    ]
    ceps = pre_study.get("category_entry_points") or pre_study.get("ceps") or [
        "Medo de investir e não perceber resultado concreto no prazo esperado",
        "Dificuldade em comparar especialistas sérios com opções improvisadas",
        "Insegurança sobre como funciona o diagnóstico inicial e os custos reais",
    ]
    normalized_ceps = [
        (c.get("situation") or c.get("label") or str(c)) if isinstance(c, dict) else str(c)
        for c in ceps[:5]
    ]

    return {
        "slug": meta["slug"],
        "category": meta["category"],
        "title": meta["title"],
        "headline": meta["headline"],
        "published_date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "findings": {
            "top_buyer_objections": normalized_ceps,
            "saturated_positions": [str(x) for x in saturated[:4]],
            "differentiation_angles": [
                f"Educar o cliente em {meta['title']} sobre os critérios objetivos de escolha antes da proposta.",
                "Demonstrar o processo em etapas claras, reduzindo ansiedade antes do contato no WhatsApp.",
                "Responder objeções literais com linguagem simples, ética e verificável.",
            ],
        },
        "lgpd_benchmark": {
            "k_anonymity_met": benchmark.get("k_anonymity_met", False),
            "k_anonymity_threshold": benchmark.get("k_anonymity_threshold", 10),
            "commercial_conversion": benchmark.get("commercial_conversion_benchmark"),
            "transparency_note": benchmark.get("transparency_note"),
        },
        "cta": {
            "label": f"Gerar um Raio-X gratuito para o meu negócio em {meta['title']}",
            "href": "/raio-x",
        },
    }
