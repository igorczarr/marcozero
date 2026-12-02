"""
MARCO ZERO — Testes Automatizados dos Fundamentos e Contratos da Fase 0 (Estúdio v3).

Valida:
1. Isolamento de nomes de tabelas do Estúdio v3 contra tabelas legadas de `database/models.py`.
2. Cadeia hierárquica dos 4 horizontes (12m -> 6m -> 3m -> 1m).
3. Calibragem dinâmica do Mix Marca vs. Ativação (ADR-003: 60/40, 50/50, 70/30, 30/70 e custom).
4. Escopo de canais na v1 (ADR-002: Instagram ativo, schema multi-canal pronto) e sinais por formato.
5. Dicionário mínimo de métricas (ADR-001: 6 KPIs Marca + 6 KPIs Ativação) e Semáforo de Ritmo.
6. Máquina de estados do ciclo de vida do item (`planned` -> ... -> `ready_monitoring` -> `published`).
7. Capacidades por plano comercial (ADR-005: Pro vs. Consultoria Anual/Studio vs. Partner/Staff).
"""
import pytest
from pydantic import ValidationError

from database.models import Base
from modules.studio import (
    FORMAT_PLATFORM_SPECS,
    HERO_HUB_HELP_DEFAULT_RATIO,
    HORIZON_SPECS,
    MINIMUM_METRICS_DICTIONARY,
    STUDIO_V3_TABLE_NAMES,
    V1_ACTIVE_CHANNELS,
    AgencyWorkspaceRole,
    BusinessModelArchetype,
    CampaignPhase,
    ContentRoleFamily,
    GoalPaceStatus,
    MetricSource,
    PlanHorizon,
    PlanItemStatus,
    PlanMixConfig,
    StudioChannel,
    StudioFormat,
    StudioOperatingMode,
    can_transition_item_status,
    evaluate_goal_pace,
    resolve_brand_activation_mix,
    resolve_studio_capabilities,
)


def test_table_names_avoid_legacy_collisions():
    """Garante que as novas tabelas do Estúdio v3 não colidem com tabelas legadas de `database/models.py`."""
    legacy_tables = {"content_plans", "content_pieces", "campaigns", "campaign_goals"}
    existing_metadata_tables = set(Base.metadata.tables.keys())

    # Confirma que as tabelas legadas realmente existem no metadata atual
    assert legacy_tables.issubset(existing_metadata_tables)

    for entity_name, table_name in STUDIO_V3_TABLE_NAMES.items():
        if entity_name == "ContentAsset":
            # ContentAsset é intencionalmente reaproveitado e estendido com plan_item_id
            assert table_name == "content_assets"
            assert table_name in existing_metadata_tables
        else:
            assert table_name not in legacy_tables, f"{entity_name} colide com tabela legada {table_name}"


def test_four_horizons_hierarchy_integrity():
    """Valida o encadeamento 12m -> 6m -> 3m -> 1m e suas granularidades."""
    assert HORIZON_SPECS[PlanHorizon.HORIZON_12M]["parent_horizon"] is None
    assert HORIZON_SPECS[PlanHorizon.HORIZON_12M]["child_horizon"] == PlanHorizon.HORIZON_6M
    assert HORIZON_SPECS[PlanHorizon.HORIZON_12M]["duration_months"] == 12

    assert HORIZON_SPECS[PlanHorizon.HORIZON_6M]["parent_horizon"] == PlanHorizon.HORIZON_12M
    assert HORIZON_SPECS[PlanHorizon.HORIZON_6M]["child_horizon"] == PlanHorizon.HORIZON_3M
    assert HORIZON_SPECS[PlanHorizon.HORIZON_6M]["duration_months"] == 6

    assert HORIZON_SPECS[PlanHorizon.HORIZON_3M]["parent_horizon"] == PlanHorizon.HORIZON_6M
    assert HORIZON_SPECS[PlanHorizon.HORIZON_3M]["child_horizon"] == PlanHorizon.HORIZON_1M
    assert HORIZON_SPECS[PlanHorizon.HORIZON_3M]["duration_months"] == 3

    assert HORIZON_SPECS[PlanHorizon.HORIZON_1M]["parent_horizon"] == PlanHorizon.HORIZON_3M
    assert HORIZON_SPECS[PlanHorizon.HORIZON_1M]["child_horizon"] is None
    assert HORIZON_SPECS[PlanHorizon.HORIZON_1M]["duration_months"] == 1


def test_dynamic_brand_activation_mix_adr003():
    """Valida a calibragem dinâmica Binet & Field conforme ADR-003."""
    # Padrão perpétuo / infoproduto: 60/40
    default_mix = resolve_brand_activation_mix(BusinessModelArchetype.PERPETUAL_INFOPRODUCT)
    assert (default_mix.brand_pct, default_mix.activation_pct) == (60, 40)
    assert default_mix.is_custom_override is False

    # B2B / Consultivo: 50/50
    b2b_mix = resolve_brand_activation_mix(BusinessModelArchetype.CONSULTATIVE_B2B)
    assert (b2b_mix.brand_pct, b2b_mix.activation_pct) == (50, 50)

    # Alto Ticket / Autoridade: 70/30
    auth_mix = resolve_brand_activation_mix(BusinessModelArchetype.HIGH_TICKET_AUTHORITY)
    assert (auth_mix.brand_pct, auth_mix.activation_pct) == (70, 30)

    # Janela de abertura de carrinho / pico sazonal: inverte temporariamente para 30/70
    cart_mix = resolve_brand_activation_mix(
        BusinessModelArchetype.LAUNCH_INFOPRODUCT,
        campaign_phase=CampaignPhase.OPEN_CART,
    )
    assert (cart_mix.brand_pct, cart_mix.activation_pct) == (30, 70)

    # Override manual do usuário: respeita a escolha e calcula o complemento
    custom_mix = resolve_brand_activation_mix(
        BusinessModelArchetype.CONSULTATIVE_B2B,
        custom_brand_pct=65,
    )
    assert (custom_mix.brand_pct, custom_mix.activation_pct) == (65, 35)
    assert custom_mix.is_custom_override is True

    # Soma inválida deve ser rejeitada pelo contrato Pydantic
    with pytest.raises(ValidationError):
        PlanMixConfig(brand_pct=70, activation_pct=40)


def test_channels_and_format_specs_adr002():
    """Valida o foco em Instagram na v1 com suporte multi-canal no vocabulário."""
    assert V1_ACTIVE_CHANNELS == frozenset({StudioChannel.INSTAGRAM})
    assert {
        StudioChannel.INSTAGRAM,
        StudioChannel.LINKEDIN,
        StudioChannel.TIKTOK,
        StudioChannel.YOUTUBE,
    }.issubset(set(StudioChannel))

    assert sum(HERO_HUB_HELP_DEFAULT_RATIO.values()) == 100

    for fmt in StudioFormat:
        assert fmt in FORMAT_PLATFORM_SPECS
        spec = FORMAT_PLATFORM_SPECS[fmt]
        assert spec["swipe_deliverable_key"]
        assert len(spec["primary_signals"]) >= 1
        for sig in spec["primary_signals"]:
            if sig != "watch_time":
                assert sig in MINIMUM_METRICS_DICTIONARY


def test_minimum_metrics_dictionary_and_goal_semaphore_adr001():
    """Valida as 12 métricas canônicas (6 Marca + 6 Ativação) e o cálculo do Semáforo."""
    brand_metrics = [
        k for k, v in MINIMUM_METRICS_DICTIONARY.items() if v["family"] == ContentRoleFamily.BRAND
    ]
    activation_metrics = [
        k for k, v in MINIMUM_METRICS_DICTIONARY.items() if v["family"] == ContentRoleFamily.ACTIVATION
    ]
    assert len(brand_metrics) == 6
    assert len(activation_metrics) == 6

    used_sources = {v["primary_source"] for v in MINIMUM_METRICS_DICTIONARY.values()} | {
        v["fallback_source"] for v in MINIMUM_METRICS_DICTIONARY.values()
    }
    assert MetricSource.APIFY_RADAR in used_sources
    assert MetricSource.META_GRAPH_API in used_sources
    assert MetricSource.FIRST_PARTY_LINKPAGE in used_sources
    assert MetricSource.MANUAL_SELF_REPORTED in used_sources

    # Semáforo: Adiantado
    ahead = evaluate_goal_pace("net_new_followers", target_value=1000, current_value=600, elapsed_ratio=0.5)
    assert ahead.pace_status == GoalPaceStatus.AHEAD

    # Semáforo: No Prazo
    on_track = evaluate_goal_pace("net_new_followers", target_value=1000, current_value=460, elapsed_ratio=0.5)
    assert on_track.pace_status == GoalPaceStatus.ON_TRACK

    # Semáforo: Em Risco
    at_risk = evaluate_goal_pace("qualified_leads", target_value=100, current_value=35, elapsed_ratio=0.5)
    assert at_risk.pace_status == GoalPaceStatus.AT_RISK

    # Semáforo: Atrasado
    behind = evaluate_goal_pace("qualified_leads", target_value=100, current_value=15, elapsed_ratio=0.5)
    assert behind.pace_status == GoalPaceStatus.BEHIND
    assert "ativação" in behind.recommended_action.lower()


def test_item_lifecycle_transitions_and_radar_compatibility():
    """Garante compatibilidade com o fluxo de aprovação e com `ready_monitoring` do Radar à Espreita."""
    assert can_transition_item_status(PlanItemStatus.PLANNED, PlanItemStatus.DRAFTING) is True
    assert can_transition_item_status(PlanItemStatus.DRAFTING, PlanItemStatus.IN_REVIEW) is True
    assert can_transition_item_status(PlanItemStatus.IN_REVIEW, PlanItemStatus.CHANGES_REQUESTED) is True
    assert can_transition_item_status(PlanItemStatus.CHANGES_REQUESTED, PlanItemStatus.DRAFTING) is True
    assert can_transition_item_status(PlanItemStatus.IN_REVIEW, PlanItemStatus.APPROVED) is True
    assert can_transition_item_status(PlanItemStatus.APPROVED, PlanItemStatus.READY_MONITORING) is True
    assert can_transition_item_status(PlanItemStatus.READY_MONITORING, PlanItemStatus.PUBLISHED) is True

    # Não deve pular direto de 'planned' para 'published' sem produzir/aprovar
    assert can_transition_item_status(PlanItemStatus.PLANNED, PlanItemStatus.PUBLISHED) is False


def test_tier_capabilities_resolution_adr005():
    """Valida a separação exata entre Pro, Consultoria Anual/Studio e Partner (Modo Agência)."""
    pro_caps = resolve_studio_capabilities("pro")
    assert pro_caps.operating_mode == StudioOperatingMode.AUTONOMOUS
    assert pro_caps.max_workspaces == 1
    assert pro_caps.swipe_full_access is False
    assert pro_caps.swipe_max_letters == 20
    assert pro_caps.agency_team_enabled is False
    assert pro_caps.external_approval_link_enabled is False
    assert pro_caps.white_label_pdf_enabled is False
    assert pro_caps.plan_pdf_enabled is True
    assert len(pro_caps.horizons_enabled) == 4

    studio_caps = resolve_studio_capabilities("consultoria_anual")
    assert studio_caps.operating_mode == StudioOperatingMode.AUTONOMOUS
    assert studio_caps.max_workspaces == 3
    assert studio_caps.swipe_full_access is True
    assert studio_caps.swipe_max_letters is None
    assert studio_caps.agency_team_enabled is False
    assert studio_caps.white_label_pdf_enabled is False

    partner_caps = resolve_studio_capabilities("partner")
    assert partner_caps.operating_mode == StudioOperatingMode.AGENCY
    assert partner_caps.max_workspaces == 15
    assert partner_caps.swipe_full_access is True
    assert partner_caps.agency_team_enabled is True
    assert partner_caps.external_approval_link_enabled is True
    assert partner_caps.white_label_pdf_enabled is True

    # Verifica papéis completos da equipe de agência
    assert {r.value for r in AgencyWorkspaceRole} == {
        "owner",
        "strategist",
        "copywriter",
        "designer",
        "client_approver",
    }
