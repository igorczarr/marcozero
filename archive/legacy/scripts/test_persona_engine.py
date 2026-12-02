import os
import sys

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from database.connection import SessionLocal
from database.models import PersonaStudy
from modules.persona_engine.orchestrator import PersonaResearchOrchestrator

def run_test():
    db = SessionLocal()
    
    from database.models import Tenant
    tenant = db.query(Tenant).first()
    if not tenant:
        tenant = Tenant(social_handle="@test_tenant")
        db.add(tenant)
        db.commit()
        db.refresh(tenant)
    
    orchestrator = PersonaResearchOrchestrator(db=db)
    
    # Fake study data
    study = orchestrator.create_study(
        tenant_id=tenant.id,
        study_name="Test Persona Engine Evolution",
        owner_name="Igor",
        owner_instagram="igor",
        business_type="servico",
        business_description="Consultoria em IA",
        price_range="5000",
        unique_mechanism="IA Agentica",
        goals_short_term="Vender mais",
        goals_mid_term="Escalar",
        goals_long_term="Dominar o mundo",
        current_audience_size=1000,
        desired_audience_profile="Empreendedores ricos",
        main_objection_from_clients="Muito caro",
        google_business_name="VRTICE",
        audience_description="Pessoas ricas que querem IA",
        audience_keywords=["inteligencia artificial", "agentes ia"],
        target_volume=50,
        platforms_config={"youtube": True, "reclame_aqui": True, "google_business": True, "trends": True},
        audience_language="pt",
        audience_geo="Brasil"
    )
    
    print(f"Study created with ID {study.id}. Running pipeline...")
    
    orchestrator.run_full_pipeline(study.id)
    
    print("Pipeline completed.")

if __name__ == "__main__":
    run_test()
