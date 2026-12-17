"""Script CLI para povoar/auditar o Corpus Vertical do PRISMA 2.0 no Data Lake DuckDB/Parquet."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

load_dotenv(BASE_DIR / ".env")


def main() -> None:
    parser = argparse.ArgumentParser(description="PRISMA 2.0 Vertical Corpus Harvester")
    parser.add_argument("--vertical", default="estruturacao_operacional_crm_pme")
    parser.add_argument("--target", type=int, default=4500)
    parser.add_argument("--reviews-per-app", type=int, default=260)
    parser.add_argument("--yt-videos", type=int, default=5)
    parser.add_argument("--yt-comments", type=int, default=140)
    parser.add_argument("--include-commercial", action="store_true")
    parser.add_argument("--scale-10k", action="store_true")
    parser.add_argument("--no-cache", action="store_true")
    args = parser.parse_args()

    from database.connection import SessionLocal
    from database.models import PersonaStudy, Tenant
    from modules.prisma_engine.collectors.query_planner import HarvestQueryPlan, build_harvest_plan
    from modules.prisma_engine.corpus_harvester import harvest_vertical_corpus
    from modules.prisma_engine.pipeline import PrismaPipeline

    plan: HarvestQueryPlan
    db = SessionLocal()
    try:
        st = (
            db.query(PersonaStudy)
            .filter(PersonaStudy.tenant_id == 7)
            .order_by(PersonaStudy.id.desc())
            .first()
        )
        tn = db.query(Tenant).filter(Tenant.id == 7).first()
        if st is not None:
            pipe = PrismaPipeline(db)
            briefing = pipe._extract_briefing_dict(st)
            briefing["geo_scope"] = str((st.platforms_config or {}).get("geo_scope") or "").strip()
            plan = build_harvest_plan(briefing, tenant_niche=(tn.niche if tn else ""), city=briefing["geo_scope"])
        else:
            plan = HarvestQueryPlan(
                vertical_id=args.vertical,
                intent_detected="ops_crm_pme",
                pain_queries=["organizar pequena empresa", "sistema gestao empresa", "CRM pequenas empresas", "controle financeiro PME", "sair das planilhas"],
                competitor_queries=["Omie", "Conta Azul", "ClickUp", "Bling", "Pipefy", "Agendor"],
                meta_ads_queries=["CRM pequenas empresas", "gestao financeira PME"],
                seo_base_term="sistema gestao pequenas empresas",
                seo_aliases=["CRM pequenas empresas"],
                local_queries=["consultoria gestao empresarial Feira de Santana"],
            )
    finally:
        db.close()

    res = harvest_vertical_corpus(
        plan,
        target_volume=args.target,
        max_youtube_videos_per_query=args.yt_videos,
        max_comments_per_video=args.yt_comments,
        reviews_per_app=args.reviews_per_app,
        reddit_limit_per_query=80,
        include_commercial=args.include_commercial,
        scale_10k=args.scale_10k,
        use_cache=not args.no_cache,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
