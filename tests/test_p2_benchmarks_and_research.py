"""
MARCO ZERO — Testes Automatizados da Fase P2:
- P2.1 Benchmarks Agregados por Segmento com k-anonimato LGPD (k >= 10)
- P2.2 Máquina Editorial Pública "Marco Zero Research" (/api/public/research/segments/{slug})
"""
import secrets

from database.connection import SessionLocal, init_db
from database.growth_models import CommercialAttribution
from database.models import Tenant, User
from modules.scale.niche_benchmarks import MIN_K_ANONYMITY_TENANTS, compute_niche_benchmarks
from routers.public_research import get_public_research_report, list_public_research_segments


def test_p2_1_k_anonymity_suppression_and_unlock():
    init_db()
    db = SessionLocal()
    try:
        # 1. Nicho com apenas 2 contas -> deve suprimir taxas comerciais (k < 10)
        rare_niche = f"Nicho Raro {secrets.token_hex(4)}"
        owner = User(
            email=f"p2_owner_{secrets.token_hex(4)}@test.com",
            hashed_password="pw",
            role="client",
            name="Owner P2",
        )
        db.add(owner)
        db.flush()

        for i in range(2):
            t = Tenant(
                owner_id=owner.id,
                name=f"Conta Rara {i}",
                niche=rare_niche,
                social_handle=f"@rara_{secrets.token_hex(3)}",
            )
            db.add(t)
        db.commit()

        bench_small = compute_niche_benchmarks(db, target_niche=rare_niche)
        assert bench_small["k_anonymity_threshold"] == MIN_K_ANONYMITY_TENANTS == 10
        assert bench_small["k_anonymity_met"] is False
        assert bench_small["commercial_conversion_benchmark"]["suppressed_for_k_anonymity"] is True
        assert bench_small["commercial_conversion_benchmark"]["whatsapp_to_conversation_pct"] is None

        # 2. Nicho com 10 contas distintas + eventos comerciais -> desbloqueia benchmark agregado
        scale_niche = f"Nicho Escala {secrets.token_hex(4)}"
        for i in range(10):
            t = Tenant(
                owner_id=owner.id,
                name=f"Conta Escala {i}",
                niche=scale_niche,
                social_handle=f"@escala_{secrets.token_hex(3)}",
            )
            db.add(t)
            db.flush()
            db.add(CommercialAttribution(tenant_id=t.id, stage="whatsapp_click"))
            if i < 5:
                db.add(CommercialAttribution(tenant_id=t.id, stage="conversation_started"))
            if i < 2:
                db.add(CommercialAttribution(tenant_id=t.id, stage="sale_closed", revenue_brl=1500.0))
        db.commit()

        bench_large = compute_niche_benchmarks(db, target_niche=scale_niche)
        assert bench_large["k_anonymity_met"] is True
        cb = bench_large["commercial_conversion_benchmark"]
        assert cb["suppressed_for_k_anonymity"] is False
        assert cb["whatsapp_to_conversation_pct"] == 50.0
        assert cb["conversation_to_sale_pct"] == 40.0
    finally:
        db.close()


def test_p2_2_marco_zero_research_public_endpoints():
    init_db()
    listing = list_public_research_segments()
    assert listing["publisher"] == "Marco Zero Research"
    assert len(listing["segments"]) >= 5

    db = SessionLocal()
    try:
        report = get_public_research_report("odontologia-estetica", db=db)
        assert report["slug"] == "odontologia-estetica"
        assert len(report["findings"]["top_buyer_objections"]) >= 3
        assert len(report["findings"]["saturated_positions"]) >= 3
        assert report["lgpd_benchmark"]["k_anonymity_threshold"] == 10
        assert report["cta"]["href"] == "/raio-x"
    finally:
        db.close()
