import os
import sys

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from database.connection import SessionLocal
from database.models import Tenant
from modules.persona_engine.orchestrator import PersonaResearchOrchestrator

def run_client_study():
    db = SessionLocal()
    
    tenant = None
    for attempt in range(10):
        try:
            tenant = db.query(Tenant).first()
            break
        except Exception as e:
            print(f"⚠️ Erro ao conectar no banco (tentativa {attempt+1}/10). Aguardando Neon acordar...")
            import time
            time.sleep(5)
            db = SessionLocal()
            
    if tenant is None:
        try:
            tenant = Tenant(social_handle="@igorvrtice")
            db.add(tenant)
            db.commit()
            db.refresh(tenant)
        except Exception as e:
            print("❌ Falha crítica ao conectar no banco de dados. Abortando.")
            return
        
    orchestrator = PersonaResearchOrchestrator(db=db)
    
    keywords = [
        "como vender no instagram",
        "como ser reconhecido no instagram",
        "como vender na internet",
        "marketing digital",
        "identidade visual",
        "como fazer um lançamento semente",
        "como criar uma logo",
        "o que postar no instagram",
        "como postar no instagram",
        "como atrair clientes no instagram"
    ]
    
    study = orchestrator.create_study(
        tenant_id=tenant.id,
        study_name="Design_e_Marketing_Liz_V1",
        owner_name="Liz",
        owner_instagram="@lizdesign.ai",
        business_type="Serviço Local",
        business_description="Identidade Visual e Gerenciamento de Instagram",
        price_range="R$ 1000,00",
        unique_mechanism="Criativa de projetos fora do óbvio",
        goals_short_term="Lotar a agenda do mês",
        goals_mid_term="Tornar-se autoridade estadual, criar Studio",
        goals_long_term="Tornar-se autoridade estadual, criar Studio",
        current_audience_size=1000,
        desired_audience_profile="Profissionais consolidados, área de saúde",
        main_objection_from_clients="Medo de não terem resultados",
        google_business_name="",
        audience_description="Profissionais consolidados da área de saúde buscando identidade visual premium e gerenciamento de redes sociais com abordagem fora do óbvio.",
        audience_keywords=keywords,
        target_volume=20000,
        platforms_config={
            "youtube": True,
            "reclame_aqui": True,
            "google_business": False,
            "trends": True,
            "google_business_urls": ""
        },
        audience_language="pt",
        audience_geo="Brasil"
    )
    
    print(f"🚀 [Estudo Criado] ID: {study.id} - Nicho: {study.study_name}")
    print("⏳ Executando Coleta Universal + Pipeline Psicográfico + Motor de PDF VRTICE...")
    
    completed_study = orchestrator.run_full_pipeline(study.id)
    print("✅ Pipeline concluído com sucesso!")
    return completed_study

if __name__ == "__main__":
    run_client_study()
