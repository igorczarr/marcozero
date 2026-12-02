"""
ORION CONTENT FORGE — PIPELINE COMPLETA
========================================
Orquestra a execucao sequencial de todos os workers do ecossistema de conteudo:
1. Engagement Scraper (YouTube + Apify)
2. Content Strategist (Planos Semestre/Trimestre/Mes)
3. Content Fusion (Pecas finais fundindo Scripts + Brand + Trends)
4. VRTICE PDF Generator (Relatorio executivo)
"""
import os
import sys
import time

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv()

from database.connection import init_db, SessionLocal
from database.models import Tenant

def main():
    init_db()
    db = SessionLocal()
    tenants = db.query(Tenant).all()
    tenant_ids = [t.id for t in tenants]
    tenant_names = {t.id: t.name for t in tenants}
    db.close()

    print("=" * 70)
    print("  ORION CONTENT FORGE — PIPELINE COMPLETA")
    print("=" * 70)
    print(f"  Tenants detectados: {len(tenant_ids)}")
    for tid in tenant_ids:
        print(f"    [{tid}] {tenant_names[tid]}")
    print("=" * 70)

    # ═══════════════════════════════════════════════════════════════
    # FASE 1: ENGAGEMENT SCRAPER
    # ═══════════════════════════════════════════════════════════════
    print("\n" + "-" * 70)
    print("  FASE 1/4 -- ENGAGEMENT SCRAPER (YouTube + Apify)")
    print("-" * 70)
    try:
        from modules.workers.worker_engagement_scraper import EngagementScraper
        scraper = EngagementScraper()
        scraper.process_all_tenants()
        print("  [OK] Fase 1 concluida com sucesso.")
    except Exception as e:
        print(f"  [WARN] Fase 1 encontrou um erro (continuando): {e}")

    # ═══════════════════════════════════════════════════════════════
    # FASE 2: CONTENT STRATEGIST
    # ═══════════════════════════════════════════════════════════════
    print("\n" + "-" * 70)
    print("  FASE 2/4 -- CONTENT STRATEGIST (Planos Macro)")
    print("-" * 70)
    try:
        from modules.workers.worker_content_strategist import process_all_tenants as run_strategist
        run_strategist()
        print("  [OK] Fase 2 concluida com sucesso.")
    except Exception as e:
        print(f"  [WARN] Fase 2 encontrou um erro (continuando): {e}")

    # ═══════════════════════════════════════════════════════════════
    # FASE 3: CONTENT FUSION
    # ═══════════════════════════════════════════════════════════════
    print("\n" + "-" * 70)
    print("  FASE 3/4 -- CONTENT FUSION (Pecas Finais)")
    print("-" * 70)
    try:
        from modules.content_forge.worker_content_fusion import process_all_tenants as run_fusion
        run_fusion()
        print("  [OK] Fase 3 concluida com sucesso.")
    except Exception as e:
        print(f"  [WARN] Fase 3 encontrou um erro (continuando): {e}")

    # ═══════════════════════════════════════════════════════════════
    # FASE 4: PDF GENERATOR
    # ═══════════════════════════════════════════════════════════════
    print("\n" + "-" * 70)
    print("  FASE 4/4 -- VRTICE PDF GENERATOR")
    print("-" * 70)
    try:
        from modules.exports.vrtice_pdf_generator import VrticeReportGenerator
        from datetime import datetime
        generator = VrticeReportGenerator()
        period = datetime.now().strftime("%Y-%m")
        for tid in tenant_ids:
            print(f"  [PDF] Gerando PDF para [{tid}] {tenant_names[tid]}...")
            try:
                pdf_path = generator.generate_monthly_report(tid, period)
                print(f"  [OK] PDF salvo: {pdf_path}")
            except Exception as e:
                print(f"  [WARN] Erro ao gerar PDF para tenant {tid}: {e}")
        print("  [OK] Fase 4 concluida com sucesso.")
    except Exception as e:
        print(f"  [WARN] Fase 4 encontrou um erro: {e}")

    print("\n" + "=" * 70)
    print("  PIPELINE COMPLETA FINALIZADA COM SUCESSO!")
    print("=" * 70)

if __name__ == "__main__":
    main()
