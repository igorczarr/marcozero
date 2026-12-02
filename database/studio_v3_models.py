"""
MARCO ZERO — Modelos Relacionais SQLAlchemy do Estúdio v3 (Fase 1).

Implementa o modelo de dados aprovado na Fase 0 (`especificacao_fase0_estudio_v3.md`),
isolado sob o namespace físico `studio_*` e `workspace_members` para zero colisão com
tabelas legadas do Orion v1 (`content_plans`, `content_pieces`, `campaigns`).

Entidades:
- StudioPlan (`studio_plans`): Plano estratégico nos 4 horizontes (12m -> 6m -> 3m -> 1m).
- StudioPlanGoal (`studio_plan_goals`): Metas de Marca e Ativação com Semáforo de Ritmo.
- StudioCalendarEvent (`studio_calendar_events`): Calendário comercial oficial + datas do cliente.
- StudioCampaign (`studio_campaigns`): Campanhas perpétuas, lançamentos PLF, sazonais e sprints.
- StudioPlanItem (`studio_plan_items`): Slots diários do calendário ancorados em CEP, Schwartz e Swipe File.
- StudioMetricSnapshot (`studio_metric_snapshots`): Série histórica híbrida de métricas (perfil/peça).
- StudioApprovalRequest (`studio_approval_requests`): Revisão interna e link público externo sem login.
- WorkspaceMember (`workspace_members`): Equipe multi-papel por workspace (Modo Agência / Partner).
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.engine import Engine
from sqlalchemy.orm import relationship

from database.models import Base

logger = logging.getLogger("studio.models_v3")


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class StudioPlan(Base):
    """Plano estratégico de conteúdo em 4 horizontes encadeados (12m, 6m, 3m, 1m)."""
    __tablename__ = "studio_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    parent_plan_id = Column(Integer, ForeignKey("studio_plans.id", ondelete="CASCADE"), nullable=True, index=True)
    persona_study_id = Column(Integer, ForeignKey("persona_studies.id", ondelete="SET NULL"), nullable=True, index=True)

    horizon = Column(String(10), nullable=False, index=True)  # '12m' | '6m' | '3m' | '1m'
    title = Column(String(255), nullable=False)
    business_model = Column(String(50), nullable=False, default="perpetual_infoproduct")
    primary_objective = Column(String(255), nullable=False)
    cadence_per_week = Column(Integer, nullable=False, default=5)

    start_date = Column(Date, nullable=False, index=True)
    end_date = Column(Date, nullable=False, index=True)
    brand_mix_pct = Column(Integer, nullable=False, default=60)
    activation_mix_pct = Column(Integer, nullable=False, default=40)
    channel_scope = Column(JSON, default=lambda: ["instagram"], nullable=False)

    cep_targets = Column(JSON, default=list, nullable=False)
    distinctive_assets_snapshot = Column(JSON, default=dict, nullable=False)
    muted_calendar_slugs = Column(JSON, default=list, nullable=False)
    strategic_summary = Column(Text, nullable=True)
    recalibration_notes = Column(JSON, default=list, nullable=False)

    status = Column(String(30), default="draft", nullable=False, index=True)  # draft | active | paused | completed | archived
    version = Column(Integer, default=1, nullable=False)
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    parent_plan = relationship("StudioPlan", remote_side=[id], backref="child_plans")
    goals = relationship("StudioPlanGoal", back_populates="plan", cascade="all, delete-orphan")
    campaigns = relationship("StudioCampaign", back_populates="plan", cascade="all, delete-orphan")
    items = relationship("StudioPlanItem", back_populates="plan", cascade="all, delete-orphan")


class StudioPlanGoal(Base):
    """Meta quantitativa de Construção de Marca ou Ativação de Vendas vinculada a um plano."""
    __tablename__ = "studio_plan_goals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plan_id = Column(Integer, ForeignKey("studio_plans.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)

    metric_code = Column(String(60), nullable=False, index=True)
    family = Column(String(20), nullable=False, index=True)  # 'brand' | 'activation'
    label = Column(String(200), nullable=False)
    baseline_value = Column(Float, default=0.0, nullable=False)
    target_value = Column(Float, nullable=False)
    current_value = Column(Float, default=0.0, nullable=False)
    unit = Column(String(20), default="count", nullable=False)  # 'count' | 'percent' | 'BRL'
    pace_status = Column(String(20), default="on_track", nullable=False)  # ahead | on_track | at_risk | behind
    deadline = Column(Date, nullable=True)
    primary_source = Column(String(40), default="apify_radar", nullable=False)

    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    plan = relationship("StudioPlan", back_populates="goals")


class StudioCalendarEvent(Base):
    """
    Evento do Calendário Comercial e Sazonal (ADR-004):
    - `tenant_id = None`: Base oficial Marco Zero mantida pelo Admin (feriados móveis, varejo BR, setoriais, ciclos).
    - `tenant_id != None`: Camada personalizada do cliente/agência (`tenant_custom`).
    """
    __tablename__ = "studio_calendar_events"
    __table_args__ = (
        UniqueConstraint("tenant_id", "slug", name="uq_studio_calendar_tenant_slug"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=True, index=True)
    slug = Column(String(120), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    layer = Column(String(40), nullable=False, index=True)  # national_retail | sector_niche | business_cycle | tenant_custom

    is_movable = Column(Boolean, default=False, nullable=False)
    movable_rule = Column(String(80), nullable=True)  # easter_offset:<days> | nth_weekday:<m>:<wd>:<n> | after_nth_weekday:<m>:<wd>:<n>:<offset>
    fixed_month = Column(Integer, nullable=True)
    fixed_day = Column(Integer, nullable=True)
    specific_year = Column(Integer, nullable=True)
    duration_days = Column(Integer, default=1, nullable=False)
    prep_days_before = Column(Integer, default=14, nullable=False)

    target_niches = Column(JSON, default=list, nullable=False)  # ["all"] ou tags setoriais canônicas
    commercial_weight = Column(Integer, default=3, nullable=False)  # 1..5
    recommended_campaign_type = Column(String(50), default="seasonal", nullable=False)
    recommended_sales_cycle = Column(String(50), default="sazonal", nullable=False)
    editorial_angle_hint = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    campaigns = relationship("StudioCampaign", back_populates="calendar_event")


class StudioCampaign(Base):
    """Campanha comercial ou ciclo editorial dentro de um plano (perpétuo, lançamento, sazonal, sprint)."""
    __tablename__ = "studio_campaigns"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plan_id = Column(Integer, ForeignKey("studio_plans.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    calendar_event_id = Column(Integer, ForeignKey("studio_calendar_events.id", ondelete="SET NULL"), nullable=True, index=True)

    name = Column(String(255), nullable=False)
    campaign_type = Column(String(50), nullable=False, index=True)
    sales_cycle_code = Column(String(50), nullable=False, default="perpetuo")
    product_name = Column(String(255), nullable=True)
    offer_promise = Column(Text, nullable=True)
    price_brl = Column(Float, nullable=True)

    start_date = Column(Date, nullable=False, index=True)
    end_date = Column(Date, nullable=False, index=True)
    anchor_date = Column(Date, nullable=True)
    phases_schedule = Column(JSON, default=list, nullable=False)
    brand_mix_override_pct = Column(Integer, nullable=True)

    status = Column(String(30), default="planned", nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    plan = relationship("StudioPlan", back_populates="campaigns")
    calendar_event = relationship("StudioCalendarEvent", back_populates="campaigns")
    items = relationship("StudioPlanItem", back_populates="campaign")


class StudioPlanItem(Base):
    """Item datado do calendário estratégico antes e durante a confecção da peça."""
    __tablename__ = "studio_plan_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    plan_id = Column(Integer, ForeignKey("studio_plans.id", ondelete="CASCADE"), nullable=False, index=True)
    campaign_id = Column(Integer, ForeignKey("studio_campaigns.id", ondelete="SET NULL"), nullable=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)

    scheduled_date = Column(Date, nullable=False, index=True)
    slot_order = Column(Integer, default=1, nullable=False)
    channel = Column(String(40), default="instagram", nullable=False, index=True)
    format = Column(String(40), default="reels", nullable=False, index=True)

    role_family = Column(String(20), default="brand", nullable=False, index=True)  # brand | activation
    content_tier = Column(String(20), default="help", nullable=False)  # hero | hub | help
    campaign_phase = Column(String(30), nullable=True)  # warmup | educate | prove | open_cart | close_cart | retain
    awareness_stage = Column(String(30), default="problem_aware", nullable=False)
    cialdini_lever = Column(String(30), default="authority", nullable=False)
    cep_trigger = Column(String(300), nullable=True)
    pillar_name = Column(String(150), nullable=False, default="Autoridade")
    series_name = Column(String(150), nullable=True)

    title = Column(String(300), nullable=False)
    strategic_rationale = Column(Text, nullable=True)
    target_kpi = Column(String(60), default="reach", nullable=False)

    swipe_library_item_id = Column(Integer, ForeignKey("library_items.id", ondelete="SET NULL"), nullable=True, index=True)
    swipe_study_label = Column(String(255), nullable=True)
    claim_ids = Column(JSON, default=list, nullable=True)
    cep_code = Column(String(30), nullable=True, index=True)
    hook_features = Column(JSON, default=dict, nullable=True)
    hypothesis_id = Column(Integer, nullable=True)
    assigned_to_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)

    status = Column(String(30), default="planned", nullable=False, index=True)
    metadata_json = Column(JSON, default=dict, nullable=False)

    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    plan = relationship("StudioPlan", back_populates="items")
    campaign = relationship("StudioCampaign", back_populates="items")
    content_assets = relationship("ContentAsset", back_populates="plan_item")
    approval_requests = relationship("StudioApprovalRequest", back_populates="plan_item", cascade="all, delete-orphan")
    metric_snapshots = relationship("StudioMetricSnapshot", back_populates="plan_item", cascade="all, delete-orphan")


class StudioMetricSnapshot(Base):
    """Série temporal unificada de métricas reais (Apify, Meta Graph API, Linkpage e Manual)."""
    __tablename__ = "studio_metric_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    plan_id = Column(Integer, ForeignKey("studio_plans.id", ondelete="SET NULL"), nullable=True, index=True)
    plan_item_id = Column(Integer, ForeignKey("studio_plan_items.id", ondelete="SET NULL"), nullable=True, index=True)
    content_asset_id = Column(Integer, ForeignKey("content_assets.id", ondelete="SET NULL"), nullable=True, index=True)

    snapshot_date = Column(Date, nullable=False, index=True)
    source = Column(String(40), nullable=False, index=True)  # apify_radar | meta_graph_api | first_party_linkpage | manual_self_reported
    metrics_payload = Column(JSON, default=dict, nullable=False)
    external_post_shortcode = Column(String(80), nullable=True, index=True)
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    plan_item = relationship("StudioPlanItem", back_populates="metric_snapshots")


class StudioApprovalRequest(Base):
    """Pedido de revisão e aprovação interna ou via link público externo sem login (Modo Agência)."""
    __tablename__ = "studio_approval_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    plan_id = Column(Integer, ForeignKey("studio_plans.id", ondelete="CASCADE"), nullable=True, index=True)
    plan_item_id = Column(Integer, ForeignKey("studio_plan_items.id", ondelete="CASCADE"), nullable=True, index=True)
    content_asset_id = Column(Integer, ForeignKey("content_assets.id", ondelete="SET NULL"), nullable=True, index=True)

    public_token_hash = Column(String(64), nullable=False, unique=True, index=True)
    batch_token_hash = Column(String(64), nullable=True, index=True)  # agrupa varios itens sob um mesmo link publico
    reviewer_name = Column(String(200), nullable=True)
    reviewer_email = Column(String(255), nullable=True)
    status = Column(String(30), default="pending", nullable=False, index=True)  # pending | approved | changes_requested
    comment = Column(Text, nullable=True)

    expires_at = Column(DateTime(timezone=True), nullable=False)
    decided_at = Column(DateTime(timezone=True), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    plan_item = relationship("StudioPlanItem", back_populates="approval_requests")


class WorkspaceMember(Base):
    """Membro de equipe com papel específico dentro de um workspace cliente (Modo Agência)."""
    __tablename__ = "workspace_members"
    __table_args__ = (
        UniqueConstraint("tenant_id", "user_id", name="uq_workspace_member_tenant_user"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(40), default="strategist", nullable=False, index=True)  # owner | strategist | copywriter | designer | client_approver
    invited_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)


class StudioPlanTemplate(Base):
    """Modelo de plano reutilizavel entre clientes de uma agencia (Fase 7)."""
    __tablename__ = "studio_plan_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    owner_user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    config = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)


STUDIO_V3_TABLES = [
    StudioPlan.__table__,
    StudioPlanGoal.__table__,
    StudioCalendarEvent.__table__,
    StudioCampaign.__table__,
    StudioPlanItem.__table__,
    StudioMetricSnapshot.__table__,
    StudioApprovalRequest.__table__,
    WorkspaceMember.__table__,
    StudioPlanTemplate.__table__,
]

_SCHEMA_ENSURED = False


def ensure_studio_v3_schema(bind_engine: Engine, force: bool = False) -> None:
    """
    Migração idempotente das entidades da Fase 1:
    1. Cria todas as 8 tabelas novas do Estúdio v3 caso ainda não existam.
    2. Injeta `plan_item_id` em `content_assets` preservando 100% dos registros atuais.
    """
    global _SCHEMA_ENSURED
    if _SCHEMA_ENSURED and not force:
        return

    Base.metadata.create_all(bind=bind_engine, tables=STUDIO_V3_TABLES)

    dialect_name = bind_engine.dialect.name.lower()
    with bind_engine.connect() as conn:
        try:
            if dialect_name == "postgresql":
                conn.execute(
                    text(
                        "ALTER TABLE content_assets "
                        "ADD COLUMN IF NOT EXISTS plan_item_id INTEGER "
                        "REFERENCES studio_plan_items(id) ON DELETE SET NULL;"
                    )
                )
                conn.execute(
                    text(
                        "CREATE INDEX IF NOT EXISTS ix_content_assets_plan_item_id "
                        "ON content_assets (plan_item_id);"
                    )
                )
                conn.execute(
                    text("ALTER TABLE studio_approval_requests ADD COLUMN IF NOT EXISTS batch_token_hash VARCHAR(64);")
                )
                conn.execute(
                    text(
                        "CREATE INDEX IF NOT EXISTS ix_studio_approval_batch_token "
                        "ON studio_approval_requests (batch_token_hash);"
                    )
                )
            else:
                # Compatibilidade com SQLite em ambientes locais/CI
                cols = [row[1] for row in conn.execute(text("PRAGMA table_info(content_assets);")).fetchall()]
                if "plan_item_id" not in cols:
                    conn.execute(text("ALTER TABLE content_assets ADD COLUMN plan_item_id INTEGER;"))
            conn.commit()
        except Exception as exc:
            conn.rollback()
            logger.warning("Aviso ao verificar coluna content_assets.plan_item_id: %s", exc)

    _SCHEMA_ENSURED = True
    try:
        from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema
        ensure_prisma_v3_s1_schema(bind_engine, force=force)
    except Exception as exc:
        logger.warning("Aviso ao garantir schema PRISMA v3 S1 via Studio: %s", exc)
