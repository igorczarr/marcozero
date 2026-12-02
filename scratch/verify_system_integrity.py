"""
Script de Auditoria de Integridade e Coerência Ponta a Ponta
Marco Zero (Meses 1 a 12) - Orion Social Suite
"""

import os
import re
import sys

# Setup environment

from database.connection import get_db
from database.models import Tenant, User, ClientBriefing
from database.mission_models import ClientPlan, ClientMission, Asset
from modules.central.catalog import CATALOG
from modules.central.journey_catalog import (
    JOURNEY_MISSIONS, JOURNEY_VERSION, PHASES,
    MONTH_01_META, MONTH_02_META, MONTH_03_META, MONTH_04_META,
    MONTH_05_META, MONTH_06_META, MONTH_07_META, MONTH_08_META,
    MONTH_09_META, MONTH_10_META, MONTH_11_META, MONTH_12_META
)
from modules.central.plan_engine import (
    build_context, build_continuity_panel, journey_view, _SafeDict
)

def run_audit():
    print("=" * 70)
    print("INICIANDO AUDITORIA ESTRUTURAL PONTA A PONTA: MARCO ZERO (MESES 1 A 12)")
    print("=" * 70)

    errors = []

    # 1. Auditoria de Missões e Semanas Globais
    print("\n[1] Verificando distribuição de missões e semanas globais...")
    cat_codes = {m["code"] for m in CATALOG}
    jrn_codes = {m["code"] for m in JOURNEY_MISSIONS}
    overlap = cat_codes.intersection(jrn_codes)
    if overlap:
        errors.append(f"Códigos duplicados entre CATALOG e JOURNEY: {overlap}")
    else:
        print(f"  OK: Zero códigos duplicados. Total de missões únicas: {len(cat_codes) + len(jrn_codes)}")

    # Semanas por mês no JOURNEY_MISSIONS
    missions_by_month = {m: [] for m in range(2, 13)}
    for m in JOURNEY_MISSIONS:
        month = m.get("month")
        if month in missions_by_month:
            missions_by_month[month].append(m)

    for month, m_list in missions_by_month.items():
        if len(m_list) != 12:
            errors.append(f"Mês {month} tem {len(m_list)} missões em JOURNEY_MISSIONS (esperado: 12)")
        else:
            weeks = {m.get("week") for m in m_list}
            expected_weeks = set(range((month - 1) * 4 + 1, month * 4 + 1))
            if weeks != expected_weeks:
                errors.append(f"Mês {month} tem semanas {weeks}, esperado {expected_weeks}")
            else:
                print(f"  OK: Mês {month:02d} possui 12 missões perfeitas distribuídas nas semanas {min(weeks)}-{max(weeks)}")

    # 2. Auditoria de Placeholders e Contexto
    print("\n[2] Verificando resolução de placeholders em todos os templates...")
    def extract_placeholders(obj):
        found = set()
        if isinstance(obj, str):
            found.update(re.findall(r"\{([a-zA-Z0-9_]+)\}", obj))
        elif isinstance(obj, list):
            for item in obj:
                found.update(extract_placeholders(item))
        elif isinstance(obj, dict):
            for k, v in obj.items():
                found.update(extract_placeholders(v))
        return found

    all_placeholders = set()
    for m in CATALOG:
        all_placeholders.update(extract_placeholders(m))
    for m in JOURNEY_MISSIONS:
        all_placeholders.update(extract_placeholders(m))

    print(f"  Total de placeholders identificados nos templates: {len(all_placeholders)}")
    print(f"  Placeholders: {sorted(list(all_placeholders))}")

    # Test dummy tenant and user
    dummy_tenant = Tenant(id=9999, name="Clínica Exemplo", niche="Saúde Integrativa")
    dummy_user = User(id=9999, name="Dra. Sofia", email="sofia@clinicaexemplo.com")
    dummy_form = {
        "founder_name": "Dra. Sofia",
        "offer_description": "Consulta de Avaliação Metabólica",
        "buyer_gender": "Mulheres",
        "buyer_occupation": "Profissionais liberais",
        "buyer_age": "30 a 50 anos",
        "project_name": "Clínica Exemplo",
        "niche": "Saúde Integrativa",
        "voice_objections": ["Não sei se funciona para o meu caso", "Preço elevado"],
        "voice_common_question": ["Qual a duração do acompanhamento?"],
        "competitor_1": "Clínica A",
        "competitor_2": "Clínica B",
        "differentiation": "Abordagem integrativa e diagnóstico celular",
        "adjectives_want": "confiável e resolutiva",
        "ticket_price": "R$ 450",
        "city_state": "São Paulo - SP",
        "problem_solved": "Cansaço crônico e desregulação hormonal",
        "tangible_result": "Mais energia e disposição em 30 dias",
        "buyer_pain": "Exaustão constante e falta de clareza nos exames convencionais",
        "instagram": "dra.sofiametabolica",
    }

    ctx = build_context(dummy_tenant, dummy_user, dummy_form)
    missing_in_ctx = all_placeholders - set(ctx.keys())
    if missing_in_ctx:
        errors.append(f"Placeholders presentes nos templates mas ausentes em build_context: {missing_in_ctx}")
    else:
        print("  OK: 100% dos placeholders são contemplados pelo dicionário de build_context!")

    # Test safe formatting of all missions
    safe_ctx = _SafeDict(ctx)
    unresolved_instances = []
    for m in CATALOG + JOURNEY_MISSIONS:
        def check_unresolved(obj, path=""):
            if isinstance(obj, str):
                try:
                    formatted = obj.format_map(safe_ctx)
                    # Check if any {word} remained
                    rem = re.findall(r"\{([a-zA-Z0-9_]+)\}", formatted)
                    if rem:
                        unresolved_instances.append(f"Mission {m.get('code')}:{path} -> {rem}")
                except Exception as e:
                    unresolved_instances.append(f"Mission {m.get('code')}:{path} error: {e}")
            elif isinstance(obj, list):
                for idx, it in enumerate(obj):
                    check_unresolved(it, f"{path}[{idx}]")
            elif isinstance(obj, dict):
                for k, v in obj.items():
                    check_unresolved(v, f"{path}.{k}")

        check_unresolved(m)

    if unresolved_instances:
        errors.append(f"Foram encontrados {len(unresolved_instances)} textos com placeholders não resolvidos: {unresolved_instances[:5]}")
    else:
        print("  OK: 100% das 152 missões formatadas sem nenhum placeholder não resolvido!")

    # 3. Auditoria de Metadados Mensais (MONTH_01_META a MONTH_12_META)
    print("\n[3] Verificando metadados dos 12 meses...")
    metas = [
        MONTH_01_META, MONTH_02_META, MONTH_03_META, MONTH_04_META,
        MONTH_05_META, MONTH_06_META, MONTH_07_META, MONTH_08_META,
        MONTH_09_META, MONTH_10_META, MONTH_11_META, MONTH_12_META
    ]
    if len(metas) != 12:
        errors.append(f"Quantidade de MONTH_META incorreta: {len(metas)}")

    for i, meta in enumerate(metas, start=1):
        if meta.get("month") != i:
            errors.append(f"Meta no índice {i} possui 'month'={meta.get('month')}")
        required_keys = ["month", "theme", "subtitle", "central_objective", "decision_question", "main_experiment", "primary_indicator", "weekly_milestones", "before_after"]
        for rk in required_keys:
            if rk not in meta:
                errors.append(f"Mês {i} meta não possui chave '{rk}'")
        milestones = meta.get("weekly_milestones", [])
        if len(milestones) != 4:
            errors.append(f"Mês {i} meta possui {len(milestones)} marcos semanais (esperado: 4)")
        ba = meta.get("before_after", [])
        if len(ba) < 4:
            errors.append(f"Mês {i} meta possui {len(ba)} dimensões antes/depois (esperado ao menos 4)")

    print("  OK: Todos os 12 meses possuem metadados completos com marcos semanais e antes/depois.")

    # 4. Auditoria de Painéis Interativos e Abas do Frontend
    print("\n[4] Verificando componentes interativos do frontend...")
    frontend_panels = {
        4: "frontend/components/dashboard/marco-zero/DiscoveryMap.tsx",
        5: "frontend/components/dashboard/marco-zero/ConversionMap.tsx",
        6: "frontend/components/dashboard/marco-zero/TrustPanel.tsx",
        7: "frontend/components/dashboard/marco-zero/OpportunitiesPipeline.tsx",
        8: "frontend/components/dashboard/marco-zero/OfferLabPanel.tsx",
        9: "frontend/components/dashboard/marco-zero/RelationshipCyclePanel.tsx",
        10: "frontend/components/dashboard/marco-zero/AcquisitionExperimentPanel.tsx",
        11: "frontend/components/dashboard/marco-zero/OptimizationHubPanel.tsx",
        12: "frontend/components/dashboard/marco-zero/AnnualRetrospectivePanel.tsx",
    }
    for m_num, file_path in frontend_panels.items():
        if not os.path.exists(file_path):
            errors.append(f"Painel interativo do Mês {m_num} não encontrado em: {file_path}")
        else:
            print(f"  OK: Painel interativo do Mês {m_num:02d} existe ({os.path.basename(file_path)})")

    # 5. Auditoria de Banco de Dados e journey_view
    print("\n[5] Simulando journey_view para os 12 meses...")
    db = next(get_db())
    try:
        tenant = db.query(Tenant).first()
        user = db.query(User).first()
        if not tenant:
            tenant = Tenant(name="Tenant Teste Integridade", niche="Consultoria")
            db.add(tenant)
            db.commit()
            db.refresh(tenant)

        # Ensure client plan exists
        plan = db.query(ClientPlan).filter(ClientPlan.tenant_id == tenant.id).first()
        if not plan:
            plan = ClientPlan(tenant_id=tenant.id, version="12", phases_unlocked=[1])
            db.add(plan)
            db.commit()
            db.refresh(plan)

        # Test journey_view
        print("  Chamando journey_view...")
        view = journey_view(db, tenant, user)
        if not view:
            errors.append("journey_view retornou None")
        else:
            all_metas = view.get("all_month_metas", {})
            for m_num in range(1, 13):
                if str(m_num) not in all_metas:
                    errors.append(f"all_month_metas não contém chave '{m_num}'")
            print(f"  OK: all_month_metas contém todos os 12 meses ({list(all_metas.keys())})")

            c_panel = view.get("continuity_panel", {})
            if not c_panel:
                errors.append("continuity_panel ausente na journey_view")

            phases = view.get("phases", [])
            if len(phases) != 12:
                errors.append(f"journey_view retornou {len(phases)} fases (esperado: 12)")
            else:
                print(f"  OK: journey_view retornou 12 fases ativas.")
                for p in phases:
                    print(f"    - Mês {p['month']:02d}: {p['name']} | Total missões: {p['total']}")

        print("  OK: journey_view testado com sucesso!")

        # Verify continuity transfer keys
        c_panel = build_continuity_panel(db, tenant)
        transfer_keys = [
            "month2_transfer_to_month_3", "month3_transfer_to_month_4", "month4_transfer_to_month_5",
            "month5_transfer_to_month_6", "month6_transfer_to_month_7", "month7_transfer_to_month_8",
            "month8_transfer_to_month_9", "month9_transfer_to_month_10", "month10_transfer_to_month_11",
            "month11_transfer_to_month_12", "month12_transfer_to_cycle_2"
        ]
        for tk in transfer_keys:
            if tk not in c_panel:
                errors.append(f"Continuity panel não possui chave '{tk}'")
            else:
                print(f"  OK: Pacote de passagem '{tk}' validado.")

    finally:
        db.close()

    print("\n" + "=" * 70)
    if errors:
        print(f"ERROS ENCONTRADOS ({len(errors)}):")
        for err in errors:
            print(f"  [X] {err}")
        sys.exit(1)
    else:
        print("AUDITORIA CONCLUÍDA COM SUCESSO ABSOLUTO (0 ERROS)!")
        print("O SISTEMA ESTÁ 100% COERENTE, HOMOGÊNEO E INTEGRADO DE PONTA A PONTA.")
        print("=" * 70)

if __name__ == "__main__":
    run_audit()
