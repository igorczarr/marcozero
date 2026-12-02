import sys
from database.connection import get_db
from database.models import Tenant, User
from modules.central.journey_catalog import JOURNEY_MISSIONS, MONTH_12_META
from modules.central.plan_engine import sync_journey, journey_view

def test_m12():
    print("=== TEST MÊS 12 ===")
    
    # 1. Verificar catálogo
    m12_missions = [m for m in JOURNEY_MISSIONS if m["code"].startswith("m12.")]
    print(f"Total de missões Mês 12 no catálogo: {len(m12_missions)}")
    for m in m12_missions:
        print(f" - {m['code']} (Semana {m['week']}, role: {m.get('resource', {}).get('type')} / {m.get('title')[:45]}...)")
    assert len(m12_missions) == 12, f"Esperado 12 missões, encontrado {len(m12_missions)}"
    
    weeks = sorted(list(set(m["week"] for m in m12_missions)))
    print(f"Semanas cobertas no catálogo: {weeks}")
    assert weeks == [45, 46, 47, 48], f"Esperado semanas [45, 46, 47, 48], encontrado {weeks}"
    
    # 2. Verificar Metadados
    print(f"Tema M12: {MONTH_12_META.get('theme')}")
    print(f"Subtítulo M12: {MONTH_12_META.get('subtitle')}")
    print(f"Objetivos centrais: {len(MONTH_12_META.get('central_objective', []))}")
    assert len(MONTH_12_META.get("central_objective", [])) == 12
    assert "four_movements" in MONTH_12_META
    assert "four_levels_of_analysis" in MONTH_12_META
    assert "evidence_classifications" in MONTH_12_META
    assert "strategic_memory_assets" in MONTH_12_META
    assert "transfer_to_cycle_2" in MONTH_12_META
    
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
        m12_phase = next((p for p in phases if p["month"] == 12), None)
        assert m12_phase is not None, "Fase 12 não encontrada no journey_view"
        print(f"Fase 12 no journey_view: {m12_phase['name']} (total de missões: {m12_phase['total']})")
        assert m12_phase["total"] == 12, f"Esperado 12 missões na Fase 12, encontrado {m12_phase['total']}"
        
        all_metas = j_view.get("all_month_metas", {})
        assert "12" in all_metas, "Mês 12 não encontrado em all_month_metas"
        print("Mês 12 verificado com sucesso em all_month_metas!")
        
        continuity = j_view.get("continuity_panel", {})
        assert "month12_assets" in continuity, "month12_assets não encontrado no continuity_panel"
        assert "month12_missions_completed" in continuity, "month12_missions_completed não encontrado no continuity_panel"
        assert "month12_transfer_to_cycle_2" in continuity, "month12_transfer_to_cycle_2 não encontrado no continuity_panel"
        print("Continuity panel verificado com sucesso para o Mês 12 e Ciclo 2!")
        
        print("\n>>> TODOS OS TESTES DO MÊS 12 PASSARAM COM SUCESSO! <<<")
    finally:
        db.close()

if __name__ == "__main__":
    test_m12()
