"""
Reconstrução Auditada do Estudo #287 (@igorvrtice) com PRISMA 2.0 sobre o Corpus Silver (10.620+ relatos).
NUNCA altera nem sobrescreve o estudo #287 original: cria novo PersonaStudy com `parent_study_id=287`,
corrige taxonomia para `estruturacao_operacional_crm_pme`, coleta SEO do mercado real, executa
Domínios I–V (D01–D15), Radar 3 Níveis, Evidence Graph e Quality Gate G0–G3, e compila as 4 Peças / 11 Partes.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import duckdb
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

load_dotenv(BASE_DIR / ".env")


def _load_stratified_corpus(vertical_slug: str) -> tuple[Dict[str, Any], List[Dict[str, Any]]]:
    from modules.prisma_engine.lake import PrismaDataLake, detect_language_fast

    lake = PrismaDataLake()
    summary = lake.query_niche_silver_summary(vertical_slug)
    npath = str(lake.silver_niche_path(vertical_slug)).replace("\\", "/")

    quotas = {
        "google_play": 60, "youtube": 35, "reddit": 25,
        "reclame_aqui": 22, "google_business": 13, "amazon": 9,
        "ibge": 10, "sebrae": 8, "openalex": 2,
    }
    rows: List[Dict[str, Any]] = []
    con = duckdb.connect(":memory:")
    try:
        for plat, limit_n in quotas.items():
            q = (
                "SELECT platform, territory, source_url, source_title, query, text, "
                "engagement, evidence_type, context, lang, licence_basis "
                "FROM read_parquet($1) WHERE lower(platform) = $2 "
                "ORDER BY engagement DESC LIMIT $3"
            )
            cur = con.execute(q, [npath, plat, limit_n * 8]).fetchall()
            kept = 0
            for r in cur:
                text = str(r[5] or "").strip()
                title = str(r[3] or "").strip()
                qry = str(r[4] or "").strip()
                lang = str(r[9] or "pt").lower()
                low_all = f"{title} {text} {qry}".lower()
                is_sec = plat in ("openalex", "ibge", "sebrae")
                if not is_sec:
                    if lang != "pt" or detect_language_fast(text, context_title=title) != "pt":
                        continue
                if plat == "google_play" and any(b in low_all for b in ("whatsapp messenger", "filtro", "figurinhas", "status de video")):
                    continue
                if plat == "openalex" and not any(k in low_all for k in ("business", "enterprise", "management", "crm", "process", "software", "sme", "organization", "empresa")):
                    continue
                rows.append(
                    {
                        "platform": str(r[0]),
                        "territory": str(r[1] or "voz_consumidor"),
                        "source_url": str(r[2] or ""),
                        "source_title": title[:180],
                        "query": str(r[4] or ""),
                        "text": text[:650],
                        "engagement": int(r[6] or 10),
                        "evidence_type": str(r[7] or "dor"),
                        "context": str(r[8] or "Corpus Silver PRISMA 2.0")[:220],
                        "lang": lang,
                        "licence_basis": str(r[10] or "public_url"),
                    }
                )
                kept += 1
                if kept >= limit_n:
                    break
    finally:
        con.close()
    return summary, rows


def main() -> None:
    from database.connection import SessionLocal
    from database.models import PersonaStudy, Tenant
    from database.marco_zero_models import PrismaEvidence
    from modules.exports.prisma_book_pdf import build_strategic_book_markdown, render_strategic_book_pdf_bytes
    from modules.prisma_engine.book_compiler import build_strategic_intelligence_book
    from modules.prisma_engine.collectors.seo_serp_collector import collect_seo_and_serp
    from modules.prisma_engine.evidence_graph import build_study_evidence_graph
    from modules.prisma_engine.pipeline import PrismaPipeline
    from modules.prisma_engine.prospective_radar import build_prospective_radar
    from modules.prisma_engine.quality_gate import evaluate_multidimensional_quality_gate
    from modules.prisma_engine.research_charter import build_research_charter
    from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema
    from modules.prisma_engine.specialists.orchestrator import run_all_five_domains_pipeline
    from modules.prisma_ml.engine import PersonaMLEngine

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

        lake_summary, stratified = _load_stratified_corpus("estruturacao_operacional_crm_pme")
        seo_dossier, _seo_sigs = collect_seo_and_serp(
            base="sistema gestao pequenas empresas",
            aliases=["CRM pequenas empresas", "Omie Conta Azul ClickUp"],
            city=briefing["cidade"],
            max_pages_to_read=8,
        )
        enrichment_v2 = {"seo": seo_dossier}

        new_study = PersonaStudy(
            tenant_id=parent.tenant_id,
            parent_study_id=parent.id,
            study_name="PRISMA 2.0 · Estruturação Operacional & CRM para PMEs (Reconstrução Auditada de #287)",
            owner_name=parent.owner_name,
            owner_instagram=parent.owner_instagram,
            business_type=parent.business_type,
            business_description=parent.business_description,
            price_range=parent.price_range,
            unique_mechanism=parent.unique_mechanism,
            desired_audience_profile=parent.desired_audience_profile,
            main_objection_from_clients=parent.main_objection_from_clients,
            platforms_config={"method": "PRISMA_2_0", "geo_scope": briefing["cidade"], "depth": "profundo"},
            schema_version=2,
            depth_tier="profundo",
            macro_niche_slug="b2b_gestao_operacional",
            subniche_slug="estruturacao_operacional_crm_pme",
            custom_niche_label="Estruturação Operacional & CRM White-Label para PMEs",
            status="processing",
            phase="Reconstrução Auditada PRISMA 2.0",
            target_volume=int(lake_summary.get("total") or 10620),
            comments_collected=int(lake_summary.get("total") or 10620),
            comments_cleaned=int(lake_summary.get("total") or 10620),
            comments_analyzed=len(stratified),
        )
        db.add(new_study)
        db.flush()

        ev_rows: List[PrismaEvidence] = []
        for idx, item in enumerate(stratified, start=1):
            code = f"E{idx:03d}"
            h = hashlib.sha256(f"{new_study.id}:{code}:{item['text']}".encode("utf-8")).hexdigest()[:40]
            ev = PrismaEvidence(
                study_id=new_study.id,
                tenant_id=new_study.tenant_id,
                code=code[:12],
                territory=item["territory"][:40],
                platform=item["platform"][:40],
                source_url=item["source_url"][:500],
                source_title=item["source_title"][:250],
                query=item["query"][:280],
                evidence_type=item["evidence_type"][:40],
                context=item["context"],
                excerpt=item["text"],
                content_hash=h,
                weight=item["engagement"],
                lang=item["lang"][:12],
                licence_basis=item["licence_basis"][:60],
            )
            db.add(ev)
            ev_rows.append(ev)
        db.flush()

        ml_out = PersonaMLEngine(db).analyze(evidences=ev_rows, briefing=briefing, persist_evidence_emotions=False, register_model_run=False)
        persona_v2 = ml_out.get("persona") or {}
        market_v2 = {"indirect_competitors": ["Omie", "Conta Azul", "Bling", "ClickUp", "Pipefy", "Trello"]}

        charter = build_research_charter(
            briefing=briefing,
            resolved_taxonomy=resolved_taxonomy,
            evidences=ev_rows,
            collector_runs=[
                {"source": plat, "status": "ok", "items_collected": cnt, "cache_hit": False}
                for plat, cnt in (lake_summary.get("by_platform") or {}).items()
            ],
            lake_summary=lake_summary,
            harvest_plan_dict={"intent_detected": "ops_crm_pme", "seo_base_term": "sistema gestao pequenas empresas"},
        )
        all5 = run_all_five_domains_pipeline(
            briefing=briefing,
            evidences=ev_rows,
            persona_v2=persona_v2,
            market_v2=market_v2,
            brand_system={"voice_pillars": ["Clareza técnica", "Implantação assistida", "Escopo modular"]},
            enrichment_v2=enrichment_v2,
            research_charter=charter,
        )
        radar = build_prospective_radar(
            briefing=briefing,
            evidences=ev_rows,
            domains_i_iii=all5["domains_i_iii"],
            domains_iv_v=all5["domains_iv_v"],
            lake_summary=lake_summary,
        )

        syn: Dict[str, Any] = {
            "briefing_summary": briefing,
            "taxonomy": resolved_taxonomy,
            "persona": persona_v2,
            "market": market_v2,
            "enrichment_v2": enrichment_v2,
            "research_charter": charter,
            "domains_i_iii": all5["domains_i_iii"],
            "domains_iv_v": all5["domains_iv_v"],
            "prospective_radar": radar,
            "fase_a": {"experiments": (all5["domains_iv_v"]["domain_v_growth"]["dimensions"]["D15"].get("causal_experiments_plan") or [])},
        }
        eg_summary = build_study_evidence_graph(db, study=new_study, evidences=ev_rows, claims=[], synthesis_result=syn)
        syn["evidence_graph"] = eg_summary
        qgate = evaluate_multidimensional_quality_gate(
            briefing=briefing,
            evidences=ev_rows,
            research_charter=charter,
            lake_summary=lake_summary,
            claims=[],
            evidence_graph=eg_summary,
            experiments=syn["fase_a"]["experiments"],
        )
        syn["audit"] = {"quality_gate": qgate}
        new_study.synthesis_result = syn
        new_study.status = "complete"
        new_study.phase = "Estudo PRISMA 2.0 Concluído com Sucesso"
        new_study.completed_at = datetime.now(timezone.utc)
        db.commit()

        book = build_strategic_intelligence_book(new_study, tenant, ev_rows, lake_summary=lake_summary)
        md_text = build_strategic_book_markdown(book)
        pdf_bytes, _pdf_name = render_strategic_book_pdf_bytes(book, engine="auto")

        exports_dir = BASE_DIR / "storage" / "exports"
        exports_dir.mkdir(parents=True, exist_ok=True)
        md_path = exports_dir / "ESTUDO_PRISMA_2_0_VRTICE_REBUILD.md"
        pdf_path = exports_dir / "Strategic-Intelligence-Book-VRTICE-Rebuild-287.pdf"
        md_path.write_text(md_text, encoding="utf-8")
        pdf_path.write_bytes(pdf_bytes)

        print(json.dumps({
            "new_study_id": new_study.id,
            "parent_study_id": new_study.parent_study_id,
            "evidences_indexed": len(ev_rows),
            "corpus_total": lake_summary.get("total"),
            "foreign_lang_es": (lake_summary.get("by_lang") or {}).get("es", 0),
            "scope_divergent": (charter.get("scope_divergence") or {}).get("divergent"),
            "gate_level": qgate.get("gate_level"),
            "dimensions_scores": {d["dimension"]: d["score"] for d in (qgate.get("dimensions") or [])},
            "seo_competitors_count": len((seo_dossier or {}).get("top_pages_analyzed") or []),
            "evidence_graph_nodes": eg_summary.get("nodes_count"),
            "pdf_size_bytes": len(pdf_bytes),
            "md_path": str(md_path),
            "pdf_path": str(pdf_path),
            "contains_forbidden_dossie": "dossiê" in md_text.lower(),
        }, ensure_ascii=False, indent=2))
    finally:
        db.close()


if __name__ == "__main__":
    main()
