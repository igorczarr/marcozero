"""
scratch/run_full_20k_study.py — Execução Completa de Estudo de Persona Massivo
"""
import sys, os, time
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from dotenv import load_dotenv
load_dotenv()

from database.connection import SessionLocal
from database.models import Tenant, PersonaStudy, PersonaArchetype, RawComment
from modules.persona_engine.orchestrator import PersonaResearchOrchestrator

def run_large_study():
    print("=" * 60)
    print("🚀 EXECUTANDO ESTUDO DE PERSONA MASSIVO MULTI-PLATAFORMA")
    print("=" * 60)

    db = SessionLocal()
    try:
        tenant = db.query(Tenant).filter(Tenant.id == 4).first()
        if not tenant:
            tenant = db.query(Tenant).first()

        print(f"🎯 Tenant Selecionado: ID {tenant.id} — {tenant.name} ({tenant.social_handle})")

        study_payload = {
            "study_name": "Estudo Massivo 2026 — VRTICE Monopólio",
            "audience_description": (
                "Empresários, infoprodutores, prestadores de serviços e gestores de tráfego "
                "buscando escala previsível sem cair em papo de guru."
            ),
            "audience_keywords": ["marketing digital", "vendas", "copywriting", "tráfego pago"],
            "target_volume": 2000,
            "platforms_config": {
                "youtube": {"enabled": True, "limit": 1000, "targets": []},
                "reddit": {"enabled": True, "limit": 500, "targets": ["r/marketing", "r/copywriting"]},
                "instagram": {"enabled": True, "limit": 250, "targets": ["#marketingdigital"]},
                "tiktok": {"enabled": True, "limit": 150, "targets": []},
                "x": {"enabled": True, "limit": 100, "targets": []},
            }
        }

        orchestrator = PersonaResearchOrchestrator(db=db)
        
        study = orchestrator.create_study(
            tenant_id=tenant.id,
            study_name=study_payload["study_name"],
            audience_description=study_payload["audience_description"],
            audience_keywords=study_payload["audience_keywords"],
            target_volume=study_payload["target_volume"],
            platforms_config=study_payload["platforms_config"]
        )
        print(f"✅ Estudo Criado: ID {study.id}")

        completed_study = orchestrator.run_full_pipeline(
            study_id=study.id,
            batch_size=40
        )

        print("\n" + "=" * 60)
        print("📊 AUDITORIA FINAL DO ESTUDO:")
        print(f"   • Status: {completed_study.status}")
        print(f"   • Comentários Coletados: {completed_study.comments_collected}")
        print(f"     - YouTube: {completed_study.youtube_count}")
        print(f"     - Reddit: {completed_study.reddit_count}")
        print(f"     - Instagram: {completed_study.instagram_count}")
        print(f"     - TikTok: {completed_study.tiktok_count}")
        print(f"     - X: {completed_study.x_count}")
        print(f"   • Comentários Analisados: {completed_study.comments_analyzed}")
        print(f"   • Custo Estimado: ${completed_study.estimated_cost_usd:.4f} USD")
        print("=" * 60)

    finally:
        db.close()

if __name__ == "__main__":
    run_large_study()
