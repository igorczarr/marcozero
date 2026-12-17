"""
MARCO ZERO — Ingestão Estruturada de Pesquisa Primária (Classe A) & Dados Internos (Classe B)
+ Gerador de Instrumentos de Campo (`primary_ingestion.py`).

Permite elevar honestamente um estudo de `market_scan` (somente Classes C/D) para
`full_intelligence` ou `validated_intelligence`, recalculando automaticamente o
`Research Charter`, `Evidence Graph` e `Quality Gate G0-G3` sem simular humanos.
"""
from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence

from sqlalchemy.orm import Session

from database.marco_zero_models import PrismaClaim, PrismaEvidence
from database.models import PersonaStudy
from modules.prisma_engine.collectors.base import (
    RawSignal,
    hash_author,
    infer_evidence_type,
    sanitize_public_text,
)
from modules.prisma_engine.evidence_graph import build_study_evidence_graph
from modules.prisma_engine.lake import PrismaDataLake
from modules.prisma_engine.quality_gate import evaluate_multidimensional_quality_gate
from modules.prisma_engine.research_charter import build_research_charter

_CLASS_A_PLATFORMS = {"interview", "focus_group", "survey", "maxdiff", "conjoint", "primary_field"}
_CLASS_B_PLATFORMS = {"crm", "sales_tx", "support_ticket", "analytics_internal", "internal_data"}


def _next_evidence_index(existing_evs: Sequence[PrismaEvidence]) -> int:
    max_idx = 0
    for ev in existing_evs:
        m = re.match(r"^E(\d+)$", str(ev.code or "").strip().upper())
        if m:
            max_idx = max(max_idx, int(m.group(1)))
    return max_idx + 1


def ingest_structured_evidence(
    db: Session,
    *,
    study: PersonaStudy,
    items: Sequence[Dict[str, Any]],
    source_class: str = "A_primary",
    has_quant_experiment: bool = False,
    lake: Optional[PrismaDataLake] = None,
) -> Dict[str, Any]:
    """Ingere relatos primários (Classe A) ou dados internos (Classe B) e recalcula Charter/Graph/Gate."""
    norm_cls = "B_internal" if source_class == "B_internal" else "A_primary"
    default_plat = "crm" if norm_cls == "B_internal" else "interview"
    default_basis = "internal_crm_lgpd_anonymized" if norm_cls == "B_internal" else "primary_field_consent_anonymized"

    existing_evs = (
        db.query(PrismaEvidence)
        .filter(PrismaEvidence.study_id == study.id)
        .order_by(PrismaEvidence.id.asc())
        .all()
    )
    seen_hashes = {ev.content_hash for ev in existing_evs if ev.content_hash}
    next_idx = _next_evidence_index(existing_evs)

    added_evs: List[PrismaEvidence] = []
    new_signals: List[RawSignal] = []

    for it in items or []:
        raw_txt = str(it.get("excerpt") or it.get("text") or "").strip()
        clean_txt = sanitize_public_text(raw_txt)
        if len(clean_txt) < 12:
            continue

        plat = str(it.get("platform") or default_plat).strip().lower()
        if norm_cls == "A_primary" and plat not in _CLASS_A_PLATFORMS:
            plat = "interview"
        elif norm_cls == "B_internal" and plat not in _CLASS_B_PLATFORMS:
            plat = "crm"

        c_hash = hashlib.sha1(f"{plat}:{clean_txt[:180].lower()}".encode("utf-8")).hexdigest()
        if c_hash in seen_hashes:
            continue
        seen_hashes.add(c_hash)

        code_str = f"E{next_idx:03d}"
        next_idx += 1

        ev_type = str(it.get("evidence_type") or infer_evidence_type(clean_txt, default="dor"))
        src_title = str(it.get("source_title") or f"{plat.upper()} · Campo {code_str}")[:200]
        src_url = str(it.get("source_url") or f"internal://{plat}/{study.id}/{code_str}")[:500]
        pub_at = str(it.get("published_at") or datetime.now(timezone.utc).strftime("%Y-%m-%d"))[:30]
        context = sanitize_public_text(str(it.get("context") or f"Coleta estruturada {norm_cls}"))[:300]
        weight = int(it.get("weight") or (65 if norm_cls == "A_primary" else 55))

        ev = PrismaEvidence(
            study_id=study.id,
            tenant_id=study.tenant_id,
            code=code_str,
            territory=str(it.get("territory") or "voz_consumidor")[:50],
            platform=plat[:50],
            source_url=src_url,
            source_title=src_title,
            query=str(it.get("query") or study.study_name or "campo_primario")[:200],
            published_at=pub_at,
            evidence_type=ev_type[:40],
            context=context,
            excerpt=clean_txt[:300],
            classification={
                "evidence_class": norm_cls,
                "epistemic_level": "E1_observed",
                "ingested_manually": True,
            },
            interpretation=str(it.get("interpretation") or f"Evidência direta ({norm_cls}) incorporada ao Research Charter."),
            confidence="alta",
            strategic_use=str(it.get("strategic_use") or "validação decisória e oferta"),
            content_hash=c_hash,
            weight=weight,
            lang=str(it.get("lang") or "pt")[:12],
            licence_basis=default_basis,
            lake_ref=study.lake_path,
        )
        db.add(ev)
        added_evs.append(ev)

        new_signals.append(
            RawSignal(
                platform=plat,
                territory=ev.territory,
                source_url=src_url,
                source_title=src_title,
                query=ev.query,
                text=clean_txt,
                author_hash=hash_author(it.get("participant_id")),
                lang=ev.lang or "pt",
                published_at=pub_at,
                engagement=weight,
                evidence_type=ev_type,
                context=context,
                content_hash=c_hash,
                licence_basis=default_basis,
                signal_class="buyer_review",
                evidence_class=norm_cls,
                epistemic_level="E1_observed",
            )
        )

    db.flush()
    all_evs = existing_evs + added_evs

    # Atualiza Data Lake Silver se lake ativo
    target_lake = lake or PrismaDataLake()
    if new_signals:
        silver_signals, lake_summary = target_lake.write_study_medallion(
            tenant_id=study.tenant_id,
            study_id=study.id,
            niche_name=str(study.subniche_slug or study.study_name or "geral"),
            raw_signals=[
                RawSignal(
                    platform=e.platform or "web",
                    territory=e.territory or "voz_consumidor",
                    source_url=e.source_url or "",
                    source_title=e.source_title or "",
                    query=e.query or "",
                    text=e.excerpt or "",
                    lang=e.lang or "pt",
                    published_at=e.published_at,
                    engagement=int(e.weight or 25),
                    evidence_type=e.evidence_type or "dor",
                    context=e.context or "",
                    content_hash=e.content_hash or "",
                    licence_basis=e.licence_basis or "public_osint_lgpd_anonymized",
                )
                for e in all_evs
            ],
            update_niche_partition=False,
        )
        study.lake_path = lake_summary.get("silver_parquet")
        _ = silver_signals
    else:
        lake_summary = ((study.synthesis_result or {}).get("stats") or {}).get("lake_summary") or {}

    syn = dict(study.synthesis_result or {})
    briefing = syn.get("briefing_summary") or {"study_name": study.study_name, "unique_mechanism": study.unique_mechanism}
    charter = build_research_charter(
        briefing=briefing,
        resolved_taxonomy=syn.get("taxonomy") or {"subniche_slug": study.subniche_slug},
        evidences=all_evs,
        collector_runs=(syn.get("stats") or {}).get("collector_runs") or [],
        lake_summary=lake_summary,
        harvest_plan_dict=(syn.get("enrichment_v2") or {}).get("harvest_plan"),
        has_quant_experiment=has_quant_experiment or any(
            (getattr(e, "platform", "") in {"survey", "maxdiff", "conjoint"}) for e in all_evs
        ),
    )
    claims = db.query(PrismaClaim).filter(PrismaClaim.study_id == study.id).all()
    eg_summary = build_study_evidence_graph(
        db,
        study=study,
        evidences=all_evs,
        claims=claims,
        synthesis_result=syn,
    )
    gate = evaluate_multidimensional_quality_gate(
        briefing=briefing,
        evidences=all_evs,
        research_charter=charter,
        lake_summary=lake_summary,
        claims=claims,
        evidence_graph=eg_summary,
        experiments=(syn.get("fase_a") or {}).get("experiments") or [],
    )

    syn["research_charter"] = charter
    syn["aapor_disclosure"] = charter.get("aapor_disclosure") or {}
    syn["evidence_graph"] = eg_summary
    audit_blk = dict(syn.get("audit") or {})
    audit_blk["quality_gate"] = gate
    audit_blk["updated_at"] = datetime.now(timezone.utc).isoformat()
    syn["audit"] = audit_blk
    stats_blk = dict(syn.get("stats") or {})
    stats_blk["total_evidences"] = len(all_evs)
    syn["stats"] = stats_blk

    study.synthesis_result = syn
    db.commit()

    return {
        "study_id": study.id,
        "added_count": len(added_evs),
        "total_evidences": len(all_evs),
        "source_class": norm_cls,
        "modality": charter.get("modality"),
        "gate_level": gate.get("gate_level"),
        "quality_score": gate.get("score"),
        "evidence_graph": eg_summary,
    }


def generate_field_instruments(
    briefing: Dict[str, Any],
    *,
    harvest_plan: Optional[Dict[str, Any]] = None,
    claims: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Gera roteiro JTBD Switch Interview e desenho de Survey + MaxDiff prontos para campo (Classe A)."""
    b = briefing or {}
    offer = str(b.get("study_name") or "a solução").strip()
    comps = list((harvest_plan or {}).get("competitor_queries") or ["planilhas/WhatsApp", "solução concorrente"])[:4]
    claim_texts = [str(c.get("text") or "").strip() for c in (claims or []) if isinstance(c, dict) and c.get("text")][:6]
    maxdiff_items = claim_texts or [
        "Eliminar retrabalho em planilhas e WhatsApp",
        "Ter visibilidade financeira e prazos em um só lugar",
        "Implantação guiada sem precisar configurar sozinho",
        "Custo mensal previsível compatível com PME",
        "Acompanhamento próximo da equipe durante a adoção",
    ]

    return {
        "protocol": "PRISMA-2.0-ClassA-Field-Instruments",
        "information_power_criteria": {
            "framework": "Malterud et al. (2016)",
            "target_profile": b.get("desired_audience_profile") or "Decisores que tentaram, recusaram ou abandonaram alternativas nos últimos 6 meses",
            "minimum_exploratory_n": "8-12 entrevistas balanceadas entre compradores, recusas e churn",
            "rule": "Encerrar amostra apenas quando novas entrevistas deixarem de revelar forças JTBD ou critérios inéditos.",
        },
        "jtbd_switch_interview_guide": [
            {"stage": "1. Linha do tempo & Gatilho", "question": "Conte o episódio exato em que você percebeu que o controle atual não dava mais conta."},
            {"stage": "2. Força Push (Fricção atual)", "question": "Qual prejuízo concreto (tempo, cliente perdido, dinheiro ou erro da equipe) essa bagunça gerou naquela semana?"},
            {"stage": "3. Alternativas Consideradas", "question": f"O que você avaliou antes de decidir ({', '.join(comps)}) e por que descartou ou parou de usar?"},
            {"stage": "4. Força Anxiety (Medo de adoção)", "question": "O que quase te impediu de contratar/testar uma nova implantação (custo, curva de aprendizado, equipe não usar)?"},
            {"stage": "5. Disposição de Pagamento", "question": f"Para resolver esse gargalo com implantação guiada em '{offer}', qual faixa de investimento faria sentido vs. parecer cara ou barata demais?"},
        ],
        "maxdiff_survey_blueprint": {
            "method": "Best-Worst Scaling (MaxDiff)",
            "design": "Blocos de 4 itens por tela (responder: Qual é o MAIS importante e qual é o MENOS importante na decisão de contratação?)",
            "items_to_prioritize": maxdiff_items[:6],
            "recommended_sample_n": "60-120 respondentes do público-alvo para estabilidade de ranking",
        },
    }
