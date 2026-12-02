import os
import sys
import json
from datetime import datetime, timezone

sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from database.connection import SessionLocal
from database.models import Tenant, ClientBriefing, User

def seed_client():
    db = SessionLocal()
    
    # 1. Obter ou criar um Owner
    owner = db.query(User).filter_by(email="admin@orion.local").first()
    if not owner:
        owner = User(email="admin@orion.local", hashed_password="fake")
        db.add(owner)
        db.commit()
        db.refresh(owner)
        
    # 2. Criar ou Obter o Tenant
    tenant = db.query(Tenant).filter_by(name="Growth Masters LLC").first()
    if not tenant:
        tenant = Tenant(
            owner_id=owner.id,
            name="Growth Masters LLC",
            social_handle="@growthmasters",
            niche="Marketing e Negócios"
        )
        db.add(tenant)
        db.commit()
        db.refresh(tenant)
        print(f"Tenant criado: {tenant.name}")
    else:
        print(f"Tenant já existe: {tenant.name}")

    # 3. Criar o Deep Briefing
    briefing = db.query(ClientBriefing).filter_by(tenant_id=tenant.id).first()
    if not briefing:
        briefing = ClientBriefing(tenant_id=tenant.id)
        db.add(briefing)
        
    briefing.business_goal = "Lançar o novo curso de vendas no Instagram e escalar para 8 dígitos de faturamento em 12 meses."
    briefing.target_audience_raw = "Empreendedores locais e prestadores de serviço (advogados, dentistas) que tentam vender no Instagram mas não conseguem passar de 2k seguidores e não têm tempo para gravar vídeos o dia todo."
    briefing.current_challenges = "Eles não aguentam mais comprar cursos ensinando a fazer 'dancinha' ou teorias complexas de tráfego. Precisam de processos mastigados."
    briefing.unique_value_proposition_raw = "Oferecemos processos de vendas validados e prontos para copiar e colar, com foco na captação local."
    briefing.funnel_metrics = {
        "cac": 120.0,
        "ltv": 900.0,
        "vsl_conversion_rate": 1.5,
        "opt_in_rate": 22.0
    }
    briefing.scaling_bottlenecks = "Atualmente, o CAC de R$120 está consumindo muito a margem do produto de entrada (R$297). O funil sangra na página de vendas porque as pessoas acham que o curso vai demandar muito tempo delas."
    briefing.competitor_moats = "Eles têm volume (5 vídeos por dia). Precisamos usar nosso método sniper e posicionamento Oceano Azul contra eles."
    
    # 4. MICRO-ESPIÃO (Criar alvos para o worker_micro_miner)
    from database.models import WebTrafficIntel
    db.query(WebTrafficIntel).filter_by(tenant_id=tenant.id).delete()
    
    competitors = [
        {"url": "https://concorrente1.com/vendas", "keywords": ["vendas instagram", "crescer rápido"]},
        {"url": "https://concorrente2.com/metodo", "keywords": ["curso marketing", "tráfego pago"]},
    ]
    
    for comp in competitors:
        intel = WebTrafficIntel(
            tenant_id=tenant.id,
            competitor_url=comp["url"],
            top_keywords=comp["keywords"]
        )
        db.add(intel)
    
    db.commit()
    print("Deep Briefing e Alvos Micro cadastrados com sucesso.")
    db.close()

if __name__ == "__main__":
    seed_client()
