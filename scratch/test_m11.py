import sys
from database.connection import get_db
from database.models import Tenant, User
from modules.central.journey_catalog import JOURNEY_MISSIONS, MONTH_11_META
from modules.central.plan_engine import sync_journey, journey_view

def test_m11():
    print("=== TEST MÊS 11 ===")
    
    # 1. Verificar catálogo
    m11_missions = [m for m in JOURNEY_MISSIONS if m["code"].startswith("m11.")]
    print(f"Total de missões Mês 11 no catálogo: {len(m11_missions)}")
    assert len(m11_missions) == 12, f"Esperado 12 missões, encontrado {len(m11_missions)}"
    
    weeks = sorted(list(set(m["week"] for m in m11_missions)))
    print(f"Semanas cobertas no catálogo: {weeks}")
    assert weeks == [41, 42, 43, 44], f"Esperado semanas [41, 42, 43, 44], encontrado {weeks}"
    
    # 2. Verificar Metadados
    print(f"Tema M11: {MONTH_11_META.get('theme')}")
    print(f"Subtítulo M11: {MONTH_11_META.get('subtitle')}")
    print(f"Objetivos centrais: {len(MONTH_11_META.get('central_objective', []))}")
    assert len(MONTH_11_META.get("central_objective", [])) == 12
    assert "four_concepts" in MONTH_11_META
    assert "mcp_categories" in MONTH_11_META
    assert "signal_categories" in MONTH_11_META
    assert "pattern_maturity_levels" in MONTH_11_META
    assert "transfer_to_month_12" in MONTH_11_META
    
    # 3. Teste com Banco de Dados
    db = next(get_db())
    try:
        tenant = db.query(Tenant).first()
        user = db.query(User).first()
        if not tenant or not user:
            print("Nenhum tenant/user para teste no banco, pulando sync_journey")
            return
            
        print(f"Testando com Tenant: {tenant.name} (id={tenant.id})")
        plan = sync_journey(db, tenant, user)
        print(f"sync_journey executado com sucesso. Plan ID: {plan.id}")
        
        j_view = journey_view(db, tenant, user)
        phases = j_view.get("phases", [])
        m11_phase = next((p for p in phases if p["month"] == 11), None)
        assert m11_phase is not None, "Fase 11 não encontrada no journey_view"
        print(f"Fase 11 no journey_view: {m11_phase['name']} (total de missões: {m11_phase['total']})")
        assert m11_phase["total"] == 12, f"Esperado 12 missões na Fase 11, encontrado {m11_phase['total']}"
        
        all_metas = j_view.get("all_month_metas", {})
        assert "11" in all_metas, "Mês 11 não encontrado em all_month_metas"
        print("Mês 11 verificado com sucesso em all_month_metas!")
        
        continuity = j_view.get("continuity_panel", {})
        assert "month11_assets" in continuity, "month11_assets não encontrado no continuity_panel"
        assert "month11_missions_completed" in continuity, "month11_missions_completed não encontrado no continuity_panel"
        assert "month11_transfer_to_month_12" in continuity, "month11_transfer_to_month_12 não encontrado no continuity_panel"
        print("Continuity panel verificado com sucesso para o Mês 11!")
        
        print("\n>>> TODOS OS TESTES DO MÊS 11 PASSARAM COM SUCESSO! <<<")
    finally:
        db.close()

if __name__ == "__main__":
    test_m11()
