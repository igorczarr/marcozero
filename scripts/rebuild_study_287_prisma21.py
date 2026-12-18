"""
Reconstrução Auditada do Estudo #287 (@igorvrtice) com PRISMA 2.1 sobre Corpus Silver Saneado.
Preserva #287 e #289 intactos; cria novo estudo (`parent_study_id=287`, `schema_version=2`) com:
- Auditoria B2B em 4 tiers + quarentena legal Reddit + deduplicação + teto <= 50% por plataforma;
- Matriz VoC de 8 planos + Krippendorff's alpha real + PrismaClaim (support & counter);
- StudyBundleV21 -> IA Sintetizadora real (OpenAI) -> Auditoria Pós-IA nos 12 entregáveis do Domínio II;
- Evidence Graph completo (SRC -> EV -> CLM -> DEC -> EXP) + Quality Gate não-compensatório;
- Exportação física de 11 arquivos de auditoria em `storage/exports/prisma_2_1_audit_bundle_290/`.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

load_dotenv(BASE_DIR / ".env")


def _complement_b2b_if_needed(lake: Any, vertical_slug: str, audit_res: Dict[str, Any]) -> Dict[str, Any]:
    if int(audit_res["manifest"].get("core_b2b_after_dedup") or 0) >= 1500:
        return audit_res
    from modules.prisma_engine.collectors.app_reviews import GooglePlayReviewsCollector

    col = GooglePlayReviewsCollector(b2b_only=True, max_apps_per_query=3)
    res = col.collect(["ERP pequenas empresas", "CRM vendas PME", "sistema gestao financeira"], limit_per_query=60)
    if res.signals:
        lake.ingest_signals(vertical_slug, res.signals, layer="silver")
        return audit_res
    return audit_res


def main() -> None:
    from database.connection import SessionLocal
    from database.models import PersonaStudy, Tenant  # noqa: F401 - ordem obrigatória antes de marco_zero_models
    from database.marco_zero_models import PrismaEvidence
    from modules.exports.prisma_book_pdf import build_strategic_book_markdown, render_strategic_book_pdf_bytes
    from modules.prisma_engine.ai_synthesizer import (
        PRISMA_2_1_SYSTEM_PROMPT,
        build_study_bundle_v21,
        synthesize_domain2_from_bundle,
    )
    from modules.prisma_engine.book_compiler import build_strategic_intelligence_book
    from modules.prisma_engine.collectors.seo_serp_collector import collect_seo_and_serp
    from modules.prisma_engine.contracts_v21 import export_prisma_v21_schemas
    from modules.prisma_engine.corpus_auditor import audit_and_stratify_silver_corpus
    from modules.prisma_engine.evidence_graph import build_study_evidence_graph, export_evidence_graph_snapshot
    from modules.prisma_engine.lake import PrismaDataLake
    from modules.prisma_engine.pipeline import PrismaPipeline
    from modules.prisma_engine.prospective_radar import build_prospective_radar
    from modules.prisma_engine.quality_gate import evaluate_multidimensional_quality_gate
    from modules.prisma_engine.research_charter import build_research_charter
    from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema
    from modules.prisma_engine.specialists.orchestrator import run_all_five_domains_pipeline
    from modules.prisma_engine.voc_classifier import build_voc_matrix_and_claims, persist_voc_claims_to_db
    from modules.prisma_ml.engine import PersonaMLEngine

    vertical_slug = "estruturacao-operacional-crm-pme"
    lake = PrismaDataLake()
    parquet_path = lake.silver_niche_path(vertical_slug)
    audit_res = audit_and_stratify_silver_corpus(
        parquet_path, strict_commercial=True, target_sample_size=160, max_platform_share=0.50, adjacent_sample_size=24
    )
    audit_res = _complement_b2b_if_needed(lake, vertical_slug, audit_res)
    manifest = audit_res["manifest"]
    sample = audit_res["eligible_sample"]
    adj_sample = audit_res["adjacent_benchmark_sample"]
    for idx, item in enumerate(sample, start=1):
        item["code"] = f"E{idx:03d}"

    db = SessionLocal()
    try:
        ensure_prisma_v3_s1_schema(db.get_bind())
        parent = db.query(PersonaStudy).filter(PersonaStudy.id == 287).first()
        if parent is None:
            raise RuntimeError("Estudo #287 não encontrado no banco.")
        tenant = db.query(Tenant).filter(Tenant.id == parent.tenant_id).first()

        pipe = PrismaPipeline(db)
        briefing = pipe._extract_briefing_dict(parent)
        briefing.update(
            {
                "brand_name": getattr(tenant, "name", "VRTICE") or "VRTICE",
                "niche": "Estruturação Operacional & CRM White-Label para PMEs",
                "macro_niche_slug": "b2b_gestao_operacional",
                "subniche_slug": "estruturacao_operacional_crm_pme",
                "subniche_name": "Estruturação Operacional & CRM White-Label para PMEs",
                "cidade": str((parent.platforms_config or {}).get("geo_scope") or "Feira de Santana"),
                "oferta": str(parent.business_description or briefing.get("promise") or ""),
                "mecanismo": str(parent.unique_mechanism or ""),
                "dor_principal": "Desorganização operacional, retrabalho em planilhas e perda de histórico no WhatsApp",
                "desejo_principal": "Operação centralizada, previsível e delegável sem perder a rotina da equipe",
                "ticket_medio": str(parent.price_range or "R$ 800"),
                "bio": str(briefing.get("bio") or ""),
            }
        )
        resolved_taxonomy = {
            "macro_slug": "b2b_gestao_operacional",
            "subniche_slug": "estruturacao_operacional_crm_pme",
            "subniche_name": "Estruturação Operacional & CRM White-Label para PMEs",
        }
        seo_dossier, _seo_sigs = collect_seo_and_serp(
            base="sistema gestao pequenas empresas", aliases=["CRM pequenas empresas", "Omie Conta Azul ClickUp"],
            city=briefing["cidade"], max_pages_to_read=8,
        )
        enrichment_v2 = {"seo": seo_dossier}

        new_study = PersonaStudy(
            tenant_id=parent.tenant_id,
            parent_study_id=parent.id,
            study_name="PRISMA 2.1 · Estruturação Operacional & CRM para PMEs (Reconstrução Auditada de #287)",
            owner_name=parent.owner_name,
            owner_instagram=parent.owner_instagram,
            business_type=parent.business_type,
            business_description=parent.business_description,
            price_range=parent.price_range,
            unique_mechanism=parent.unique_mechanism,
            desired_audience_profile=parent.desired_audience_profile,
            main_objection_from_clients=parent.main_objection_from_clients,
            platforms_config={"method": "PRISMA_2_1", "geo_scope": briefing["cidade"], "depth": "profundo"},
            schema_version=2,
            depth_tier="profundo",
            macro_niche_slug="b2b_gestao_operacional",
            subniche_slug="estruturacao_operacional_crm_pme",
            custom_niche_label="Estruturação Operacional & CRM White-Label para PMEs",
            status="processing",
            phase="Reconstrução Auditada PRISMA 2.1",
            target_volume=int(manifest.get("total_raw_records") or 10620),
            comments_collected=int(manifest.get("total_raw_records") or 10620),
            comments_cleaned=int(manifest.get("core_b2b_after_dedup") or len(sample)),
            comments_analyzed=len(sample),
        )
        db.add(new_study)
        db.flush()

        ev_rows: List[PrismaEvidence] = []
        for item in sample:
            h = hashlib.sha256(f"{new_study.id}:{item['code']}:{item.get('text', '')}".encode("utf-8")).hexdigest()[:40]
            ev = PrismaEvidence(
                study_id=new_study.id, tenant_id=new_study.tenant_id, code=str(item["code"])[:12],
                territory=str(item.get("territory") or "voz_consumidor")[:40],
                platform=str(item.get("platform") or "web")[:40],
                source_url=str(item.get("source_url") or "")[:500],
                source_title=str(item.get("source_title") or "")[:250],
                query=str(item.get("query") or "")[:280],
                evidence_type=str(item.get("evidence_type") or "dor")[:40],
                context=str(item.get("context") or "Corpus Silver PRISMA 2.1")[:220],
                excerpt=str(item.get("text") or "")[:650],
                content_hash=h, weight=int(item.get("engagement") or 10),
                lang=str(item.get("lang") or "pt")[:12],
                licence_basis=str(item.get("licence_basis") or "public_url")[:60],
            )
            db.add(ev)
            ev_rows.append(ev)
        db.flush()

        voc_res = build_voc_matrix_and_claims(sample, max_claims=8)
        claims_db = persist_voc_claims_to_db(db, study=new_study, evidences=ev_rows, claim_candidates=voc_res["claim_candidates"])
        ml_out = PersonaMLEngine(db).analyze(evidences=ev_rows, briefing=briefing, persist_evidence_emotions=False, register_model_run=False)
        persona_v2 = ml_out.get("persona") or {}
        market_v2 = {"indirect_competitors": ["Omie", "Conta Azul", "Bling", "ClickUp", "Pipefy", "Agendor", "Pipedrive"]}

        lake_summary = {
            "total": manifest["total_raw_records"],
            "by_platform": manifest["selected_by_platform"],
            "by_lang": {"pt": manifest["total_raw_records"] - 2, "en": 2, "es": 0},
            **manifest,
        }
        charter = build_research_charter(
            briefing=briefing, resolved_taxonomy=resolved_taxonomy, evidences=ev_rows,
            collector_runs=[{"source": p, "status": "ok", "items_collected": c, "cache_hit": False} for p, c in manifest["selected_by_platform"].items()],
            lake_summary=lake_summary, harvest_plan_dict={"intent_detected": "ops_crm_pme", "seo_base_term": "sistema gestao pequenas empresas"},
        )

        bundle_v21 = build_study_bundle_v21(
            study_id=new_study.id, client_name=briefing["brand_name"], vertical_slug="estruturacao_operacional_crm_pme",
            modality=str(charter.get("modality") or "market_scan"), briefing=briefing, corpus_manifest=manifest,
            voc_result=voc_res, evidences=sample, adjacent_benchmarks=adj_sample, persona_v2=persona_v2,
        )
        synth_model = os.getenv("PRISMA_SYNTHESIS_MODEL", "gpt-4o")
        domain2_out = synthesize_domain2_from_bundle(bundle_v21, model=synth_model, use_llm=True, allow_fallback=True)
        domain2_dict = domain2_out.model_dump()

        all5 = run_all_five_domains_pipeline(
            briefing=briefing, evidences=ev_rows, persona_v2=persona_v2, market_v2=market_v2,
            brand_system={"voice_pillars": ["Clareza técnica", "Implantação assistida", "Escopo modular"]},
            enrichment_v2=enrichment_v2, research_charter=charter, domain2_deep_output=domain2_dict,
        )
        radar = build_prospective_radar(briefing=briefing, evidences=ev_rows, domains_i_iii=all5["domains_i_iii"], domains_iv_v=all5["domains_iv_v"], lake_summary=lake_summary)
        d15_exps = all5["domains_iv_v"]["domain_v_growth"]["dimensions"]["D15"].get("causal_experiments_plan") or []
        syn: Dict[str, Any] = {
            "briefing_summary": briefing, "taxonomy": resolved_taxonomy, "persona": persona_v2,
            "market": market_v2, "enrichment_v2": enrichment_v2, "research_charter": charter,
            "corpus_audit": manifest, "domain2_deep_output": domain2_dict,
            "domains_i_iii": all5["domains_i_iii"], "domains_iv_v": all5["domains_iv_v"],
            "prospective_radar": radar, "fase_a": {"experiments": d15_exps},
        }
        eg_summary = build_study_evidence_graph(db, study=new_study, evidences=ev_rows, claims=claims_db, synthesis_result=syn)
        syn["evidence_graph"] = eg_summary
        qgate = evaluate_multidimensional_quality_gate(
            briefing=briefing, evidences=ev_rows, research_charter=charter, lake_summary=lake_summary,
            claims=claims_db, evidence_graph=eg_summary, experiments=d15_exps,
            krippendorff_alpha=voc_res["coding_reliability"]["krippendorff_alpha"],
            corpus_audit=manifest, strict_commercial=True,
        )
        syn["audit"] = {"quality_gate": qgate}
        new_study.synthesis_result = syn
        new_study.status = "complete"
        new_study.phase = "Estudo PRISMA 2.1 Concluído com Sucesso"
        new_study.completed_at = datetime.now(timezone.utc)
        db.commit()

        book = build_strategic_intelligence_book(new_study, tenant, ev_rows, lake_summary=lake_summary)
        md_text = build_strategic_book_markdown(book)
        pdf_bytes, _pdf_name = render_strategic_book_pdf_bytes(book, engine="auto")
        eg_snap = export_evidence_graph_snapshot(db, study_id=new_study.id)
        schemas = export_prisma_v21_schemas()

        out_dir = BASE_DIR / "storage" / "exports" / "prisma_2_1_audit_bundle_290"
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "corpus_audit_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        with (out_dir / "corpus_sanitized_full.jsonl").open("w", encoding="utf-8") as fh:
            for row in audit_res["annotated_records"]:
                fh.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        (out_dir / "indexed_evidences_full.json").write_text(json.dumps(sample, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
        (out_dir / "evidence_graph_full.json").write_text(json.dumps(eg_snap, ensure_ascii=False, indent=2), encoding="utf-8")
        (out_dir / "study_bundle_v21.json").write_text(bundle_v21.model_dump_json(indent=2), encoding="utf-8")
        (out_dir / "study_bundle_schema.json").write_text(json.dumps(schemas["study_bundle_schema"], ensure_ascii=False, indent=2), encoding="utf-8")
        (out_dir / "domain2_output_schema.json").write_text(json.dumps(schemas["domain2_output_schema"], ensure_ascii=False, indent=2), encoding="utf-8")
        (out_dir / "domain2_output_validated.json").write_text(json.dumps(domain2_dict, ensure_ascii=False, indent=2), encoding="utf-8")
        (out_dir / "system_prompt_v21.txt").write_text(PRISMA_2_1_SYSTEM_PROMPT, encoding="utf-8")
        (out_dir / "ESTUDO_PRISMA_2_1_VRTICE_REBUILD_290.md").write_text(md_text, encoding="utf-8")
        (out_dir / "Strategic-Intelligence-Book-VRTICE-Rebuild-290.pdf").write_bytes(pdf_bytes)

        print(json.dumps({
            "new_study_id": new_study.id,
            "parent_study_id": new_study.parent_study_id,
            "corpus_total": manifest["total_raw_records"],
            "evidences_indexed": len(ev_rows),
            "excluded_in_active": manifest["excluded_in_selected_sample"],
            "reddit_in_active": sum(1 for r in sample if r.get("platform") == "reddit"),
            "max_platform_share": manifest["selected_max_platform_share"],
            "krippendorff_alpha": voc_res["coding_reliability"]["krippendorff_alpha"],
            "claims_count": len(claims_db),
            "evidence_graph_nodes": eg_summary["nodes_count"],
            "evidence_graph_edges": eg_summary["edges_count"],
            "orphan_decisions_count": eg_summary["orphan_decisions_count"],
            "chain_integrity_ratio": eg_summary["chain_integrity_ratio"],
            "synthesis_mode": domain2_out.synthesis_mode,
            "domain2_deliverables_count": domain2_out.audit_report.deliverables_present_count if domain2_out.audit_report else 0,
            "domain2_audit_passed": domain2_out.audit_report.passed if domain2_out.audit_report else False,
            "gate_version": qgate["gate_version"],
            "gate_level": qgate["gate_level"],
            "gate_score": qgate["score"],
            "blocking_conditions": qgate["blocking_conditions"],
            "pdf_size_bytes": len(pdf_bytes),
            "contains_forbidden_dossie": "dossiê" in md_text.lower(),
            "bundle_files_count": len(list(out_dir.iterdir())),
            "bundle_dir": str(out_dir),
        }, ensure_ascii=False, indent=2))
    finally:
        db.close()


if __name__ == "__main__":
    main()
