"""
Fase 0 + 1: migracao, correcao dos dados de teste e geracao do plano.

Idempotente: pode ser executado quantas vezes for preciso.
Uso (na raiz do projeto):  python scripts/setup_central.py
"""
import json
import os
import shutil
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding="utf-8")

from sqlalchemy import text

from database.connection import SessionLocal, engine
from database.models import Base, ClientBriefing, Tenant, User
import database.mission_models  # noqa: F401  (registra as tabelas)
from routers.client_portal import OnboardingRequestSchema
from modules.central import plan_engine

TEST_EMAIL = "test_2310ecf3@orion.com"
UPLOADS = r"C:\Users\igorc\.gemini\antigravity\brain\4660136b-71f5-4dbb-a2a3-00a552bef577\.user_uploaded"
VOLUMES = {
    "vol1_persona.pdf": "ORION_V8_Vol1_Persona.pdf",
    "vol2_branding.pdf": "ORION_V8_Vol2_Branding.pdf",
    "vol3_mercado.pdf": "ORION_V8_Vol3_Mercado.pdf",
    "vol4_copywriting.pdf": "ORION_V8_Vol4_Copywriting.pdf",
    "vol5_conteudo.pdf": "ORION_V8_Vol5_Conteudo.pdf",
}


def migrate():
    with engine.begin() as conn:
        conn.execute(text("ALTER TABLE client_briefings ADD COLUMN IF NOT EXISTS niche VARCHAR"))
        conn.execute(text("ALTER TABLE client_briefings ADD COLUMN IF NOT EXISTS project_name VARCHAR"))
    Base.metadata.create_all(engine)
    print("[1/5] Migração aplicada e tabelas da Central criadas.")


def reseed(db):
    user = db.query(User).filter(User.email == TEST_EMAIL).one()
    tenant = db.query(Tenant).filter(Tenant.owner_id == user.id).one()

    with open(os.path.join(ROOT, "scripts", "fixtures", "form_exemplo.json"), encoding="utf-8") as fh:
        form = json.load(fh)
    OnboardingRequestSchema(**form)  # o exemplo precisa obedecer ao formulário oficial

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    briefing.raw_form_data = form  # dicionário, não texto
    briefing.project_name, briefing.niche = form["project_name"], form["niche"]
    tenant.name, tenant.niche, tenant.social_handle = form["project_name"], form["niche"], form["expert_instagram"]
    tenant.linkpage_completed = True
    tenant.linkpage_data = {"model": "classic", "data": {
        "name": "Camila Ferraz", "bio": "Estética facial natural em Campinas",
        "instagram": "https://instagram.com/studiocamilaferraz", "website": "", "primaryColor": "#C5A059"}}
    tenant.onboarding_completed_at = datetime.now(timezone.utc) - timedelta(days=30)

    pdf_dir = os.path.join(ROOT, "output", str(tenant.id), "pdfs")
    os.makedirs(pdf_dir, exist_ok=True)
    copied, generated = 0, {}
    for target, source in VOLUMES.items():
        src = os.path.join(UPLOADS, source)
        if os.path.isfile(src):
            shutil.copyfile(src, os.path.join(pdf_dir, target))
            generated[target.split("_")[0]] = f"/api/client-portal/download/{tenant.id}/{target}"
            copied += 1
    briefing.generated_pdfs = generated
    briefing.generation_status = "COMPLETED"
    db.commit()
    print(f"[2/5] Usuário de teste corrigido (tenant {tenant.id}); {copied}/5 volumes reais copiados.")
    return user, tenant


def main():
    migrate()
    db = SessionLocal()
    try:
        user, tenant = reseed(db)
        n = plan_engine.seed_catalog(db)
        print(f"[3/5] Catálogo gravado ({n} alterações).")

        plan = plan_engine.generate_plan(db, tenant, user, force=True)
        print("[4/5] Plano gerado. Sinais do diagnóstico:")
        for k, v in sorted(plan.signals.items(), key=lambda kv: -kv[1]):
            print(f"        {k:<24} {v}")

        view = plan_engine.plan_view(db, tenant, user)
        print("[5/5] Plano de 30 dias:")
        for week in view["weeks"]:
            print(f"   Semana {week['number']} - {week['name']} ({week['total']} missões)")
            for m in week["missions"]:
                print(f"      [{m['status']:<8}] {m['title']}  ({m['estimated_minutes']} min)")
        if view["backlog"]:
            print(f"   Backlog: {len(view['backlog'])} missões para o próximo ciclo")
    finally:
        db.close()


if __name__ == "__main__":
    main()
